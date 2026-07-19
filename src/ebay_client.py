"""
eBay Browse API client.

Handles OAuth2 client-credentials authentication and item search
against eBay's official Browse API.

Docs: https://developer.ebay.com/api-docs/buy/browse/overview.html
"""

import base64
import time
from typing import List, Dict, Any, Optional

import requests

from .config import config


class EbayAuthError(Exception):
    pass


class EbayClient:
    def __init__(self):
        self._access_token: Optional[str] = None
        self._token_expires_at: float = 0.0

    # ------------------------------------------------------------------ #
    # Authentication
    # ------------------------------------------------------------------ #
    def _get_access_token(self) -> str:
        """Fetch (or reuse a cached) OAuth2 application access token."""
        if self._access_token and time.time() < self._token_expires_at - 60:
            return self._access_token

        credentials = f"{config.ebay_client_id}:{config.ebay_client_secret}"
        b64_credentials = base64.b64encode(credentials.encode()).decode()

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": f"Basic {b64_credentials}",
        }
        data = {
            "grant_type": "client_credentials",
            "scope": "https://api.ebay.com/oauth/api_scope",
        }

        response = requests.post(config.ebay_oauth_url, headers=headers, data=data, timeout=15)

        if response.status_code != 200:
            raise EbayAuthError(
                f"Failed to authenticate with eBay API ({response.status_code}): {response.text}"
            )

        payload = response.json()
        self._access_token = payload["access_token"]
        self._token_expires_at = time.time() + payload.get("expires_in", 7200)
        return self._access_token

    # ------------------------------------------------------------------ #
    # Search
    # ------------------------------------------------------------------ #
    def search_items(
        self,
        query: str,
        category_id: Optional[str] = None,
        condition: Optional[str] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Search active eBay listings matching `query`.

        Returns a list of simplified item dicts:
        {
            "id": str,
            "title": str,
            "price": float,
            "currency": str,
            "shipping_cost": float,
            "condition": str,
            "url": str,
            "seller_username": str,
            "seller_feedback_pct": float,
            "image_url": str,
        }
        """
        token = self._get_access_token()

        headers = {
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": config.ebay_marketplace_id,
            "Content-Type": "application/json",
        }

        params: Dict[str, Any] = {
            "q": query,
            "limit": min(limit, 200),  # eBay API max per page is 200
        }

        filters = []
        if condition and condition.upper() != "ALL":
            condition_map = {
                "NEW": "NEW",
                "USED": "USED",
            }
            mapped = condition_map.get(condition.upper())
            if mapped:
                filters.append(f"conditions:{{{mapped}}}")

        if filters:
            params["filter"] = ",".join(filters)

        if category_id:
            params["category_ids"] = category_id

        response = requests.get(
            config.ebay_browse_api_url, headers=headers, params=params, timeout=20
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"eBay Browse API search failed ({response.status_code}): {response.text}"
            )

        payload = response.json()
        items = payload.get("itemSummaries", [])

        results = []
        for item in items:
            try:
                price_info = item.get("price", {})
                shipping_options = item.get("shippingOptions", [{}])
                shipping_cost_info = (
                    shipping_options[0].get("shippingCost", {}) if shipping_options else {}
                )

                results.append(
                    {
                        "id": item.get("itemId"),
                        "title": item.get("title"),
                        "price": float(price_info.get("value", 0)),
                        "currency": price_info.get("currency", "USD"),
                        "shipping_cost": float(shipping_cost_info.get("value", 0) or 0),
                        "condition": item.get("condition", "UNKNOWN"),
                        "url": item.get("itemWebUrl"),
                        "seller_username": item.get("seller", {}).get("username", "unknown"),
                        "seller_feedback_pct": float(
                            item.get("seller", {}).get("feedbackPercentage", 0) or 0
                        ),
                        "image_url": item.get("image", {}).get("imageUrl", ""),
                    }
                )
            except (ValueError, TypeError, KeyError):
                # Skip malformed listings rather than failing the whole batch
                continue

        return results

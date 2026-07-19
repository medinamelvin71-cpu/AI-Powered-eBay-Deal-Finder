"""
Deal analysis logic.

Given a list of comparable listings, compute market statistics
(median, mean, standard deviation) and score each listing on how
good a deal it is relative to that market.

The scoring function is intentionally transparent (no black-box model)
but modular enough to be swapped for a trained ML model later, e.g.
a regression model trained on historical "sold" comps.
"""

import statistics
from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class MarketStats:
    sample_size: int
    median_price: float
    mean_price: float
    std_dev: float


@dataclass
class ScoredListing:
    listing: Dict[str, Any]
    total_price: float
    discount_pct: float
    z_score: float
    deal_score: float


def compute_market_stats(listings: List[Dict[str, Any]]) -> MarketStats:
    """Compute basic market statistics from a sample of listings' total price
    (item price + shipping)."""
    prices = [item["price"] + item.get("shipping_cost", 0) for item in listings]

    if len(prices) < 2:
        # Not enough data to compute a meaningful standard deviation
        median_price = prices[0] if prices else 0.0
        return MarketStats(
            sample_size=len(prices),
            median_price=median_price,
            mean_price=median_price,
            std_dev=0.0,
        )

    return MarketStats(
        sample_size=len(prices),
        median_price=statistics.median(prices),
        mean_price=statistics.mean(prices),
        std_dev=statistics.pstdev(prices),
    )


def score_listing(
    listing: Dict[str, Any],
    stats: MarketStats,
    weight_discount: float = 0.6,
    weight_zscore: float = 0.25,
    weight_seller: float = 0.15,
) -> ScoredListing:
    """
    Score a single listing against market stats.

    - discount_pct: how much cheaper the listing is vs. the median market price
    - z_score: how many standard deviations below the mean the price is
    - seller_feedback: rewards trustworthy sellers, slightly penalizes unknown/low ones

    Final deal_score is normalized roughly to a 0-100 scale, though extreme
    outliers can exceed 100 (which is fine -- it just means "very good deal").
    """
    total_price = listing["price"] + listing.get("shipping_cost", 0)

    if stats.median_price > 0:
        discount_pct = ((stats.median_price - total_price) / stats.median_price) * 100
    else:
        discount_pct = 0.0

    if stats.std_dev > 0:
        z_score = (stats.mean_price - total_price) / stats.std_dev
    else:
        z_score = 0.0

    seller_feedback = listing.get("seller_feedback_pct", 0.0)
    seller_component = (seller_feedback - 90) / 10  # >90% feedback is neutral/positive baseline

    deal_score = (
        (discount_pct * weight_discount)
        + (z_score * 20 * weight_zscore)  # scale z-score into a comparable range
        + (seller_component * 20 * weight_seller)
    )

    return ScoredListing(
        listing=listing,
        total_price=total_price,
        discount_pct=round(discount_pct, 2),
        z_score=round(z_score, 2),
        deal_score=round(deal_score, 2),
    )


def find_deals(
    listings: List[Dict[str, Any]],
    min_discount_pct: float = 15.0,
) -> List[ScoredListing]:
    """
    Analyze a batch of listings for the same search query and return
    only those that qualify as "deals" (priced min_discount_pct % or
    more below the sample's median price), sorted best-first.
    """
    if not listings:
        return []

    stats = compute_market_stats(listings)

    scored = [score_listing(item, stats) for item in listings]

    deals = [s for s in scored if s.discount_pct >= min_discount_pct]
    deals.sort(key=lambda s: s.deal_score, reverse=True)

    return deals

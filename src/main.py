"""
CLI entry point for the AI-Powered eBay Deal Finder.

Example:
    python -m src.main --query "nintendo switch oled" --min-discount 20 --limit 50
"""

import argparse
import time
import sys

from .config import config
from .ebay_client import EbayClient
from .deal_analyzer import find_deals
from .notifier import notify


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AI-Powered eBay Deal Finder")
    parser.add_argument("--query", required=True, help="Search keyword(s), e.g. 'nintendo switch oled'")
    parser.add_argument("--category-id", default=None, help="Restrict search to an eBay category ID")
    parser.add_argument(
        "--condition",
        default="ALL",
        choices=["ALL", "NEW", "USED"],
        help="Filter by item condition (default: ALL)",
    )
    parser.add_argument("--limit", type=int, default=50, help="Max listings to fetch per search (default: 50)")
    parser.add_argument(
        "--min-discount",
        type=float,
        default=15.0,
        help="Minimum %% below market median to flag as a deal (default: 15)",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=0,
        help="Repeat the search every N minutes (default: 0 = run once)",
    )
    parser.add_argument(
        "--notify",
        default="console",
        choices=["console", "telegram", "discord", "all"],
        help="Notification channel (default: console)",
    )
    return parser


def run_once(args) -> None:
    client = EbayClient()

    print(f"\nSearching eBay for: '{args.query}' (limit={args.limit}, condition={args.condition})...")
    listings = client.search_items(
        query=args.query,
        category_id=args.category_id,
        condition=args.condition,
        limit=args.limit,
    )
    print(f"Fetched {len(listings)} listings. Analyzing prices...")

    deals = find_deals(listings, min_discount_pct=args.min_discount)
    print(f"Found {len(deals)} deal(s) at least {args.min_discount}% below market median.\n")

    notify(deals, channel=args.notify)


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        config.validate()
    except EnvironmentError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.interval <= 0:
        run_once(args)
        return

    print(f"Running every {args.interval} minute(s). Press Ctrl+C to stop.")
    try:
        while True:
            run_once(args)
            time.sleep(args.interval * 60)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()

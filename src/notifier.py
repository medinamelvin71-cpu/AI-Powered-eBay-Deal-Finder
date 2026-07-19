"""
Notification channels for delivering found deals: console, Telegram, Discord.
"""

from typing import List
import requests
from tabulate import tabulate

from .config import config
from .deal_analyzer import ScoredListing


def notify_console(deals: List[ScoredListing]) -> None:
    if not deals:
        print("No deals found matching your criteria.")
        return

    rows = []
    for d in deals:
        rows.append(
            [
                d.listing["title"][:60],
                f"${d.total_price:.2f}",
                f"{d.discount_pct:.1f}%",
                d.deal_score,
                d.listing["condition"],
                d.listing["url"],
            ]
        )

    headers = ["Title", "Total Price", "Discount", "Score", "Condition", "Link"]
    print(tabulate(rows, headers=headers, tablefmt="github"))


def notify_telegram(deals: List[ScoredListing]) -> None:
    if not config.telegram_bot_token or not config.telegram_chat_id:
        print("Telegram not configured — skipping Telegram notification.")
        return

    if not deals:
        return

    url = f"https://api.telegram.org/bot{config.telegram_bot_token}/sendMessage"

    for d in deals[:10]:  # avoid spamming; send top 10
        text = (
            f"🔥 *Deal found!*\n"
            f"{d.listing['title']}\n"
            f"💰 ${d.total_price:.2f} ({d.discount_pct:.1f}% below market)\n"
            f"⭐ Score: {d.deal_score}\n"
            f"🔗 {d.listing['url']}"
        )
        requests.post(
            url,
            data={
                "chat_id": config.telegram_chat_id,
                "text": text,
                "parse_mode": "Markdown",
            },
            timeout=10,
        )


def notify_discord(deals: List[ScoredListing]) -> None:
    if not config.discord_webhook_url:
        print("Discord webhook not configured — skipping Discord notification.")
        return

    if not deals:
        return

    for d in deals[:10]:
        content = (
            f"**🔥 Deal found!**\n"
            f"{d.listing['title']}\n"
            f"💰 ${d.total_price:.2f} ({d.discount_pct:.1f}% below market)\n"
            f"⭐ Score: {d.deal_score}\n"
            f"🔗 {d.listing['url']}"
        )
        requests.post(config.discord_webhook_url, json={"content": content}, timeout=10)


def notify(deals: List[ScoredListing], channel: str = "console") -> None:
    channel = channel.lower()

    if channel in ("console", "all"):
        notify_console(deals)
    if channel in ("telegram", "all"):
        notify_telegram(deals)
    if channel in ("discord", "all"):
        notify_discord(deals)

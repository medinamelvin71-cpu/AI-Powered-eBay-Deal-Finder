# 🔍 AI-Powered eBay Deal Finder

An intelligent tool that scans eBay listings and uses statistical/AI-based price analysis to identify **underpriced or undervalued items** in real time. Instead of manually browsing hundreds of listings, this tool compares each item's asking price against the market value of similar sold/active listings and flags genuine deals — helping resellers, collectors, and bargain hunters act before an opportunity disappears.

> Built on eBay's official **Browse API**, so it's fully compliant with eBay's Terms of Service — no scraping involved.

---

## ✨ Features

- 🔎 **Automated search** across eBay categories or keywords
- 🤖 **AI/statistical price analysis** — compares each listing against the market average, median, and standard deviation of similar items
- ⚡ **Deal scoring system** — ranks listings by how much of a bargain they are
- 🧹 **Smart filtering** — price range, condition, item location, shipping cost, seller rating
- 🔔 **Notifications** — console output, with optional Telegram/Discord webhook support
- ⏱️ **Scheduler-ready** — run once or on a repeating interval
- 🧪 **Unit tested** core analysis logic

---

## 🏗️ How It Works

1. **Search** — Queries the eBay Browse API for a given keyword/category.
2. **Collect** — Gathers a sample of comparable listings (price, condition, shipping, etc.).
3. **Analyze** — Computes market statistics (mean, median, standard deviation) for that sample.
4. **Score** — Flags any listing priced significantly below market value as a "deal" and assigns it a score (0–100).
5. **Notify** — Prints/sends the top deals sorted by score.

```
┌────────────┐     ┌───────────────┐     ┌────────────────┐     ┌─────────────┐
│ eBay Search│ --> │ Collect Sample│ --> │ Statistical /  │ --> │ Rank & Alert│
│  (Browse   │     │   of Listings │     │  AI Price      │     │   Deals     │
│   API)     │     │               │     │  Analysis      │     │             │
└────────────┘     └───────────────┘     └────────────────┘     └─────────────┘
```

---

## 📦 Project Structure

```
ebay-deal-finder/
├── src/
│   ├── ebay_client.py      # eBay Browse API client (OAuth + search)
│   ├── deal_analyzer.py    # Price analysis & deal scoring logic
│   ├── notifier.py         # Console / Telegram / Discord notifications
│   ├── config.py           # Configuration loader (.env)
│   └── main.py             # Entry point / CLI
├── tests/
│   └── test_deal_analyzer.py
├── .env.example
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 🚀 Getting Started

### 1. Prerequisites

- Python 3.9+
- A free [eBay Developer account](https://developer.ebay.com/) and application keys (Client ID / Client Secret)

### 2. Installation

```bash
git clone https://github.com/yourusername/ebay-deal-finder.git
cd ebay-deal-finder
pip install -r requirements.txt
```

### 3. Configuration

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
EBAY_CLIENT_ID=your_client_id_here
EBAY_CLIENT_SECRET=your_client_secret_here
EBAY_ENV=PRODUCTION        # or SANDBOX

# Optional notifications
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
DISCORD_WEBHOOK_URL=
```

### 4. Run

```bash
python -m src.main --query "nintendo switch oled" --min-discount 20 --limit 50
```

**Common options:**

| Flag              | Description                                              | Default |
|--------------------|-----------------------------------------------------------|---------|
| `--query`          | Search keyword(s)                                          | required |
| `--category-id`    | Restrict to an eBay category ID                             | none    |
| `--min-discount`   | Minimum % below market average to flag as a deal            | 15      |
| `--limit`          | Max number of listings to fetch per search                  | 50      |
| `--condition`      | Filter by condition: `NEW`, `USED`, `ALL`                    | ALL     |
| `--interval`       | Repeat the search every N minutes (0 = run once)             | 0       |
| `--notify`         | `console`, `telegram`, `discord`, or `all`                   | console |

---

## 🧠 Deal Scoring Logic

For each search, the tool:

1. Pulls a sample of active listings for the query.
2. Calculates the **median price** and **standard deviation** of that sample (using median instead of mean to reduce the effect of outliers).
3. For each listing, computes:

   ```
   discount_pct = (median_price - listing_price) / median_price * 100
   z_score = (median_price - listing_price) / std_dev
   deal_score = weighted_combination(discount_pct, z_score, seller_rating, shipping_cost)
   ```

4. Listings above the `--min-discount` threshold are surfaced, sorted by `deal_score` descending.

This keeps the logic transparent and tunable — no black-box model required, though the scoring function is modular enough to swap in a trained ML model later (e.g., a regression model trained on historical sold listings).

---

## 🗺️ Roadmap

- [ ] Historical "sold listings" analysis for more accurate market value
- [ ] ML price-prediction model (trained on sold comps) as an alternative to the statistical scorer
- [ ] Web dashboard (FastAPI + React) for browsing found deals
- [ ] Database persistence (SQLite/Postgres) to track deal history
- [ ] Docker support for easy deployment
- [ ] Support for additional marketplaces (Mercari, Facebook Marketplace)

---

## ⚠️ Disclaimer

This project uses eBay's official Browse API and is intended for personal, educational use. Make sure your usage complies with the [eBay API License Agreement](https://developer.ebay.com/join/api-license-agreement) and eBay's rate limits. This tool does not guarantee profit and prices/availability can change at any time.

---

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](../../issues) or open a pull request.

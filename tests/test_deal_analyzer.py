import unittest

from src.deal_analyzer import compute_market_stats, score_listing, find_deals


def make_listing(price, shipping=0.0, feedback=98.0, title="Test Item"):
    return {
        "id": "123",
        "title": title,
        "price": price,
        "currency": "USD",
        "shipping_cost": shipping,
        "condition": "USED",
        "url": "https://ebay.com/itm/123",
        "seller_username": "seller1",
        "seller_feedback_pct": feedback,
        "image_url": "",
    }


class TestMarketStats(unittest.TestCase):
    def test_empty_list(self):
        stats = compute_market_stats([])
        self.assertEqual(stats.sample_size, 0)
        self.assertEqual(stats.median_price, 0.0)

    def test_single_listing(self):
        stats = compute_market_stats([make_listing(100)])
        self.assertEqual(stats.sample_size, 1)
        self.assertEqual(stats.median_price, 100)
        self.assertEqual(stats.std_dev, 0.0)

    def test_multiple_listings(self):
        listings = [make_listing(100), make_listing(120), make_listing(80)]
        stats = compute_market_stats(listings)
        self.assertEqual(stats.sample_size, 3)
        self.assertEqual(stats.median_price, 100)


class TestScoreListing(unittest.TestCase):
    def test_cheap_listing_scores_higher_than_expensive(self):
        listings = [make_listing(100), make_listing(110), make_listing(90)]
        stats = compute_market_stats(listings)

        cheap = score_listing(make_listing(50), stats)
        expensive = score_listing(make_listing(150), stats)

        self.assertGreater(cheap.deal_score, expensive.deal_score)
        self.assertGreater(cheap.discount_pct, 0)
        self.assertLess(expensive.discount_pct, 0)

    def test_zero_median_does_not_crash(self):
        stats = compute_market_stats([make_listing(0)])
        result = score_listing(make_listing(0), stats)
        self.assertEqual(result.discount_pct, 0.0)


class TestFindDeals(unittest.TestCase):
    def test_finds_only_listings_below_threshold(self):
        listings = [
            make_listing(100, title="A"),
            make_listing(105, title="B"),
            make_listing(95, title="C"),
            make_listing(60, title="Cheap Deal"),  # clear deal
        ]
        deals = find_deals(listings, min_discount_pct=15.0)

        titles = [d.listing["title"] for d in deals]
        self.assertIn("Cheap Deal", titles)
        self.assertNotIn("A", titles)

    def test_empty_input_returns_empty(self):
        self.assertEqual(find_deals([]), [])

    def test_results_sorted_best_first(self):
        listings = [
            make_listing(100, title="Baseline1"),
            make_listing(100, title="Baseline2"),
            make_listing(50, title="Great Deal"),
            make_listing(70, title="Decent Deal"),
        ]
        deals = find_deals(listings, min_discount_pct=10.0)
        scores = [d.deal_score for d in deals]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(deals[0].listing["title"], "Great Deal")


if __name__ == "__main__":
    unittest.main()

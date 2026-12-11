import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent import strategy
from agent.paper import PaperBroker

UP = [100 * (1.004 ** i) for i in range(90)]          # steady uptrend, low vol
DOWN = [100 * (0.996 ** i) for i in range(90)]        # steady downtrend

class TestStrategy(unittest.TestCase):
    def test_uptrend_is_buy_candidate(self):
        a = strategy.analyze("NVDAc", UP, nav=140, market_price=UP[-1])
        self.assertEqual(a["verdict"], "BUY_CANDIDATE")
    def test_downtrend_is_watch(self):
        a = strategy.analyze("NVDAc", DOWN, nav=71, market_price=DOWN[-1])
        self.assertEqual(a["verdict"], "WATCH")
    def test_nav_premium_refused(self):
        a = strategy.analyze("NVDAc", UP, nav=UP[-1] / 1.10, market_price=UP[-1])
        self.assertEqual(a["verdict"], "REFUSED")
    def test_stale_nav_refused(self):
        a = strategy.analyze("NVDAc", UP, nav=140, market_price=UP[-1], nav_stale_min=3000)
        self.assertEqual(a["verdict"], "REFUSED")
    def test_paused_refused(self):
        a = strategy.analyze("NVDAc", UP, nav=140, market_price=UP[-1], paused=True)
        self.assertEqual(a["verdict"], "REFUSED")
    def test_weights_respect_caps(self):
        analyses = [dict(symbol=f"S{i}c", verdict="BUY_CANDIDATE", score=100 - i) for i in range(9)]
        w = strategy.target_weights(analyses)
        self.assertLessEqual(len(w), 5)
        self.assertTrue(all(v <= 0.25 for v in w.values()))
        self.assertLessEqual(sum(w.values()), 0.90)

class TestPaperBroker(unittest.TestCase):
    def test_buy_sell_roundtrip(self):
        b = PaperBroker(10000)
        b.buy("NVDAc", 2000, 100, "TEST", ["e"])
        self.assertAlmostEqual(b.equity({"NVDAc": 100}), 10000, delta=15)  # slippage only
        b.sell("NVDAc", 1.0, 110, "TEST", ["e"])
        self.assertGreater(b.cash, 10000)
        self.assertEqual(len(b.log), 2)
    def test_stop_loss_fires(self):
        b = PaperBroker(10000); b.buy("NVDAc", 2000, 100, "TEST", ["e"])
        out = b.check_exits({"NVDAc": 85}, strategy.PARAMS)
        self.assertEqual(out[0]["action"], "SELL"); self.assertEqual(out[0]["reason"], "STOP_LOSS")
        self.assertNotIn("NVDAc", b.positions)
    def test_take_profit_trims_half(self):
        b = PaperBroker(10000); b.buy("NVDAc", 2000, 100, "TEST", ["e"])
        q0 = b.positions["NVDAc"]["qty"]
        b.check_exits({"NVDAc": 130}, strategy.PARAMS)
        self.assertAlmostEqual(b.positions["NVDAc"]["qty"], q0 / 2, places=6)
    def test_cannot_overspend(self):
        b = PaperBroker(100)
        b.buy("NVDAc", 5000, 100, "TEST", ["e"])
        self.assertGreaterEqual(b.cash, -0.01)

if __name__ == "__main__":
    unittest.main(verbosity=1)

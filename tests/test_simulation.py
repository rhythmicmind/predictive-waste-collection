import unittest
from src.simulation import scenario,forecast,distances,plan,evaluate

class SimulationTests(unittest.TestCase):
    def test_forecast(self): self.assertEqual(forecast((10,None,30,None)),50)
    def test_missing(self): self.assertEqual(forecast((None,None)),50)
    def test_clipping(self): self.assertEqual(forecast((80,100)),100)
    def test_disconnected(self):
        g={0:{1:1},1:{0:1},2:{}}
        self.assertEqual(distances(g,0),{0:0,1:1})
        self.assertEqual(plan(g,{1:80,2:100},2),([1],2))
    def test_return_budget(self):
        self.assertEqual(plan({0:{1:3},1:{0:3}},{1:90},5),([],0))
    def test_reproducibility(self): self.assertEqual(scenario(42),scenario(42))
    def test_extremes(self):
        g,b=scenario(42,1,1); r=evaluate(g,b,'predictive'); self.assertEqual(r['stops'],0); self.assertEqual(r['distance'],0)
    def test_budget_grid(self):
        for seed in range(20):
            g,b=scenario(seed,.6,.4)
            self.assertLessEqual(evaluate(g,b,'predictive')['distance'],24)
    def test_invalid_parameters(self):
        with self.assertRaises(ValueError): scenario(missing=2)

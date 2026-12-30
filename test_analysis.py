"""Run with python -m unittest -v from the project directory."""
import math
import unittest
import analysis as a


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = a.read_kicks()
        cls.d = a.analyze(cls.k)

    def test_observed_sample(self):
        self.assertEqual((self.d["games"], len(self.k)), (35, 320))
        self.assertEqual(len({(k["game"], k["order"]) for k in self.k}), 320)
        self.assertEqual({k["keeper"] for k in self.k}, set("LCR"))
        self.assertTrue(all(k["direction"] == "LCR"[(k["zone"]-1)%3] for k in self.k))

    def test_only_one_goal_corrected(self):
        raw=a.read_kicks(correct=False)
        changed=[(k["game"], k["order"]) for k,r in zip(self.k,raw) if k!=r]
        self.assertEqual(changed, [(8,5)])
        self.assertEqual(sum(k["goal"] for k in raw),221)
        self.assertEqual(self.d["overall"]["goals"],222)

    def test_contingency_and_intervals(self):
        self.assertEqual(self.d["test"]["observed"],[[104,48],[41,23],[77,27]])
        self.assertAlmostEqual(self.d["test"]["chi"],1.9798233332)
        self.assertAlmostEqual(self.d["test"]["p"],0.3716095151)
        self.assertAlmostEqual(self.d["test"]["v"],math.sqrt(1.9798233332/320))
        self.assertTrue(0.34<self.d["test"]["permutation_p"]<0.45)
        self.assertAlmostEqual(self.d["groups"]["L"]["lo"],0.60654925)

    def test_keeper_and_zones(self):
        for g in [self.d["combos"].values(),self.d["zones"],self.d["match"].values()]:
            g=list(g)
            for field,total in [("n",320),("goals",222),("saves",70),("off",28)]:
                self.assertEqual(sum(x[field] for x in g),total)
            for x in g:
                self.assertEqual(x["n"],x["goals"]+x["saves"]+x["off"])
                self.assertTrue(0<=x["lo"]<=x["rate"]<=x["hi"]<=1)
        self.assertAlmostEqual(self.d["bayes"],71/98)

    def test_binomial_and_simulation(self):
        for key,sim in self.d["simulation"].items():
            p=self.d["groups"].get(key,self.d["overall"])["rate"]
            self.assertAlmostEqual(sum(sim["pmf"]),1)
            self.assertAlmostEqual(sim["four_plus"],p**5+5*p**4*(1-p))
            self.assertEqual(sum(sim["counts"]),10000)
            self.assertLess(abs(sim["goals"]/a.RUNS-p),.02)
            self.assertEqual(sim,a.simulate(p,sim["seed"]))
        self.assertEqual(a.simulate(0)["counts"][0],10000)
        self.assertEqual(a.simulate(1)["counts"][5],10000)

    def test_new_match_predictions(self):
        self.assertAlmostEqual(self.d["brier"]["baseline"],.2136533306)
        self.assertAlmostEqual(self.d["brier"]["direction"],.2150847193)


if __name__ == "__main__":
    unittest.main()

"""Check 2 (about 10 minutes): run 8 NEW runs (seeds 5000 and higher) of five conditions and compare their mean with the 30 final
runs in results.csv (t-test). Single runs can differ between computers, but the means should agree."""
import pandas as pd
from scipy import stats
from simulation import run_one

stored = pd.read_csv("results.csv")
conditions = {"A": {}, "B": {"rules": ()}, "rep=0.3": {"repulsion": 0.3}, "ori=1.0": {"orientation": 1.0}, "att=3.0": {"attraction": 3.0}}

for number, (name, settings) in enumerate(conditions.items()):
    new = pd.Series([run_one(5000 + 100 * number + run, **settings)["outcome"] for run in range(8)])
    old = stored[stored.condition == name].outcome
    p = stats.ttest_ind(old, new, equal_var=False).pvalue
    print("%-8s stored mean %.3f, new mean %.3f, p = %.2f  %s" % (name, old.mean(), new.mean(), p, "agree" if p > 0.01 else "DIFFERENT"))

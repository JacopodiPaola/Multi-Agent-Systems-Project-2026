import pandas as pd
from scipy import stats
from simulation import run_one

stored = pd.read_csv("results.csv")
conditions = {"A": {}, "B": {"rules": ()}, "repulsion=0.3": {"repulsion": 0.3}, "orientation=1.0": {"orientation": 1.0}, "attraction=3.0": {"attraction": 3.0}}

for number, (name, settings) in enumerate(conditions.items()):
    
    new = pd.Series([run_one(5000 + 100 * number + run, **settings)["outcome"] for run in range(8)])
    old = stored[stored.condition == name].outcome
    p = stats.ttest_ind(old, new, equal_var=False).pvalue #welch test again 
    print("%-8s stored mean %.3f, new mean %.3f, p = %.2f  %s" % (name, old.mean(), new.mean(), p, "agree" if p > 0.01 else "DIFFERENT")) #we decided on a very strict p value to run a sanity check
for number, (name,settings) in  enumerate(conditions.items()):
    #to be commented "Trace the eight fresh-seed simulation.run_one() calls and compare only outcome."
    new = pd.Series([run_one(5000 + 100 * number + run, **settings)["outcome"] for run in range(8)])
    old = stored[stored.condition == name].outcome
    p = stats.ttest_ind(old, new, equal_var=False).pvalue  #welch test again
    print("%-8s stored mean %.3f, new mean %.3f, p = %.2f  %s" % (name, old.mean(), new.mean(), p, "agree" if p > 0.01 else "DIFFERENT"))

"""Statistics and figure for the final experiment (reads results.csv, made by run_experiment.py).

Run:  python analysis.py
"""
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

data = pd.read_csv("results.csv")

def cohens_d(a, b):
    """Difference of the means divided by the pooled standard deviation."""
    pooled_sd = (((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2)) ** 0.5
    return (a.mean() - b.mean()) / pooled_sd

school = data[data.condition == "A"].outcome
solitary = data[data.condition == "B"].outcome

# A run is successful if its brightness is more than 2 SD below the mean of the solitary fish
limit = solitary.mean() - 2 * solitary.std(ddof=1)
data["success"] = data.outcome < limit
print("Success limit: %.3f" % limit)

# ---- H1: school versus solitary fish ----
test = stats.ttest_ind(school, solitary, equal_var=False)       # Welch's t-test
print("\nH1: school M = %.3f (SD %.3f), solitary M = %.3f (SD %.3f)" % (school.mean(), school.std(ddof=1), solitary.mean(), solitary.std(ddof=1)))
print("    t(%.1f) = %.2f, p = %.2g, Cohen's d = %.2f" % (test.df, test.statistic, test.pvalue, cohens_d(school, solitary)))

# ---- Table: every condition against the school (A) ----
NUMBER_OF_COMPARISONS = 12
rows = []
for condition in data.condition.unique():
    runs = data[data.condition == condition]
    p = stats.ttest_ind(runs.outcome, school, equal_var=False).pvalue
    rows.append({
        "condition": condition,
        "mean": runs.outcome.mean(),
        "sd": runs.outcome.std(ddof=1),
        "d_vs_A": cohens_d(runs.outcome, school),
        "p_bonferroni": min(1.0, p * NUMBER_OF_COMPARISONS),   # Bonferroni: multiply p by the number of comparisons
        "success_%": 100 * runs.success.mean(),
        "works_%": 100 * runs.works.mean(),
        "together": runs.together.mean(),
    })
table = pd.DataFrame(rows)
print()
print(table.round(3).to_string(index=False))
table.to_csv("results_table.csv", index=False)

# ---- Figure: all runs per condition ----
fig, panels = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=True)
settings = [("rep", "Repulsion radius (BL)", [0.5, 0.4, 0.3, 0.2, 0.1]),
            ("ori", "Orientation radius (BL)", [3.0, 2.5, 2.0, 1.5, 1.0]),
            ("att", "Attraction radius (BL)", [5.5, 5.0, 4.0, 3.5, 3.0])]
for panel, (short, label, radii) in zip(panels, settings):
    for radius in radii:
        name = "A" if radius == radii[0] else short + "=" + str(radius)   # the first radius is the full radius (condition A)
        outcomes = data[data.condition == name].outcome
        panel.scatter([radius] * len(outcomes), outcomes, s=5, alpha=0.35, color="tab:blue")
        panel.plot([radius], [outcomes.mean()], "k_", markersize=14)
    panel.axhline(solitary.mean(), color="tab:red", linestyle="--", linewidth=1)
    panel.set_xlabel(label, fontsize=8)
panels[0].set_ylabel("Mean brightness, last third", fontsize=8)
plt.tight_layout()
plt.savefig("fig_results.png", dpi=200)

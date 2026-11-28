"""Check 1 (about 1 minute): run six of the final runs again with their seeds and compare with results.csv.
On the same computer and the same package versions the numbers are identical. On another computer single runs can differ
a little (tiny rounding differences grow in a school of interacting fish); then use check_means.py."""
import pandas as pd
from simulation import run_one

stored = pd.read_csv("results.csv")
stored = stored.set_index("seed")
tests = [(1000, {}), (1100, {"rules": ()}), (1303, {"repulsion": 0.3}),
         (1800, {"orientation": 1.5}), (1900, {"orientation": 1.0}), (2100, {"attraction": 4.0})]
for seed, settings in tests:
    new = run_one(seed, **settings)["outcome"]
    old = stored.loc[seed, "outcome"]
    print("seed", seed, "stored %.6f" % old, "new %.6f" % new, "OK" if abs(old - new) < 1e-9 else "DIFFERENT")

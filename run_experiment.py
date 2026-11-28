"""Final experiment: 14 conditions x 30 runs = 420 runs. Takes about 1 hour with 2 runs at the same time.

Run from this folder:  python run_experiment.py
Results are added to results.csv (one row per run). If you stop the program, start it again to continue.
"""
from simulation import run_many

RUNS_PER_CONDITION = 30

# Condition name -> settings that differ from the baseline in simulation.py
conditions = {
    "A": {},                                   # school with all three interactions
    "B": {"rules": ()},                        # solitary fish (no social interactions)
}
for value in (0.4, 0.3, 0.2, 0.1):
    conditions["rep=" + str(value)] = {"repulsion": value}
for value in (2.5, 2.0, 1.5, 1.0):
    conditions["ori=" + str(value)] = {"orientation": value}
for value in (5.0, 4.0, 3.5, 3.0):
    conditions["att=" + str(value)] = {"attraction": value}

jobs = []
for condition_number, (name, settings) in enumerate(conditions.items()):
    for run in range(RUNS_PER_CONDITION):
        seed = 1000 + 100 * condition_number + run     # every run has its own seed; the pilot used seeds 1-30
        jobs.append((name, seed, settings))

if __name__ == "__main__":
    run_many(jobs, "results.csv", workers=2)

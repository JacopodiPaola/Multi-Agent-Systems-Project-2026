"""Pilot used to decide the number of runs: conditions A, B and orientation radius 1.5 BL, 30 runs each (seeds 1-30).
The pilot seeds are not used in the final experiment. Takes about 15 minutes. Writes pilot4.csv."""
from simulation import run_many

settings = {"A": {}, "B": {"rules": ()}, "ori=1.5": {"orientation": 1.5}}
jobs = [(name, seed, settings[name]) for seed in range(1, 31) for name in settings]

if __name__ == "__main__":
    run_many(jobs, "pilot4.csv", workers=2)

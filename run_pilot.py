from simulation import run_many

settings = {"A": {}, "B": {"rules": ()}, "ori=1.5": {"orientation": 1.5}}
jobs = [(name, seed, settings[name]) for seed in range(1, 31) for name in settings]

if __name__ == "__main__":
    run_many(jobs, "pilot4.csv", workers=2)

#we run a pilot to design the real experiment. We catched some flaws while running it
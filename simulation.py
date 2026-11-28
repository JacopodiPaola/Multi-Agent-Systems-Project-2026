"""One simulation run of the golden shiner model, plus the measures we use.

This file uses the model from ../shiner_model.py and the helper functions from ../checks/study_code/study_tools.py
without changing them. Radii and speeds are in body lengths (BL) and BL per second.
"""
import os
import sys
from multiprocessing import Pool
import numpy as np
import pandas as pd

# The repository folder is one level above this folder
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "checks", "study_code"))

from shiner_model import GoldenShinersModel, field, compute_group_metrics
import study_tools

# Settings that are the same in every experiment
N_FISH = 20
STEPS = 6000                  # 6000 steps of 0.125 s = 750 s
MEASURE_EVERY = 10            # school measures are taken every 10th step of the last third
LINK_DISTANCE = 5.5           # fish closer than this are counted as "in one group"

ALL_RULES = ("repulsion", "orientation", "attraction")


def run_one(seed, repulsion=0.5, orientation=3.0, attraction=5.5, rules=ALL_RULES,
            min_speed=0.2, max_speed=1.0, steps=STEPS):
    """Run the model once and return the results of this run as a dictionary."""
    model = GoldenShinersModel(
        n_fish=N_FISH,
        seed=seed,
        repulsion_radius=repulsion,
        orientation_radius=orientation,
        attraction_radius=attraction,
        enabled_rules=tuple(rules),   # an empty tuple () means: solitary fish
        minimumSpeed=min_speed,
        maximumSpeed=max_speed,
        lightField=field,
    )

    brightness = []        # average brightness at the fish positions, one value per step
    school_measures = []   # measures of the school, taken in the last third only
    last_third_starts = steps - steps // 3

    for step in range(steps):
        model.step()

        # the brightness of the light field at the height (y) of every fish
        heights = [fish.position[1] for fish in model.agents]
        brightness.append(field.brightness(np.array(heights)).mean())

        if step >= last_third_starts and (step - last_third_starts) % MEASURE_EVERY == 0:
            distances = study_tools.pair_distances(study_tools.fish_positions(model))
            metrics = compute_group_metrics(model)
            largest_group = study_tools.largest_group_size(distances, LINK_DISTANCE) / N_FISH
            school_measures.append([metrics["Polarization"], metrics["Rotation"], largest_group, distances.min()])

    school_measures = np.array(school_measures)
    polarization = school_measures[:, 0]
    rotation = school_measures[:, 1]
    largest_group = school_measures[:, 2]
    closest_pair = school_measures[:, 3]

    # main outcome: average brightness in the last third of the run (low = close to the dark region)
    outcome = np.mean(brightness[last_third_starts:])

    # share of the measured moments in which the school was together / had a collision / was ordered
    together = np.mean(largest_group >= study_tools.TOGETHER_FRACTION)
    collisions = np.mean(closest_pair < study_tools.COLLISION_DISTANCE)
    ordered = np.mean((polarization >= study_tools.ORDER_THRESHOLD) | (rotation >= study_tools.ORDER_THRESHOLD))

    # a school "works" if it is together, has hardly any collisions and is ordered
    works = bool(together >= study_tools.TOGETHER_TIME and collisions <= study_tools.COLLISION_TIME and ordered >= 0.5)

    return {
        "seed": seed,
        "outcome": outcome,
        "together": together,
        "collisions": collisions,
        "ordered": ordered,
        "works": works,
    }


def run_job(job):
    """Run one job, a tuple (condition name, seed, settings), and add the condition name to the result."""
    condition, seed, settings = job
    result = run_one(seed, **settings)
    result["condition"] = condition
    return result


def run_many(jobs, csv_file, workers=2):
    """Run many jobs and add every result to csv_file as soon as it is ready.

    Runs that are already in csv_file are skipped, so you can stop the program and start it again later.
    Every run gets a new process (maxtasksperchild=1), because the model keeps some memory after a run,
    and a long series of runs in one process would run out of memory.
    workers = number of runs at the same time (use 1 on a slow computer).
    """
    done = set()
    if os.path.exists(csv_file):
        old = pd.read_csv(csv_file)
        done = set(zip(old.condition, old.seed))
    todo = [job for job in jobs if (job[0], job[1]) not in done]
    print(len(todo), "runs to do,", len(done), "already done")

    with Pool(processes=workers, maxtasksperchild=1) as pool:
        for result in pool.imap(run_job, todo):
            has_header = os.path.exists(csv_file)
            pd.DataFrame([result]).to_csv(csv_file, mode="a", header=not has_header, index=False)
            print(result["condition"], result["seed"])

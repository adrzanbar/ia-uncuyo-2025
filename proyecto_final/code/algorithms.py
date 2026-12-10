#!/usr/bin/env python3
"""
Algorithm factories for the fraction encoding.

All five multi-objective algorithms run on the same real-coded vector
with pymoo's standard sampling, SBX crossover, and polynomial
mutation; the only addition is the canonization repair step.
"""

from pymoo.algorithms.moo.age2 import AGEMOEA2
from pymoo.algorithms.moo.moead import MOEAD
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.algorithms.moo.sms import SMSEMOA
from pymoo.algorithms.moo.spea2 import SPEA2
from pymoo.util.ref_dirs import get_reference_directions

from problem import CanonizeRepair

ALGORITHM_NAMES = ["NSGA-II", "SPEA2", "MOEA/D", "SMS-EMOA", "AGE-MOEA-II"]


def create_algorithm(name, pop_size=100, seed=None):
    repair = CanonizeRepair()
    if name == "NSGA-II":
        return NSGA2(pop_size=pop_size, repair=repair, seed=seed)
    if name == "SPEA2":
        return SPEA2(pop_size=pop_size, repair=repair, seed=seed)
    if name == "MOEA/D":
        ref_dirs = get_reference_directions("das-dennis", 2, n_partitions=pop_size - 1)
        return MOEAD(ref_dirs=ref_dirs, repair=repair, seed=seed)
    if name == "SMS-EMOA":
        return SMSEMOA(pop_size=pop_size, repair=repair, seed=seed)
    if name == "AGE-MOEA-II":
        return AGEMOEA2(pop_size=pop_size, repair=repair, seed=seed)
    raise ValueError(f"unknown algorithm {name!r}; expected one of {ALGORITHM_NAMES}")


def create_all_algorithms(pop_size=100, seed=None):
    return {name: create_algorithm(name, pop_size=pop_size, seed=seed)
            for name in ALGORITHM_NAMES}

#!/usr/bin/env python3
"""
pymoo problem for the feasible-prefix fraction encoding.

Variables are the full encoding vector in [0, 1]^L (order keys +
trip-fraction keys), so the standard real-coded sampling, SBX
crossover, and polynomial mutation apply unchanged. Objectives are
(VKT kilometres, CO2 kilograms) of the decoded solution. Canonization
(unused fraction genes set to 1.0) runs as the mating repair step.
"""

import sys
from pathlib import Path

import numpy as np
from pymoo.core.problem import ElementwiseProblem
from pymoo.core.repair import Repair

sys.path.insert(0, str(Path(__file__).parent))
from encoding import Instance, canonicalize, evaluate  # noqa: E402


class CanonizeRepair(Repair):
    """Rewrite unused fraction genes to 1.0 after crossover/mutation."""

    def _do(self, problem, X, **kwargs):
        X = np.asarray(X, dtype=float)
        instance = problem.instance
        for i in range(X.shape[0]):
            X[i] = canonicalize(X[i], instance)
        return X


class FractionEncodingProblem(ElementwiseProblem):
    """Bi-objective GACARP under the feasible-prefix fraction encoding."""

    def __init__(self, instance=None):
        self.instance = instance if instance is not None else Instance()
        super().__init__(
            n_var=self.instance.vector_length,
            n_obj=2,
            n_ieq_constr=0,
            xl=0.0,
            xu=1.0,
            vtype=float,
        )

    def _evaluate(self, x, out, *args, **kwargs):
        vkt, co2, _unreachable, _n_trips = evaluate(x, self.instance)
        out["F"] = np.array([vkt, co2])


def create_problem(instance=None):
    return FractionEncodingProblem(instance=instance)


if __name__ == "__main__":
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.optimize import minimize

    problem = create_problem()
    print(f"Problem: n_var={problem.n_var}, objectives VKT/CO2, "
          f"instance tasks={problem.instance.n}, frac genes={problem.instance.frac_length}")
    algorithm = NSGA2(pop_size=20, repair=CanonizeRepair(), seed=1)
    result = minimize(
        problem, algorithm, termination=("n_gen", 3), seed=1, verbose=False)
    print(f"Smoke run: {len(result.pop)} individuals, "
          f"best VKT={result.F[:, 0].min():.1f} km, best CO2={result.F[:, 1].min():.1f} kg")

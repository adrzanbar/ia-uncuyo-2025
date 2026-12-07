import argparse

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


ALGORITHMS = ["Random", "BFS", "DFS", "DLS-50", "DLS-75", "DLS-100", "UCS", "A*"]

# CLI flag suffix -> column in results.csv
METRIC_FLAGS = {
    "states": "states_n",
    "actions": "actions_count",
    "cost": "actions_cost",
    "time": "time",
}


def create_individual_boxplots(exclude=None):
    exclude = exclude or {}
    df = pd.read_csv("../results.csv")

    # Rows are written two per (algorithm, environment): the Uniform Cost run
    # first and the Vertical Cost run second.
    df["environment"] = (
        df.groupby(["algorithm_name", "env_n"])
        .cumcount()
        .map({0: "Uniform Cost", 1: "Vertical Cost"})
    )

    # Only runs that reached the goal have states/actions/cost/time to compare;
    # failed runs carry a 0 placeholder in the action columns.
    found = df[df["solution_found"] == True]

    plt.style.use("default")
    sns.set_palette("Set2")

    metrics = ["states_n", "actions_count", "actions_cost", "time"]
    metric_labels = [
        "States Explored",
        "Actions Count",
        "Actions Cost",
        "Time (seconds)",
    ]
    filenames = {
        "states_n": "../images/boxplot_states.png",
        "actions_count": "../images/boxplot_actions.png",
        "actions_cost": "../images/boxplot_cost.png",
        "time": "../images/boxplot_time.png",
    }

    for metric, label in zip(metrics, metric_labels):
        algorithm_order = [a for a in ALGORITHMS if a not in exclude.get(metric, ())]
        plt.figure(figsize=(14, 8))
        sns.boxplot(
            data=found,
            x="algorithm_name",
            y=metric,
            hue="environment",
            order=algorithm_order,
        )
        plt.title(f"{label} by Algorithm and Environment", fontsize=16, fontweight="bold")
        plt.xlabel("Algorithm", fontsize=14)
        plt.ylabel(label, fontsize=14)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        if metric == "time":
            plt.ticklabel_format(style="plain", axis="y")
        plt.tight_layout()
        plt.savefig(filenames[metric], dpi=300, bbox_inches="tight")
        print(f"Saved {filenames[metric]}")
        plt.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Boxplots de results.csv")
    parser.add_argument(
        "--exclude",
        default="",
        help="algoritmos a omitir de todos los gráficos (ej: Random,DFS)",
    )
    for flag in METRIC_FLAGS:
        parser.add_argument(
            f"--exclude-{flag}",
            default="",
            help=f"algoritmos a omitir del gráfico de {flag}",
        )
    args = parser.parse_args()

    def parse(value):
        return [name.strip() for name in value.split(",") if name.strip()]

    exclude = {
        metric: parse(args.exclude) + parse(getattr(args, f"exclude_{flag}"))
        for flag, metric in METRIC_FLAGS.items()
    }

    unknown = sorted({name for names in exclude.values() for name in names} - set(ALGORITHMS))
    if unknown:
        parser.error(f"algoritmos desconocidos: {', '.join(unknown)}")

    create_individual_boxplots(exclude)
    print("\nAll plots have been generated successfully!")

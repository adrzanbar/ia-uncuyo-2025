import argparse
import glob
import json
import os

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns


def load_recordings(data_dir):
    rows = []
    for path in glob.glob(os.path.join(data_dir, "*.json")):
        with open(path) as f:
            meta = json.load(f)
        size = meta.get("environment_size") or [None, None]
        rows.append(
            {
                "agent": meta.get("agent_type"),
                "environment_size": size[0],
                "dirt_rate": meta.get("dirt_rate"),
                "final_performance": meta.get("final_performance"),
                "total_actions": meta.get("total_actions"),
            }
        )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(
        description="Create grouped boxplots for multiple agents across dirt rates."
    )
    parser.add_argument("data_dir", help="Directory with the recorded JSON games")
    parser.add_argument("--out-prefix", default="boxplot", help="Output file prefix")
    args = parser.parse_args()

    df = load_recordings(args.data_dir)

    for dirt_rate, df_rate in df.groupby("dirt_rate"):
        sns.boxplot(
            data=df_rate,
            x="environment_size",
            y="final_performance",
            hue="agent",
        )
        plt.title(f"Agents comparison. Dirt Rate = {dirt_rate}")
        plt.tight_layout()
        out_file = f"{args.out_prefix}-{dirt_rate}.png"
        plt.savefig(out_file)
        plt.close()
        print(f"Saved {out_file}")


if __name__ == "__main__":
    main()

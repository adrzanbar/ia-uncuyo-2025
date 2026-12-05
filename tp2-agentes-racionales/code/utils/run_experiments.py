import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GAME_DATA = Path(__file__).resolve().parent.parent / "game_data"

AGENTS = [
    "random_agent.py",
    "simple_reflex_agent.py",
    "simple_reflex_agent_with_state.py",
]
SIZES = [2, 4, 8, 16, 32, 64, 128]
DIRT_RATES = [0.1, 0.2, 0.4, 0.8]
SEEDS = range(1, 11)
WORKERS = 4


def run(agent, size, dirt_rate, seed):
    out_path = GAME_DATA / f"{agent}_{size}_{dirt_rate}_{seed}.json"
    if out_path.exists():
        try:
            with open(out_path) as f:
                data = json.load(f)
            if data.get("final_performance") is not None:
                return
        except (json.JSONDecodeError, OSError):
            pass

    out = subprocess.run(
        [
            sys.executable, "run_agent.py",
            "--agent-file", f"student_agents/{agent}",
            "--size", str(size),
            "--dirt-rate", str(dirt_rate),
            "--seed", str(seed),
            "--verbose",
        ],
        capture_output=True,
        text=True,
    ).stdout

    performance = int(re.search(r"Final performance: (\d+)", out).group(1))
    actions = int(re.search(r"Actions executed: (\d+)", out).group(1))
    agent_type = re.search(r"Loaded agent class: (\w+)", out).group(1)

    record = {
        "agent_type": agent_type,
        "environment_size": [size, size],
        "dirt_rate": dirt_rate,
        "final_performance": performance,
        "total_actions": actions,
    }
    with open(GAME_DATA / f"{agent}_{size}_{dirt_rate}_{seed}.json", "w") as f:
        json.dump(record, f)


GAME_DATA.mkdir(exist_ok=True)

jobs = [
    (agent, size, dirt_rate, seed)
    for agent in AGENTS
    for size in SIZES
    for dirt_rate in DIRT_RATES
    for seed in SEEDS
]

with ThreadPoolExecutor(max_workers=WORKERS) as pool:
    list(pool.map(lambda job: run(*job), jobs))

print(f"Wrote {len(jobs)} recordings to {GAME_DATA}")
import csv
import os

from decision_tree_learning import (
    Example,
    decision_tree_learning,
    entropy,
    importance,
)

TARGET = "play"


def load_examples(path: str) -> tuple[list[Example], list[str]]:
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        attributes = [c for c in reader.fieldnames if c != TARGET]
    examples = [({a: r[a] for a in attributes}, r[TARGET]) for r in rows]
    return examples, attributes


def predict(tree, example: Example) -> str:
    if isinstance(tree, str):
        return tree
    (attr, branches), = tree.items()
    return predict(branches[example[0][attr]], example)


def accuracy(tree, examples: list[Example]) -> float:
    hits = sum(predict(tree, e) == e[1] for e in examples)
    return hits / len(examples)


def print_tree(tree, indent: int = 0) -> None:
    pad = "  " * indent
    if isinstance(tree, str):
        print(f"{pad}-> {tree}")
        return
    (attr, branches), = tree.items()
    print(f"{pad}[{attr}]")
    for v in sorted(branches):
        print(f"{pad}  = {v}:")
        print_tree(branches[v], indent + 2)


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "..", "..", "data", "tennis.csv")
    examples, attributes = load_examples(path)

    print(f"Entropía inicial: {entropy(examples):.4f}\n")

    print("Ganancia de información:")
    for a in sorted(attributes, key=lambda a: -importance(a, examples)):
        print(f"  {a:<9} {importance(a, examples):.4f}")
    print()

    tree = decision_tree_learning(examples, attributes, examples)
    print("Árbol aprendido:")
    print_tree(tree)
    print(f"\nAccuracy: {accuracy(tree, examples):.4f}")


if __name__ == "__main__":
    main()
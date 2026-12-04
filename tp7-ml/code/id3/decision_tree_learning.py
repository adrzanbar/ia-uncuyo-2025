import math
from collections import Counter
from typing import TypeAlias

Example: TypeAlias = tuple[dict[str, str], str]
Tree: TypeAlias = "str | dict[str, dict[str, Tree]]"


def decision_tree_learning(
    examples: list[Example],
    attributes: list[str],
    parent_examples: list[Example],
) -> Tree:
    if not examples:
        return plurality_value(parent_examples)
    elif all(e[1] == examples[0][1] for e in examples):
        return examples[0][1]
    elif not attributes:
        return plurality_value(examples)
    else:
        split_attr = max(attributes, key=lambda a: importance(a, examples))
        tree = {split_attr: {}}
        for v_k in sorted({e[0][split_attr] for e in examples}):
            exs = [e for e in examples if e[0][split_attr] == v_k]
            subtree = decision_tree_learning(
                exs, [x for x in attributes if x != split_attr], examples
            )
            tree[split_attr][v_k] = subtree
        return tree


def importance(attr: str, examples: list[Example]) -> float:
    return entropy(examples) - remainder(attr, examples)


def remainder(attr: str, examples: list[Example]) -> float:
    total = len(examples)
    groups: dict[str, list[Example]] = {}
    for e in examples:
        groups.setdefault(e[0][attr], []).append(e)
    return sum((len(sv) / total) * entropy(sv) for sv in groups.values())


def entropy(examples: list[Example]) -> float:
    counts = Counter(e[1] for e in examples)
    total = len(examples)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def plurality_value(examples: list[Example]) -> str:
    counts = Counter(e[1] for e in examples)
    return max(counts, key=counts.get)
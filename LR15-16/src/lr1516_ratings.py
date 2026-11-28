"""Подсчёт согласия по двум заполненным слепым бланкам."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path


def read_ballot(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = {}
        for row in csv.DictReader(source):
            index, *scores, forbidden = (int(row[key]) for key in ("id", "k1", "k2", "k3", "k4", "forbidden"))
            assert index not in rows and all(1 <= score <= 5 for score in scores) and forbidden in (0, 1), row
            weighted = sum(w * x for w, x in zip((35, 20, 25, 20), scores))
            accepted = not forbidden and min(scores[:3]) >= 4 and weighted >= 400
            rows[index] = dict(scores=scores, forbidden=forbidden, weighted=weighted / 100, accepted=accepted,
                               note=row.get("note", ""))
    assert set(rows) == set(range(1, 13)), "Нужно ровно 12 оценённых афиш"
    return rows


def agreement(first, second):
    assert len(first) == len(second) and first
    n = len(first)
    cells = {f"{int(a)}{int(b)}": sum(x == a and y == b for x, y in zip(first, second))
             for a in (False, True) for b in (False, True)}
    observed = Fraction(cells["11"] + cells["00"], n)
    p, q = sum(first), sum(second)
    expected = Fraction(p * q + (n - p) * (n - q), n * n)
    kappa = (observed - expected) / (1 - expected) if expected < 1 else None
    return cells, observed, expected, kappa


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--key", type=Path, help="Ключ нужен только после проверки κ")
    args = parser.parse_args()
    first, second = read_ballot(args.first), read_ballot(args.second)
    cells, observed, expected, kappa = agreement([first[i]["accepted"] for i in range(1, 13)],
                                                  [second[i]["accepted"] for i in range(1, 13)])
    stable = kappa is not None and kappa >= Fraction(2, 5)
    result = dict(cells=cells, observed=str(observed), expected=str(expected),
                  kappa=str(kappa) if kappa is not None else None, repeat_blind=not stable)
    if args.key and stable:
        key = json.loads(args.key.read_text(encoding="utf-8"))
        assert set(key) == {str(i) for i in first} and set(key.values()) == {f"{s}{i}" for s in "AB" for i in range(1, 7)}
        result["by_image"] = {key[str(i)]: [first[i], second[i]] for i in range(1, 13)}
    print(json.dumps(result, ensure_ascii=False, indent=2))

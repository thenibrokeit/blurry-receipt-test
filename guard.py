"""Which bad readings would each check have stopped?

usage: guard.py answers.json KIND ONE_READING.json [SECOND_READING.json]

A receipt is held for a person when a check fires. Three checks, no answers used:
  blank   an amount was left empty, or there was no usable answer
  adds    the line amounts do not add up to the total
  twice   two separate readings do not give the same amounts
"""
import json, sys


def num(x):
    try:
        return round(float(str(x).replace("$", "").replace(",", "")), 2)
    except ValueError:
        return None


def amounts(r):
    a = r["answer"] if isinstance(r["answer"], dict) else {}
    return [num(x.get("price")) if isinstance(x, dict) else None for x in a.get("items") or []] + [num(a.get("total"))]


def checks(first, second=None):
    """The checks that fire for one receipt."""
    fired = set()
    if None in first or len(first) < 2:
        fired.add("blank")
    elif abs(sum(first[:-1]) - first[-1]) >= 0.005:
        fired.add("adds")
    if second is not None and first != second:
        fired.add("twice")
    return fired


if __name__ == "__main__":
    real, kind = json.load(open(sys.argv[1])), sys.argv[2]
    runs = [json.load(open(p))["results"] for p in sys.argv[3:]]
    rows = []
    for i, truth in sorted(real.items()):
        if any(f"{i}-{kind}" not in r for r in runs):   # not read, for example with --limit
            continue
        got = [amounts(r[f"{i}-{kind}"]) for r in runs]
        want = [p for _, p in truth["items"]] + [truth["total"]]
        rows.append((i, got[0] == want, checks(*got)))
    rules = {"no check": set(), "adds": {"blank", "adds"}, "twice": {"blank", "twice"}, "adds + twice": {"blank", "adds", "twice"}}
    for rule, use in rules.items():
        if "twice" in rule and len(runs) < 2:
            continue
        ok = [(i, right) for i, right, f in rows if not f & use]
        bad = [i for i, right in ok if not right]
        held_good = sum(right for _, right, f in rows if f & use)
        print(f"{kind:6} {rule:13} accepted {len(ok):2}  wrong among accepted {len(bad):2} {bad}  held {len(rows)-len(ok):2} (of which fine {held_good})")

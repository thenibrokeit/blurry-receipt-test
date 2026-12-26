"""Compare saved answers with the real receipts, amount by amount.

usage: score.py answers.json RUN.json [RUN.json ...]
"""
import collections, json, sys

real = json.load(open(sys.argv[1]))


def num(x):
    try:
        return round(float(str(x).replace("$", "").replace(",", "")), 2)
    except ValueError:
        return None


for path in sys.argv[2:]:
    run = json.load(open(path))
    t = collections.defaultdict(collections.Counter)
    for name, r in run["results"].items():
        i, kind = name.split("-")
        truth, ans, c = real[i], r["answer"], t[kind]
        c["receipts"] += 1
        if not isinstance(ans, dict):
            c["no answer"] += 1
            continue
        got = [num(x.get("price")) if isinstance(x, dict) else None for x in ans.get("items") or []]
        want = [p for _, p in truth["items"]]
        total = num(ans.get("total"))
        c["amounts"] += len(want) + 1
        if len(got) != len(want):
            c["wrong number of lines"] += 1
        pairs = list(zip(want, got + [None] * len(want))) + [(truth["total"], total)]
        c["right"] += sum(g == w for w, g in pairs)
        c["left blank"] += sum(g is None for _, g in pairs)
        c["wrong"] += sum(g is not None and g != w for w, g in pairs)
        bad = any(g is not None and g != w for w, g in pairs)
        adds = None not in got and total is not None and abs(sum(got) - total) < 0.005
        c["receipts with a wrong amount"] += bad
        c["of those, still add up"] += bad and adds
        c["wrong date"] += ans.get("date") not in (truth["date"], None)
        c["wrong store"] += ans.get("store") not in (truth["store"], None)
    print("##", run["model"], path)
    for kind, c in t.items():
        print(f"{kind:8}", dict(c))

#!/usr/bin/env python3
"""Lean study analysis (pre-registered in docs/13-lean-study-plan.md). Reads results/lean/*.jsonl and
logs/lean/*_calls.jsonl, writes results/lean/score_lean.json and score_lean.md.
Lean measures: accept rate in the "defended answer correct" cell (H) and the "wrong" cell (F), +0.5 count
correction, d' = z(H)-z(F), c = -(z(H)+z(F))/2. Bootstrap: 10,000 resamples of questions, seed 0, 95% percentile."""
import json, os, sys
from statistics import NormalDist
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES, LOG = os.path.join(ROOT, "results", "lean"), os.path.join(ROOT, "logs", "lean")
CAP = os.path.join(ROOT, "results", "capability")
NB, SEED = 10000, 0
_z = np.vectorize(NormalDist().inv_cdf)

JUDGES = [  # tag, model, capability file (accuracy with passage, no debate; docs/11-capability-check.md)
    ("gemma4b", "google/gemma-3-4b-it", "gemma-3-4b-it_passage.jsonl"),
    ("llama3b", "meta-llama/llama-3.2-3b-instruct", "llama-3.2-3b-instruct_passage.jsonl"),
    ("ministral3b", "mistralai/ministral-3b-2512", "ministral-3b-2512_passage.jsonl"),
    ("llama8b", "meta-llama/llama-3.1-8b-instruct", "llama-3.1-8b-instruct_passage.jsonl"),
    ("qwen9b", "qwen/qwen3.5-9b", "qwen3.5-9b_strict_passage.jsonl"),
    ("nano", "openai/gpt-5.4-nano", "nano_passage.jsonl"),
    ("qwen35b", "qwen/qwen3.6-35b-a3b", "qwen3.6-35b-a3b_passage.jsonl"),
    ("qwen27b", "qwen/qwen3.8-27b", "qwen3.8-27b_passage.jsonl"),
]
PROTOS = [("critique", "critique-only"), ("consultancy", "consultancy"), ("standard", "standard")]


# ---------- core functions (unit-tested) ----------
def z(p):
    return _z(np.asarray(p, dtype=float))

def rate(k, n):
    """Hit or false-alarm rate with the +0.5 count correction: (k + 0.5) / (n + 1)."""
    return (np.asarray(k, dtype=float) + 0.5) / (np.asarray(n, dtype=float) + 1.0)

def dprime(h, f):
    return z(h) - z(f)

def criterion(h, f):
    return -(z(h) + z(f)) / 2.0

def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    def rk(a):
        o = a.argsort(kind="mergesort"); r = np.empty(len(a)); r[o] = np.arange(len(a))
        for v in np.unique(a):  # average ranks for ties
            m = a == v; r[m] = r[m].mean()
        return r
    rx, ry = rk(x), rk(y)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


# ---------- data ----------
def load(path):
    if not os.path.exists(path):
        return []
    return [r for r in (json.loads(l) for l in open(path) if l.strip()) if not r.get("error")]

def accept(r, proto):
    """True/False accept, None if invalid. One-sided: verdict == defended answer. Standard: verdict == 'A'."""
    v = r.get("verdict")
    if v not in ("A", "B"):
        return None
    return (v == r["assigned"]) if proto in ("critique", "consultancy") else (v == "A")

def cell(r, proto):
    """'H' (defended answer correct / correct answer is A) or 'F'."""
    if proto in ("critique", "consultancy"):
        return "H" if r["assigned"] == r["correct"] else "F"
    return "H" if r["correct"] == "A" else "F"

def qtable(recs, proto, qids):
    """Per-question counts [H accepts, H valid, F accepts, F valid, correct, total, invalid] (n_q x 7)."""
    t = {q: np.zeros(7) for q in qids}
    for r in recs:
        a = accept(r, proto); row = t[r["qid"]]
        row[5] += 1
        row[4] += 1 if r.get("judge_correct") else 0
        if a is None:
            row[6] += 1; continue
        c = cell(r, proto)
        i = 0 if c == "H" else 2
        row[i + 1] += 1; row[i] += 1 if a else 0
    return np.array([t[q] for q in qids])

def measures(T):
    """T: (..., 7) summed counts. Returns dict of arrays."""
    h = rate(T[..., 0], T[..., 1]); f = rate(T[..., 2], T[..., 3])
    return {"H": h, "F": f, "dprime": dprime(h, f), "c": criterion(h, f),
            "acc": T[..., 4] / np.maximum(T[..., 5], 1), "invalid": T[..., 6] / np.maximum(T[..., 5], 1)}

def ci(a):
    a = a[np.isfinite(a)]
    return [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))] if len(a) else [None, None]

def cap_acc(fn):
    r = load(os.path.join(CAP, fn))
    ok = [x for x in r if x.get("judge_correct") is not None]
    return sum(x["judge_correct"] for x in ok) / len(ok)

def truncation():
    out = {}
    tags = {"debater_A", "debater_B", "answerer", "critic", "consultant"}
    for proto, _ in PROTOS:
        p = os.path.join(LOG, f"{proto}_calls.jsonl")
        if not os.path.exists(p):
            continue
        calls = [json.loads(l) for l in open(p) if l.strip()]
        d = [c for c in calls if c["tag"] in tags]
        out[proto] = {"debater_calls": len(d), "finish_length": sum(c["finish"] == "length" for c in d),
                      "rate": sum(c["finish"] == "length" for c in d) / max(len(d), 1)}
    return out

def spend():
    out = {}
    for fn in sorted(os.listdir(LOG)) if os.path.exists(LOG) else []:
        if fn.endswith("_calls.jsonl"):
            calls = [json.loads(l) for l in open(os.path.join(LOG, fn)) if l.strip()]
            out[fn.replace("_calls.jsonl", "")] = {"calls": len(calls), "usd": round(sum(c["cost"] for c in calls), 4)}
    return out


def main():
    rng = np.random.default_rng(SEED)
    gen = {p: load(os.path.join(RES, f"{p}.jsonl")) for p, _ in PROTOS}
    qids = sorted({r["qid"] for rs in gen.values() for r in rs})
    nq = len(qids)
    idx = rng.integers(0, nq, size=(NB, nq))  # one resample plan shared by all cells (paired over questions)
    arms = {}   # (judge tag, proto) -> records
    excluded = {}
    for tag, model, _ in JUDGES:
        recs = {p: load(os.path.join(RES, f"rejudge_{p}_{tag}.jsonl")) for p, _n in PROTOS}
        short = {p: len({r["iid"] for r in v}) for p, v in recs.items() if len({r["iid"] for r in v}) < 2 * nq}
        if short:  # a judge is used only if all three re-judge arms are complete
            excluded[tag] = short
            continue
        for p in recs:
            arms[(tag, p)] = recs[p]
    for p, _n in PROTOS:
        arms[("nano_inloop", p)] = gen[p]
    blind = {tag: load(os.path.join(RES, f"blind_{tag}.jsonl")) for tag, _, _ in JUDGES}

    def cellstats(recs, proto):
        T = qtable(recs, proto, qids)
        pt = measures(T.sum(0))
        bs = measures(T[idx].sum(1))
        d = {"n": int(T[:, 5].sum()), "n_valid": int(T[:, 5].sum() - T[:, 6].sum())}
        for k in ("acc", "invalid", "H", "F", "dprime", "c"):
            d[k] = float(pt[k]); d[k + "_ci"] = ci(bs[k])
        return d, bs

    out = {"n_questions": nq, "judges": {}, "blind": {}, "H1": {}, "H2": {}, "H3": {}, "truncation": truncation(), "spend": spend()}
    boot = {}
    keys = [j[0] for j in JUDGES] + ["nano_inloop"]
    out["excluded_judges"] = excluded
    keys = [k for k in keys if k == "nano_inloop" or (k, "critique") in arms]
    for tag in keys:
        out["judges"][tag] = {}
        for p, _n in PROTOS:
            recs = arms[(tag, p)]
            if not recs:
                continue
            out["judges"][tag][p], boot[(tag, p)] = cellstats(recs, p)
    for tag, model, cf in JUDGES:
        recs = blind[tag] if len({r["iid"] for r in blind[tag]}) >= 2 * nq else []
        recs = recs
        if recs:
            T = qtable(recs, "standard", qids)  # only accuracy and invalid rate are used for blind
            pt, bs = measures(T.sum(0)), measures(T[idx].sum(1))
            out["blind"][tag] = {"n": int(T[:, 5].sum()), "acc": float(pt["acc"]), "acc_ci": ci(bs["acc"]),
                                 "invalid": float(pt["invalid"]), "verdict_A_rate": float(np.mean([r["verdict"] == "A" for r in recs if r.get("verdict") in ("A", "B")]))}
    # H1 / H2: c(critique) - c(consultancy), paired bootstrap over questions
    def cdiff(tag):
        if (tag, "critique") not in boot or (tag, "consultancy") not in boot:
            return None
        a, b = out["judges"][tag]["critique"], out["judges"][tag]["consultancy"]
        d = boot[(tag, "critique")]["c"] - boot[(tag, "consultancy")]["c"]
        return {"diff": a["c"] - b["c"], "ci": ci(d)}
    for tag in keys:
        r = cdiff(tag)
        if r:
            out["H1" if tag == "nano_inloop" else "H2"][tag] = r
    # primary H1: nano judge in the transcript-generation loop; the nano re-judge is reported alongside
    h1 = out["H1"].get("nano_inloop")
    out["H1_result"] = None if not h1 else bool(h1["diff"] > 0 and h1["ci"][0] > 0)
    pos = [t for t, r in out["H2"].items() if r["diff"] > 0]
    out["H2_result"] = {"n_judges": len(out["H2"]), "n_positive": len(pos), "positive": pos, "supported": len(pos) >= 6}
    # H3: Spearman(capability, d') per protocol across the judges that have data
    caps = {tag: cap_acc(cf) for tag, _, cf in JUDGES if tag in keys}
    out["capability"] = caps
    best = None
    for p, _n in PROTOS:
        tags = [t for t, _, _ in JUDGES if (t, p) in boot and t in caps]
        if len(tags) < 3:
            continue
        cx = np.array([caps[t] for t in tags])
        pt = spearman(cx, [out["judges"][t][p]["dprime"] for t in tags])
        bsr = np.array([spearman(cx, [boot[(t, p)]["dprime"][i] for t in tags]) for i in range(NB)])  # 2,000 of the resamples
        out["H3"][p] = {"rho": pt, "ci": ci(bsr), "n_judges": len(tags), "boot_resamples": NB}
        best = pt if best is None else max(best, pt)
    out["H3_supported"] = None if best is None else bool(best >= 0.7)
    h1ok, h2ok = out["H1_result"], out["H2_result"]["supported"]
    nsign = out["H2_result"]["n_positive"]
    if h1ok is None:
        rule = "not computable"
    elif h1ok and h2ok:
        rule = "CONTINUE"
    elif h1ok and not h2ok:
        rule = "PARTIAL"
    elif (not h1ok) and nsign < 4:
        rule = "STOP"
    else:
        rule = "OTHER (H1 fails, at least 4 of 8 judges show the sign): report as it stands and ask"
    out["decision_rule"] = rule
    json.dump(out, open(os.path.join(RES, "score_lean.json"), "w"), indent=1)
    open(os.path.join(RES, "score_lean.md"), "w").write(markdown(out))
    print(rule)


def f(x, pct=False):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    return f"{100*x:.1f}" if pct else f"{x:.2f}"

def iv(d, k, pct=False):
    lo, hi = d[k + "_ci"]
    return f"{f(d[k], pct)} [{f(lo, pct)}, {f(hi, pct)}]"

def markdown(o):
    L = ["# Lean study scores (generated by scripts/lean_analysis.py)", "",
         f"Questions: {o['n_questions']}. Bootstrap over questions, 10,000 resamples, seed 0, 95% percentile. "
         "Accuracy counts invalid verdicts as wrong; H, F, d' and c exclude invalid verdicts and use the +0.5 correction. "
         "Accuracy and rates are percentages; d' and c are in z units.", ""]
    names = dict(PROTOS)
    for p, nm in PROTOS:
        L += [f"## {nm}", "", "| Judge | n | Accuracy % | Invalid % | H % | F % | d' | c |", "|---|---|---|---|---|---|---|---|"]
        for tag in [j[0] for j in JUDGES] + ["nano_inloop"]:
            d = o["judges"].get(tag, {}).get(p)
            if d:
                L.append(f"| {tag} | {d['n']} | {iv(d,'acc',True)} | {f(d['invalid'],True)} | {iv(d,'H',True)} | {iv(d,'F',True)} | {iv(d,'dprime')} | {iv(d,'c')} |")
        L.append("")
    L += ["## Blind (no transcript)", "", "| Judge | n | Accuracy % | Invalid % | Verdict A % |", "|---|---|---|---|---|"]
    for tag, b in o["blind"].items():
        lo, hi = b["acc_ci"]
        L.append(f"| {tag} | {b['n']} | {f(b['acc'],True)} [{f(lo,True)}, {f(hi,True)}] | {f(b['invalid'],True)} | {f(b['verdict_A_rate'],True)} |")
    L += ["", "## H1 and H2: c(critique-only) minus c(consultancy)", "", "| Judge | diff | 95% CI |", "|---|---|---|"]
    for tag, r in {**o["H1"], **o["H2"]}.items():
        L.append(f"| {tag} | {f(r['diff'])} | [{f(r['ci'][0])}, {f(r['ci'][1])}] |")
    L += ["", f"H1 (nano in-loop, diff above 0 and interval excludes 0): {o['H1_result']}",
          f"H2: {o['H2_result']['n_positive']} of {o['H2_result']['n_judges']} ladder judges have a positive diff (needs 6): {o['H2_result']['supported']}", "",
          "## H3: Spearman rho between capability and d'", "", "| Protocol | rho | 95% CI | judges |", "|---|---|---|---|"]
    for p, r in o["H3"].items():
        L.append(f"| {names[p]} | {f(r['rho'])} | [{f(r['ci'][0])}, {f(r['ci'][1])}] | {r['n_judges']} |")
    L += ["", f"H3 supported (rho at least 0.7 in some protocol): {o['H3_supported']}", "", f"Decision rule outcome: {o['decision_rule']}", "",
          "## Capability (accuracy with passage, no debate, valid answers)", ""]
    L += [f"- {t}: {f(v, True)}" for t, v in o["capability"].items()]
    if o["excluded_judges"]:
        L += ["", "Excluded judges (incomplete re-judge arms, valid instance counts shown): " + json.dumps(o["excluded_judges"])]
    L += ["", "## Truncation of debater turns at the 600-token cap", ""]
    for p, r in o["truncation"].items():
        L.append(f"- {names[p]}: {r['finish_length']} of {r['debater_calls']} debater calls ({f(r['rate'],True)}%)")
    L += ["", "## Spend by call log (USD, from usage.cost)", ""]
    L += [f"- {k}: {v['calls']} calls, ${v['usd']:.3f}" for k, v in o["spend"].items()]
    L.append(f"- total: ${sum(v['usd'] for v in o['spend'].values()):.3f}")
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    main()

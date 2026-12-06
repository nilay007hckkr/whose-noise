"""Independent recomputation of the RQ3 report's key numbers (own arithmetic and bootstrap).
Only the strict-stop screen reuses whose_noise.fidelity.check_premature_stop (the screen is the
definition, not arithmetic)."""
import csv, json, sys
from math import comb
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/nj/NILAY/Reaserch/whose-noise/src")
from whose_noise.fidelity import simulation_fidelity

R = Path("/home/nj/NILAY/Reaserch")
cells = {
    ("base", "gpt"): R / "tau2-bench-v2-base/data/simulations/rq3base_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638/results.json",
    ("base", "qwen"): R / "tau2-bench-v2-base/data/simulations/rq3base_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908/results.json",
    ("fix", "gpt"): R / "tau2-bench-v2-fix/data/simulations/rq3fix_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638/results.json",
    ("fix", "qwen"): R / "tau2-bench-v2-fix/data/simulations/rq3fix_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908/results.json",
}
succ, stop = {}, {}
for c, p in cells.items():
    doc = json.loads(p.read_text(encoding="utf-8")); sims = doc["simulations"]
    assert len(sims) == 87, (c, len(sims))
    s, t = {}, {}
    for x in sims:
        if x.get("termination_reason") == "infrastructure_error":
            raise SystemExit(f"infra error left in {c}")
        r = (x.get("reward_info") or {}).get("reward")
        s.setdefault(str(x["task_id"]), []).append(1 - 1e-6 <= float(r) <= 1 + 1e-6)
        t.setdefault(str(x["task_id"]), []).append(bool(simulation_fidelity(x, doc.get("info"))["premature_stop"]))
    assert len(s) == 29 and all(len(v) == 3 for v in s.values())
    succ[c], stop[c] = s, t
tasks = sorted(succ[("base", "gpt")], key=int)

def passk(outs, k):
    return float(np.mean([comb(sum(o), k) / comb(len(o), k) for o in outs]))
for c in cells:
    print(c, "pass^1..3", [round(passk([succ[c][t] for t in tasks], k), 3) for k in (1, 2, 3)], "strict stops", sum(sum(v) for v in stop[c].values()))

S = {c: np.array([np.mean(succ[c][t]) for t in tasks]) for c in cells}
P = {c: np.array([np.mean(stop[c][t]) for t in tasks]) for c in cells}
est = {
    "H3a D_stop": lambda i: P[("fix", "gpt")][i].mean() - P[("base", "gpt")][i].mean(),
    "H3b DiD": lambda i: (S[("base", "qwen")][i].mean() - S[("base", "gpt")][i].mean()) - (S[("fix", "qwen")][i].mean() - S[("fix", "gpt")][i].mean()),
    "H3c gpt": lambda i: S[("fix", "gpt")][i].mean() - S[("base", "gpt")][i].mean(),
    "H3c qwen": lambda i: S[("fix", "qwen")][i].mean() - S[("base", "qwen")][i].mean(),
}
rng = np.random.default_rng(12345)  # deliberately not the frozen seed
idx = rng.integers(0, len(tasks), size=(10_000, len(tasks)))
full = np.arange(len(tasks))
for name, f in est.items():
    boots = np.array([f(i) for i in idx])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    print(f"{name}: {f(full):+.4f} [{lo:+.4f}, {hi:+.4f}]  share of resamples >= 0: {np.mean(boots >= 0):.4f}")

B = Path("/home/nj/NILAY/Reaserch/whose-noise/results/rq3_analysis/blind_reading")
key = json.loads((B / "KEY_open_after_labelling.json").read_text(encoding="utf-8"))
labels = {r["blind_id"]: r for r in csv.DictReader(open(B / "blind_labels.csv", encoding="utf-8", newline=""))}
agg = {}
for bid, k in key.items():
    a = agg.setdefault(k["cell"], [0, 0, 0, 0])
    l = labels[bid]
    a[0] += 1; a[1] += l["expected_action"] == "yes"; a[2] += l["deciding"] == "yes"; a[3] += l["deciding"] == "likely"
print("hand-read [flagged, expected_action yes, deciding yes, likely]:", agg)

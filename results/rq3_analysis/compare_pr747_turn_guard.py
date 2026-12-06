# Usage: python compare_pr747_turn_guard.py <turn_guard.py from tau2-bench PR #747 at 20c4b26> "###STOP###" "###TRANSFER###" "###OUT-OF-SCOPE###"
"""Run PR #747's detect_multi_turn / truncate_to_first_turn (20c4b26) and whose-noise's
merged_turn_cue on every customer message of the 348 RQ3 simulations."""
import importlib.util, json, sys, types
from collections import Counter
from pathlib import Path

for name in ("tau2", "tau2.data_model", "tau2.data_model.message", "tau2.user", "tau2.user.user_simulator_base"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["tau2.data_model.message"].Message = object
sys.modules["tau2.data_model.message"].UserMessage = object
base = sys.modules["tau2.user.user_simulator_base"]
base.STOP, base.TRANSFER, base.OUT_OF_SCOPE = sys.argv[2], sys.argv[3], sys.argv[4]
spec = importlib.util.spec_from_file_location("turn_guard", sys.argv[1])
tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)
sys.path.insert(0, "/home/nj/NILAY/Reaserch/whose-noise/src")
from whose_noise.fidelity import merged_turn_cue

R = Path("/home/nj/NILAY/Reaserch")
cells = {
    "base/gpt-oss-120b": "tau2-bench-v2-base/data/simulations/rq3base_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638",
    "base/qwen3.8-27b": "tau2-bench-v2-base/data/simulations/rq3base_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908",
    "fix/gpt-oss-120b": "tau2-bench-v2-fix/data/simulations/rq3fix_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638",
    "fix/qwen3.8-27b": "tau2-bench-v2-fix/data/simulations/rq3fix_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908",
}
STOP = base.STOP
tot, agree, kinds, per_cell, sims_flag = Counter(), [], Counter(), Counter(), {"ours": set(), "theirs": set()}
dis, trunc_drop_stop, trunc_examples = [], 0, []
for cell, d in cells.items():
    for s in json.loads((R / d / "results.json").read_text(encoding="utf-8"))["simulations"]:
        for m in s["messages"]:
            if m.get("role") != "user" or not (m.get("content") or "").strip():
                continue
            text = m["content"]
            ours = merged_turn_cue(text) is not None
            theirs = tg.detect_multi_turn(text)
            tot["messages"] += 1
            key = (cell, str(s["task_id"]), int(s["trial"]))
            if ours: sims_flag["ours"].add(key)
            if theirs: sims_flag["theirs"].add(key)
            if ours or theirs:
                tot["both" if ours and theirs else "ours_only" if ours else "theirs_only"] += 1
                per_cell[cell] += 1
            for k in theirs: kinds[k] += 1
            if ours != bool(theirs):
                dis.append((cell, s["task_id"], s["trial"], "ours" if ours else "theirs:" + ",".join(theirs), text[:300]))
            if theirs:
                cut = tg.truncate_to_first_turn(text)
                if STOP in text and STOP not in cut:
                    trunc_drop_stop += 1
                if len(trunc_examples) < 3:
                    trunc_examples.append((text[:120], cut[:120]))
print(dict(tot)); print("flagged messages per cell:", dict(per_cell))
print("simulations flagged: ours", len(sims_flag["ours"]), "theirs", len(sims_flag["theirs"]), "same set:", sims_flag["ours"] == sims_flag["theirs"])
print("issue kinds (theirs):", dict(kinds))
print("truncate drops a STOP in", trunc_drop_stop, "flagged messages")
for e in trunc_examples: print("TRUNC", e)
for x in dis: print("DISAGREE", x)

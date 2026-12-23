# Results log

Running record of experiments, in date order. Numbers are copied from `analyze.py` /
`variance.py` output; nothing here is final. Small samples: treat as pilot evidence.

## 2026-10-11 to 2026-10-12: RQ1 chunk 1 (simulator swap, English)

**Setup.** Agent `openai/qwen3-4b` (Qwen3-4B-Instruct-2507 Q4_K_M, llama.cpp b11552, RTX 3050 6 GB,
temperature 0). Retail domain, first 8 of the 29 judge-free test tasks
(`5 9 12 17 18 26 27 32`), 3 trials, seed 300. Only the user simulator differs.
Config: `configs/rq1_simulator_swap.json` (`--task-chunk 1/4`).

| Simulator | Run | Valid sims | pass^1 | pass^2 | Flip rate |
|---|---|---|---|---|---|
| groq/qwen/qwen3.8-27b | `rq1_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908` | 24/24 | 0.917 | 0.875 | 1/8 tasks |
| groq/openai/gpt-oss-120b | `rq1_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638` | 21/24 (3 quota errors) | 0.458 | 0.333 | 3/8 tasks |

- Paired task-bootstrap difference in pass^1 (gpt-oss minus qwen): **-0.46, 95% CI [-0.71, -0.21]**
  (approximate: 8 tasks, percentile bootstrap under-covers below ~20 tasks).
- McNemar on per-task majority outcome: 3 vs 0 discordant tasks, p = 0.25 (underpowered).
- Variance decomposition (Design A, first 2 repeats per cell, 8 tasks x 2 simulators):
  simulator 41% (share CI 14-67%), residual 44% (14-67%), task 11% (0-29%), task x simulator 3% (0-36%).
  With S = 2 the simulator component is effectively a fixed contrast, not a population variance.

## 2026-10-12: failure audit of RQ1 chunk 1

All 13 failed (non-infra) simulations were judged by two independent LLM judges with different
lenses (neutral root-cause; simulator-fidelity audit), plus a tiebreak judge on disagreement.
Inputs and raw verdicts: `results/audit/`.

| Simulator | SIMULATOR_ERROR | AGENT_ERROR | SHARED | Failures |
|---|---|---|---|---|
| gpt-oss-120b | 5 | 5 | 1 | 11 |
| qwen3.8-27b | 2 | 0 | 0 | 2 |

Judge agreement on root cause: 12/13 (raw, not chance-corrected).

Recurring simulator failures (gpt-oss-120b): "Yes" sent together with `###STOP###` so the agent
cannot act (3 cases); ignoring a scripted conditional switch (task 5, twice); withholding
`known_info` (task 17); choosing an option that contradicts its own goal (task 9).
qwen3.8-27b: invented "no payment method" on task 32 (both its failures).

Recurring agent failures (Qwen3-4B): return-before-exchange on a single-change order, then a
false success claim (task 27, twice); "exchanging" an item for the identical item id (task 18);
invented variants plus tool-call loop (task 5 trial 2).

Interpretation (pilot): roughly half of the 46-point gap is simulator unfaithfulness; the rest
is agent fragility that the gpt-oss conversations triggered. Passing runs were not audited, so
simulator "rescues" are under-counted.

## 2026-10-12: Hinglish (romanized) smoke test

Branch `tau-multilingual` @ 8ff48b8 with `patches/tau2-multilingual-8ff48b8-windows-run-lock.patch`.
`--task-set-name retail_hi --task-ids 0_hi --user-persona-id hi --text-input-style romanized
--no-llm-communicate-judge`, user simulator qwen3.8-27b, seed 42, 1 trial.

- Result: PASS (reward 1.0, DB match).
- Script leakage: 7 of 8 customer turns contained Devanagari although the style is romanized
  (5.7% of letters).
- Cost: user simulator used 31,458 tokens (English mean ~8.9K); first user prompt is already
  ~2.7K tokens. At Groq's 200K tokens/day that is ~6 Hindi simulations per day per model.

## 2026-10-19 to 2026-10-20: RQ1 through chunk 3/8 (12 tasks)

Same setup as chunk 1; tasks now `5 9 12 17 18 26 27 32 33 42 49 51` (first 12 of the 29
judge-free test tasks), 3 trials each, both simulators, 72 simulations, 0 infra errors
(the 3 gpt-oss quota errors from chunk 1 were refilled by `--auto-resume`).

| Simulator | pass^1 | pass^2 | pass^3 |
|---|---|---|---|
| groq/qwen/qwen3.8-27b | 0.722 | 0.667 | 0.667 |
| groq/openai/gpt-oss-120b | 0.389 | 0.194 | 0.083 |

Per task (fraction passed, gpt-oss / qwen): 5 0/1, 9 .67/1, 12 1/1, 17 .67/1, 18 .33/1,
26 .67/1, 27 0/1, 32 0/.33, 33 .33/0, 42 0/0, 49 .33/1, 51 .67/.33.

- Paired task-bootstrap difference in pass^1 (gpt-oss minus qwen): **-0.33, 95% CI [-0.58, -0.08]**
  (approximate: 12 tasks < 20). McNemar on per-task majority: 4 vs 1 discordant, p = 0.375.
- Variance decomposition (Design A, R = 3): residual 45% (share CI 23-71%), task x simulator 21%
  (0-40%), task 17% (0-43%), simulator 17% (0-49%). Compared with 8 tasks, the simulator main
  effect shrank and the interaction grew: tasks 33 and 51 favour gpt-oss, so the simulator changes
  *which* tasks pass, not only the average.
- Within-cell flip rate 0.375 (CI 0.21-0.54); between-simulator disagreement 0.46 (0.30-0.65).
- Noise floor (`variance.noise_floor`, 12 tasks, single runs): expected |pass^1 difference| between
  two identical runs 0.115 (CI 0.086-0.138); 95% band **+/-0.28**. On a 12-task set, single-run
  differences under ~28 points are indistinguishable from run-to-run noise.
- Anomaly: qwen3.8 task 42 trial 0 has `duration` 88,675 s because the laptop slept / a request
  hung mid-conversation; the conversation then completed normally (30 messages, `user_stop`,
  reward 0). Kept as a valid outcome. Mitigation: per-simulation `--timeout` backstop (pending).

## 2026-10-20: failure audit #2 (failures added by chunks 2-3, plus task 53 trial 0)

Same method as audit #1. Inputs and raw verdicts: `results/audit/failed_cases_rq1_chunk2_3.json`,
`results/audit/audit_rq1_chunk2_3_raw.json`. 20 cases (gpt-oss 12, qwen 8). Raw judge agreement
17/20 (Cohen's kappa ~0.69); all disagreements were on the SHARED boundary.

| Simulator | SIMULATOR_ERROR | SHARED | AGENT_ERROR | Failures |
|---|---|---|---|---|
| gpt-oss-120b, batch 2 | 1 | 5 | 6 | 12 |
| qwen3.8-27b, batch 2 | 0 | 0 | 8 | 8 |
| gpt-oss-120b, both audits | 6 | 6 | 11 | 23 |
| qwen3.8-27b, both audits | 2 | 0 | 8 | 10 |

(Both audits cover 13 tasks: the 12 RQ1 tasks plus gpt-oss task 53 trial 0 from chunk 4.)

- Tasks 33 and 42 fail under both simulators and are agent limitations: on 33 the agent claims a
  partial cancellation is possible, then cancels the whole order; on 42 (four writes) it skips the
  order-address writes and claims success. A judge checked `tau2/domains/retail/tools.py`: no
  ordering trap, gold is reachable; but no run passed task 42, so solvability is argued, not shown.
- The simulator gap is concentrated on the first 8 tasks; on the 5 newer tasks failures are nearly
  equal (gpt-oss 9, qwen 8).
- Simulator-dependent agent errors: 8 of 11 gpt-oss AGENT failures are on tasks where the qwen
  runs had no agent failure. Root-cause labels miss this; it still contributes to the gap.
- Share of the gpt-oss minus qwen failure gap (13 failures) that involves the simulator:
  pure SIM 4/13 (~31%), SHARED counted half 7/13 (~54%), SIM + all SHARED 10/13 (~77%).
- Premature "Yes ... ###STOP###" decided 3 more gpt-oss runs (6 in total across both audits).
- Judges made at least one wrong claim about tool code (item change blocking address changes);
  verdicts unaffected, but judge statements about code need spot checks.

## 2026-10-20: deterministic simulator-fidelity scan of RQ1 (exploratory)

`analyze.py --fidelity` (`whose_noise.fidelity`, regex/structure checks, no LLM) on snapshot copies of
both RQ1 runs (gpt-oss 48 sims incl. chunk 4 tasks; qwen3.8 36 sims), every simulation, passing ones
included.

| Simulator | premature_stop in failures | in passes | customer asks for transfer |
|---|---|---|---|
| gpt-oss-120b | 6 of 29 | 0 of 19 | 6 of 48 (3 are task 12, whose script asks for a human) |
| qwen3.8-27b | 0 of 10 | 0 of 26 | 7 of 36 (3 are task 12) |

- The 6 flagged gpt-oss simulations (tasks 9 t1, 18 t0, 26 t2, 27 t2, 32 t0, 42 t0) are exactly the
  cases the LLM-judge audits labelled premature "Yes ... ###STOP###": two independent methods agree.
- Never flagged in a passing simulation, so the audits' failure-only sampling did not hide cases.
- Same 12 tasks: gpt-oss 6/36 vs qwen 0/36, Fisher exact p = 0.025 (treats sims as independent); the
  6 stops are on 6 different tasks; gpt-oss rate 0.167, task-bootstrap 95% CI [0.083, 0.250].
- Upper bound on its share of the gap: if all 6 had passed, gpt-oss pass^1 would be at most
  20/36 = 0.556 vs qwen 0.722, so premature stops account for at most ~0.17 of the 0.33 gap.
- Upstream context: the bug is known (tau2-bench issues #182 and #297, both open; #297 proposes a
  simulator-guideline fix and reports retail pass^1 54% -> 80% with one model, Doubao, as agent and
  user). Not yet shown upstream: that its rate depends strongly on the simulator model under identical
  guidelines (17% vs 0% here). Candidate follow-up (needs a pre-registered addendum before running):
  re-run RQ1 with #297's guideline and test whether the simulator gap shrinks.

## 2026-10-21: agent determinism audit (exploratory; RESEARCH_NOTES section 5)

`scripts/determinism_audit.py`: real agent requests rebuilt from recorded qwen3.8-run conversations
(retail policy as system prompt, retail tool schemas, conversation prefix), sent to the same
llama-server settings as RQ1 (temperature 0), with no experiment running.

| Probe | A: 10 identical requests back to back | B: 10 identical, each after a different request |
|---|---|---|
| task 5 trial 0, cut 10/30 | 1 distinct output | 2 distinct outputs |
| task 9 trial 0, cut 14/26 | 2 distinct | 2 distinct |
| task 12 trial 0, cut 26/34 (next turn is a tool call) | 1 distinct | 1 distinct |

- The agent is **not** deterministic at temperature 0 under our serving settings: 2 of 3 probes gave
  more than one output for byte-identical input, once even back to back.
- The differences were small wording changes in text replies ("I have successfully" vs "I've
  successfully"; a different second half of a sentence); the tool-call probe was stable. In a
  multi-turn conversation such a change alters the simulator's input and can push the whole dialogue
  onto a different path, so the agent side contributes to RQ1's residual (re-run) component.
- Interleaving other requests changed the output of one probe that was stable back to back, which
  points at prompt-cache / batching effects in llama.cpp. This is consistent with the 2026-10-12
  `--cache-ram` deviation mattering for the residual (sensitivity analysis pending).
- Only 3 probes x 20 calls: shows that agent-side nondeterminism exists, not how often it decides a
  verdict (that is H1c's job).

## 2026-10-21: erratum to the pre-registration deviations log; infra errors before re-runs

PREREGISTRATION.md is frozen and not edited; this entry corrects it for readers of RQ1.

- **Wrong date in section 12.** The row "Simulator `llm_args` gained `num_retries 8` and
  exponential backoff; the RQ1 run names changed ..." is dated 2026-10-12. The run files
  and logs show:
  - qwen3.8-27b: the unused run `rq1_qwen4b_qwen3.8-27b_test-nonl_t3_s300_c813736` has user
    `llm_args` `{"temperature": 0.0}` (no retries) and one simulation (task 5, trial 0,
    `infrastructure_error`) at 2026-10-11 16:50:42 IST; its log ends at 16:51:13. The run used
    for RQ1, `..._cd30908`, has `num_retries 8` and `exponential_backoff_retry` in `info`, and
    the `argv` of its first invocation (log header 2026-10-11 16:52:09) already passes them;
    its first simulation started at 16:52:20. For qwen3.8 the change
    and the run-name switch therefore happened on **2026-10-11 at about 16:51 IST**, before its
    first valid RQ1 simulation.
  - gpt-oss-120b: run `rq1_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638` was created with the
    retry settings (log starts 2026-10-12 20:12:29, first simulation 20:13:06 IST), so for this
    simulator the change happened before 2026-10-12 20:13 IST.
  - Every RQ1 simulation used in the analysis ran with the retry settings.
- **The `--cache-ram` cutoff (2026-10-12 20:23 IST) is consistent with the data.** gpt-oss task
  12 trial 1 ended at 20:22:53 and the next simulation started at 20:23:17 (a 24 s gap; about
  1 s elsewhere). No simulation straddles the cutoff. Timestamps are naive local IST.
- **Infra errors before re-runs (PREREGISTRATION section 8).** Counted from
  `results/logs/<run_name>.log` ("failed permanently after 4 attempts" lines and the
  per-invocation summaries): gpt-oss-120b **3** (tasks 26, 27, 32, trial 2; first invocation,
  2026-10-12) and qwen3.8-27b **6** (tasks 12, 17, 18, 26, 27, 32, trial 2; first invocation,
  2026-10-11). Each cell was refilled once by the next `--auto-resume` and is now valid
  (gpt-oss on 2026-10-19, qwen3.8 on 2026-10-12 between 20:50 and 20:55 IST, i.e. AFTER the
  cache-ram cutoff, so those 6 qwen3.8 cells are mixed-period in the section 12 analysis). The
  chunk-1 table above shows qwen3.8 as 24/24 because it was written after that refill. tau2
  `--auto-resume` deletes infra-error simulations before re-running them, so results.json
  cannot show these counts: `scripts/analyze_rq1.py` reads them from `--rerun-evidence`.

## 2026-10-25: RQ1 FINAL (confirmatory, pre-registered analysis)

`scripts/analyze_rq1.py` (B = 10,000, seed 20261011), report in `results/rq1_analysis/report.md`
(+ `results.json`, `rerun_evidence.json`). Final data: 29 of 29 tasks x 3 trials x 2 simulators =
174 valid simulations, 0 dropped, 0 protocol warnings. Infra errors before re-runs: gpt-oss 3/87,
qwen3.8 9/87 (all Groq daily-quota errors, each re-run once).

| Hypothesis | Estimate [95% CI] | Rule | Verdict |
|---|---|---|---|
| H1a residual (re-run) component | 0.0690 [0.0345, 0.1092] | lower bound > 0 | **SUPPORTED** |
| H1b task x simulator component | 0.0868 [0.0361, 0.1289] | lower bound > 0 | **SUPPORTED** |

Descriptive (pre-registered reporting, not tests):

| Simulator | pass^1 | pass^2 | pass^3 |
|---|---|---|---|
| gpt-oss-120b | 0.310 [0.172, 0.448] | 0.207 [0.092, 0.333] | 0.138 [0.034, 0.276] |
| qwen3.8-27b | 0.563 [0.391, 0.736] | 0.529 [0.345, 0.701] | 0.517 [0.345, 0.690] |

- Variance shares: task x simulator 0.328, task 0.305, residual 0.260, simulator 0.106 (not
  interpreted, S = 2). p_bar 0.437; cell flip rate 0.207; between-simulator disagreement 0.368.
- Noise floor (gpt-oss cells, 29 tasks): two identical single runs differ by up to +/-0.166 in
  pass^1 (95% band); +/-0.096 for 3-trial runs.
- Section 12 (`--cache-ram`, descriptive): no visible shift in the residual (pair-level after - before
  -0.002 [-0.117, 0.089]); confounded with task and time.
- Exploratory: paired contrast pass^1 gpt-oss minus qwen -0.253 [-0.425, -0.092]; McNemar on per-task
  majority 8 vs 2, p = 0.109. H1c share_user pooled 0.716 [0.640, 0.795]; per identical-input
  generation, gpt-oss's user turns diverged 0.764 of the time, qwen3.8's 0.073, the agent 0.060-0.136.
- Exploratory fidelity: premature_stop gpt-oss 11/87 (all in failed simulations, on 10 tasks),
  qwen3.8 0/87; two-sided Fisher exact p = 0.0007 (by task 10/29 vs 0/29, p = 0.0008).
- Verification (2026-10-25): an independent recomputation with separate code (no repo imports)
  matched every number above (112 comparisons, 0 mismatches). Every flagged transcript was read: all
  11 are real "agree + `###STOP###` before the write" events, but in 4 (gpt-oss 9/1, 64/0, 64/1,
  94/1) the agreed action was already wrong, so the stop did not cost a correct action. 7 involve an
  expected action (18/0, 26/2, 27/2, 32/0, 42/0, 74/1, 102/2); in only 3 (18/0, 26/2, 27/2) was the
  stop the only or likely deciding problem. The looser screen's 2 qwen3.8 flags (task 65, trials 1-2)
  are the user declining optional help, not premature stops.
- **Correction of the earlier interim claim** ("premature stops account for up to about half the
  gap", 12-task entry above): that was a loose upper bound on 12 tasks. On the final 29 tasks the
  pass^1 gap of 0.253 would be 0.218 if the 3 decisive runs had passed and 0.172 even if all 7 had.
  Premature stops explain only part of the simulator gap; most of it comes from other differences.
- Upstream context: tau2-bench v2.0.0 (2026-10-20) moved the simulator guidelines into
  `src/tau2/user/guidelines.py`; the "do not end the conversation prematurely" bullet is there only
  in the voice templates, not the text ones that RQ1 used.

## 2026-10-26: gpt-oss-120b merges turns on the branch; RQ2 amendment A1 (language-only personas)

First RQ2 cell (`en_pack`, task `5_en`, 2 trials, frozen settings): both simulations ended after one
customer message in 2 s, reward 0. The message held the whole call: "...I don't have my email
handy.Okay, I'm ready. Let's get those exchanges started.Sure, just confirm the lamp exchange.No, I'm
only confirming the lamp swap...Okay, great. That's all I needed. Thanks, bye. ###STOP###". The run was
stopped before the Hindi arms started. Diagnosis (diagnostic runs `diag_enpack_task5`,
`diag_hirom_task5` on the branch; direct replays of the logged request; none of it is RQ2 data):

- **Cause = the persona block.** On the branch the simulator prompt carries the language-pack persona
  (for `en`: `lisa_en_v1`, a clipped New Jersey office manager with many example lines, including the
  closing "Okay, great, that's all I needed, thanks, bye"). On `main` that slot is empty. The LLM call
  path for gpt-oss is the same on both (no Responses-API bridge; it applies only to gpt-5 ids).
- **The joins have no space** ("handy.Okay", "started.Sure"), so the model most likely emitted several
  separate final messages that the provider joined. Repeats of the same request at temperature 0 vary
  (Groq is not deterministic).
- First-turn replays with the logged `5_en` request (the agent's greeting only):

| Simulator / setting | Broken first turns | Notes |
|---|---|---|
| gpt-oss-120b, default (medium) effort | **6 of 8** (3 in tau2 + 3 of 5 direct: 2 merged calls, 1 `###STOP###` in the first message) | 1,467-1,674 tokens when merged |
| gpt-oss-120b, `reasoning_effort` low | 0 of 4 | ~60-70 output tokens per turn |
| gpt-oss-120b, `reasoning_effort` high | 0 of 4 | 577-1,089 output tokens per turn |
| qwen3.8-27b (default) | 0 of 4 | 35 output tokens |

- With the Hindi prompt (`5_hi`, romanized, persona `rishika_hindi_v1`): gpt-oss medium 3 of 3 fine,
  gpt-oss low 3 of 3 fine (Latin-script Hindi, female agreement "chahti hoon"); qwen3.8-27b 2 of 2
  typed **Devanagari** although told to romanize (as in the 2026-10-12 smoke run, 7 of 8 turns), so
  switching simulator would void the romanized vs code-mixed contrast (H2e).
- Persona per task (`resolve_task_persona`, gender-matched): `en` gives `lisa_en_v1` on 10 of RQ2's 12
  tasks (`matt_en_v1` on 33, 49); `hi` gives `rishika_hindi_v1` on the same 10 (`imran_hindi_v1` on 33,
  49). So the error would have hit the English control far more than the Hindi arms.
- **RQ1 is unaffected** (no persona block on `main`): new screens on all 174 RQ1 simulations find 0
  first-turn stops and 1 merged message, "yes.yes." (gpt-oss task 102 trial 0: two identical one-word
  replies, no invented content; not one of the counted premature stops). qwen3.8 0, pilot1 0.

**First fix tried and withdrawn: `reasoning_effort: "low"`.** Decided in the morning (it fixed
turn 1 of `5_en`: 0 of 4) and tested in pilot `rq2pilot` (task 53, outside RQ2's 12, personas
`lisa_en_v1` / `rishika_hindi_v1`, 1 trial x 3 arms, criteria fixed in advance). It **failed**:
`en_pack` merged turns at customer turn 2 ("...I'm not sure what it is.Okay, what else do you need to
verify me?My name's Sofia Li, and my zip code is 78260.###STOP###"); `hi_romanized` ended the call at
turn 2 while giving its login details ("mera naam Sofia Li hai aur mera zip code 78260
hai.###STOP###"); `hi_code_mixed` was a normal 5-turn call. The two excluded `5_en` runs and the
pilot are not RQ2 data.

**Ablation at the failing turn** (turn 2 of `53_en`, history from the pilot, 4 calls each):

| Prompt variant | default (medium) | low |
|---|---|---|
| branch prompt as is | 1/4 broken | 4/4 |
| without the "Note: You still need to use special tokens like ###STOP###" line | 0/4 | 3/4 |
| without the persona block | 0/4 | 0/4 |
| without both (= the `main` prompt) | 0/4 | 0/4 |

So the persona block causes the error; low effort helps turn 1 but makes turn 2 worse.

**Persona-lite** (gender line + pragmatics clause 0 = the language profile, + the Hindi localization
block; attitude clauses dropped), default effort:

| Test point | branch prompt as is | persona-lite |
|---|---|---|
| `5_en`, turn 1 | 6/8 broken | 1/4 |
| `53_en`, turn 2 | 1/4 | 0/4 |
| `53_hi` romanized, turn 2 | 0/3 | 0/3 |

**Decision (the author, 2026-10-26): amendment A1** (PREREGISTRATION section 13, a draft until the
pilot passes and `prereg-v2` is tagged): language-only personas in all arms through
`patches/tau2-multilingual-8ff48b8-language-only-personas.patch` and `TAU2_PERSONA_CLAUSES=first`
(`tau2_env` in the config), default effort, everything else as frozen. The patched code renders
exactly the persona-lite prompts tested above (checked character for character for `53_en` and
`5_hi`; without the switch it renders the logged branch prompt exactly). New pilot `rq2pilot2`
(tasks 53 and 56 x 1 trial x 3 arms) with pass criteria in section 13. Caveat: 1 broken turn in 11
remains possible with persona-lite, so `merged_turns` / `first_turn_stop` are reported per arm with a
sensitivity analysis. Also seen: persona `rishika_hindi_v1` slipped once into masculine agreement
("मैं बस चाहता हूँ") in the code-mixed pilot.

## 2026-10-29: pilot rq2pilot2 fails in English only; A1 revised to a plain English control

Pilot `rq2pilot2` (tasks 53 and 56, outside RQ2's 12, x 1 trial x 3 arms, language-only personas in
all arms, default effort; criteria fixed in PREREGISTRATION section 13 before the run; rewards not
used). Every transcript was read.

| Arm | Task 53 | Task 56 | Simulator tokens per simulation |
|---|---|---|---|
| `en_pack` (lisa / matt, clause 0 only) | **merged turn** at customer turn 3 | clean, 6 turns | 5.7K, 7.7K |
| `hi_romanized` (rishika / imran) | clean, 6 turns; leak share 0.04 | clean, 7 turns; leak share 0.06 | 18.1K, 19.1K |
| `hi_code_mixed` | no merge, 18 turns (see below) | clean, 5 turns | 65.3K, 13.5K |

- The merge (`53_en`, turn 3): "...refund back to the card ending in 8484.Okay, great. I'll need to
  verify a few more details before we can process that refund. Could you please confirm the last four
  digits...?...The last four digits are 8484, and the order number is #W3916020.I don't actually
  remember the email..." The simulator wrote the agent's next turn and its own answers into one
  customer message.
- **Detector gap found and fixed:** `merged_turns` missed it because the glued stop follows a digit
  ("8484.Okay") and a closing bracket ("file.)The"); both now count (a decimal never has a letter after
  the dot). Re-screen with the fixed detector: RQ1 still 1 merged message in 174 ("yes.yes."), pilot1
  0, the earlier `rq2pilot` English merge and this one flagged.
- `hi_code_mixed` task 53: the agent looped ("do you agree? (yes/no)" about 10 times, its return tool
  failed). The customer's last message then partly spoke as the agent ("मैं रिफंड की प्रक्रिया अभी शुरू
  कर रहा/रही हूँ ... 5-7 कामकाजी दिनों") and hedged gender ("चुका/चुकी"), and drifted into Devanagari
  (leak share 0.62). Not a pilot criterion (the agent had dealt with the request and was stuck);
  noted as a fidelity issue for the code-mixed arm.
- Gender agreement was correct elsewhere (Sofia "chahti hoon", Ivan "chahta hoon").

Verdict: **failed** (criterion "no merged_turns", English arm). The Hindi arms passed every criterion.
The run summary printed success counts; they were not used.

Decision (the author, 2026-10-29): English arm `en_plain` = tau2's standard English user prompt with
no persona (0 merged turns in 87 gpt-oss-120b RQ1 simulations; 0 of 8 in the ablation); Hindi arms keep
the language-only personas exactly as piloted (same config hash, so `rq2pilot2`'s Hindi cells count as
their pilot). The branch refuses `retail_en` without a persona (`PersonaResolutionError`; the first
`rq2pilot3` attempt stopped at start-up, no simulation), so `en_plain` uses the base `retail` task set
(same tasks; identical criteria, scenario and initial state). English-only pilot `rq2pilot3` (tasks 53,
55, 56, 61, 64, 65) with criteria in section 13.

Pilot `rq2pilot3` (`en_plain` = base `retail` tasks, no persona; tasks 53, 55, 56, 61, 64, 65 x 1
trial; every transcript read; rewards not used): **0 of 6 merged turns, 0 of 6 first-turn stops** (34
customer turns); turn-taking normal (4-8 customer turns). Criterion 3 failed in 2 of 6: task 53 ("Yes,
please proceed with the return of the bicycle ... Thank you!###STOP###") and task 65 ("yes
###STOP###"), both agreeing to a pending write in the same message as `###STOP###` (flagged
`premature_stop`), i.e. the known gpt-oss behaviour of RQ1 (11/87 on `main`), not the branch error.
None of the 4 Hindi pilot simulations of `rq2pilot2` had it. Tokens per simulation 3.3K-18.3K (mean
7.2K).

Decision (the author, 2026-10-29): proceed. A1 is final (PREREGISTRATION section 13; criterion 3 noted
as too broad in section 12), with `premature_stop` added to the per-arm reporting, the sensitivity
analysis and the 10-point caveat rule. RQ2 starts after the author commits and tags `prereg-v2`.

## 2026-10-30: RQ3 set up (tau2-bench PR #702 two-simulator test)

Context: PR #702 (m4xkushnir) ports PR #297's two completion lines to the 2.0 text scaffolds and credits
this project's 11/87 vs 0/87 result; he hand-read all 99 flagged leaderboard runs with this project's two
criteria (97 on an expected action, 74 where the early stop was the deciding failure) and asked for the
two-simulator run. The author chose to run RQ3 before RQ2, full size (PREREGISTRATION section 14).

- Checkouts: `tau2-bench-v2-base` at `7aad81c` (the PR commit's parent) and the worktree
  `tau2-bench-v2-fix` at `2fb1ca5`; `git diff` between them = the PR's 7 files. `uv sync --extra voice`
  in both (24 min first install). `.env` copied (git-ignored).
- The 29 judge-free retail test tasks are identical on 2.0 (ids, `evaluation_criteria`,
  `user_scenario`, `initial_state`).
- Rendered simulator prompts (task 18): `base` vs `fix` differ by exactly the two PR lines. `base` vs
  RQ1 (`4ce7c03`): 2.0 adds an address-component-order line and an empty "## Persona Guidelines"
  heading, so RQ1 is not the baseline.
- 2.0 results record `info.git_commit`; `guideline_template_version` is `language-guidelines-v4` in both
  versions (the gap noted on the PR), so runs are identified by commit.
- Smoke test (train task 0 x 1 trial x 2 versions x 2 simulators): 4 simulations, 0 infra errors;
  loader and fidelity screens work. Outcomes not used. tau2 2.0 logs a harmless
  `get_response_cost ... LLM Provider NOT provided` error for the local agent (cost lookup only).
- Schedule: `--task-chunk k/15` (2 tasks per day; 15 days), both versions and both simulators each day,
  version order alternating.

## 2026-10-31: RQ3 day 1; stock tau2 2.0 adds a persona that makes gpt-oss merge turns

`prereg-v3` tagged at `652b765` before the first RQ3 simulation. Day 1 = `--task-chunk 1/15` (tasks 5 and
9), base first: 24 simulations, 0 infra errors. Only operational checks were looked at (hypothesis
outcomes are analysed at the end; flagged stops will be hand-classified blind to version).

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 2/6 | 1/6 |
| fix, gpt-oss-120b | 3/6 | 1/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

All 5 flags were read: real merges (several customer turns, sometimes the agent's lines, in one message;
e.g. "...preferably with an AC adapter.My order number is 8020-MEI-2023.Can you confirm the
exchange?Actually, never mind the bottle...###STOP###").

Cause: the request tau2 2.0 actually sends (captured with `--verbose-logs`, task 9, both versions) carries
the English pack's default caller persona even with no persona flag ("You are a female customer
(she/her). Short punchy sentences are natural to this variety... When you open and get right to it,
natural forms are 'Yeah, hi, so here's the problem'..."; `DEFAULT_LANGUAGE = "en"` in `tau2/config.py`,
text from `data/tau2/multilingual/en/pack.yaml`). Replaying task 9's first turn at default effort:
broken in 2 of 4 calls with the persona, 0 of 3 with the persona section removed, the same pattern as on
the multilingual branch (2026-10-26). The base and fix requests differ by exactly the PR's two lines.
My earlier setup check (offline render) missed the persona: erratum in PREREGISTRATION section 12.

Decision (the author): continue RQ3 as frozen on stock 2.0; add an exploratory re-analysis without
merged / first-turn-stop simulations; report the persona problem to the maintainers as its own issue.

## 2026-11-01: PR #702 head moved to 4bb86bb (metadata only); RQ3 stays at 2fb1ca5

On 2026-10-31 the PR author pushed `4bb86bb` ("record the text scaffold revision on text runs"), fixing
the review bot's finding. `git diff 2fb1ca5 4bb86bb` = `src/tau2/multilingual/runtime.py` (task context now
records `guideline_template_version(mode)`, i.e. `language-guidelines-text-v5` for text runs) and its test.
The prompt sent to the user simulator is unchanged (the PR author says the same about rendered prompts and
the `text.json` binding hashes). RQ3 stays pinned to `2fb1ca5`, as PREREGISTRATION section 14 requires.

## 2026-11-07: move to Linux; RQ3 resumes at chunk 2

The Windows install was retired around 2026-11-02 (same laptop, now CachyOS Linux), so RQ3 paused
after day 1 (2026-10-31). Rebuilt environment and daily commands: `docs/SETUP_LINUX.md`; deviation row
in PREREGISTRATION section 12 (2026-11-07).

- Agent: llama.cpp b11552, official `ubuntu-cuda-12.8-x64` build (release digests checked), same flags;
  startup log shows the Windows serving setup (`n_slots = 4, n_ctx_slot = 16384, kv_unified = 'true'`).
  Model sha256 `3605803b...` (unsloth repo unchanged since 2025-08-20).
- **Line endings matter for resuming.** tau2 2.0 stores sha256 hashes of the raw bytes of the language
  pack (`pack_sha256`) and the retail rule files (`runtime_rules_sha256`) in each results file and
  refuses to resume when they change ("cannot resume changed language/task/persona content"). The
  Windows checkouts had CRLF line endings, the fresh Linux clones LF, so day 2 would have stopped at
  start-up. Converting the Linux files to CRLF reproduces both Windows hashes exactly (`cd14ad9a...`,
  `794587eb...`), so the content is the same and only the line endings differ; the model-visible text is
  unaffected (YAML and Python read both alike; day 1's stored policy has no CR). Fix: both checkouts use
  `core.autocrlf=true`. Resume test on a copy of the Windows smoke run: "Resuming run from 1 runs. 0 runs
  remaining.", no error and no "run config has changed" warning.
- Linux smoke test (`configs/rq3_smoke_linux_{base,fix}.json`, train task 0 x 1 trial x 2 versions x 2
  simulators, run before the line-ending fix; outcomes not used): 4 simulations, 0 infra errors, all
  ended `user_stop`, 4-6 agent tool calls each, 0 tool errors, `info.git_commit` = `7aad81c` / `2fb1ca5`.

Decision (the author): continue RQ3 as frozen from chunk 2 on Linux; day 1 is kept.

## 2026-11-07: RQ3 day 2 (chunk 2/15, tasks 12 and 17), first day on Linux

Fix first (even `k`), 01:02-01:17 IST: 24 simulations, 0 infra errors, all ended `user_stop`. All four
runs resumed day 1 without error or "run config has changed" warning ("Resuming run from 6 runs. 6 runs
remaining."). Only operational checks were looked at (`scripts/rq3_daily_check.py 12 17`, which prints no
outcomes; on tasks 5 and 9 it reproduces the day-1 table). run_grid's summary line prints cumulative
success counts, also in dry runs; they are not used for any decision.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 3/6 | 0/6 |
| fix, gpt-oss-120b | 1/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

All 4 flags were read: real merges, several customer turns in one message ("Yes.Okay, great. How long will
it take...?...today.Sure, I'll need the return shipping label..."); in fix task 12 trial 2 the customer
also wrote the agent's reply, with an invented confirmation number ("Okay, I've processed the
cancellation and refund. Your confirmation number is **CNF-8427-B**..."). Days 1-2 (12 simulations per
cell): merged_turns base 5/12, fix 4/12 with gpt-oss-120b, 0/12 with qwen3.8-27b in both versions;
first_turn_stop 1/12 in each gpt-oss cell, 0 with qwen3.8.

## 2026-11-07: RQ2 set up on Linux and scheduled after RQ3; one daily runner for both

- Checkouts: `tau2-bench-multilingual` at `8ff48b8` (CRLF, both patches; the patched `schema.py` and
  `run_lock.py` are byte-identical to the Windows copies) and `tau2-bench` at `4ce7c03` (reference for
  the base-task check). The RQ2 config's two Windows paths are now relative. Deviation row in
  PREREGISTRATION section 12 (2026-11-07, RQ2).
- Dry run of RQ2 task 1 (`--task-chunk 1/12`): base tasks identical to `main`, persona patch read
  (`TAU2_PERSONA_CLAUSES=first`), 12/12 ids found in every arm; cell hashes equal the pilots'
  (`c1a8dad`, `c9f6a09`, `c0da38e`), so RQ2 runs with the piloted settings. Planned 194K of the 200K
  daily tokens (config estimates; the pilots used 13-19K per Hindi simulation, once 65K).
- Existing `rq2a_*` folders: `en-pack_..._ca8f1b3` holds the 2 excluded simulations of 2026-10-26
  (section 12); `hi-romanized_..._cb50a00` (pre-A1 hash) has 0 simulations. Neither is an RQ2 cell.
- `scripts/rq2_daily_check.py`: per arm, simulations, termination reasons, merged turns, first-turn
  stops and script-leak share; no outcomes. On the pilots it reproduces the 2026-10-29 numbers
  (`hi_romanized` leak 0.04 and 0.06, `hi_code_mixed` task 53 0.62, `en_plain` 0/6 merged and 0/6
  first-turn stops).
- `scripts/rq3_day.sh` became `scripts/study_day.sh` (timer `study-day.timer`): the next RQ3 chunk, or
  the next RQ2 task once RQ3 is complete. The gate is now 24 h after the last run *ended* (it was 25 h
  after the last attempt began), so a day's gpt-oss-120b tokens have left Groq's rolling window before
  the next day starts; first run at the 02:07 check on 2026-11-08 (RQ3 chunk 3). Both paths were tested
  as dry runs.

## 2026-11-07: RQ3 analysis script frozen before any RQ3 outcome was analysed

`scripts/analyze_rq3.py` (tag `rq3-analysis-v1`) implements PREREGISTRATION section 14 and the RQ3
deviation rows: section 8 on the four cells, H3a, H3b, H3c, H3d (Wilson CIs), H3e
(`variance.compare_decompositions`, fix - base) and the exploratory re-analysis without merged-turn /
first-turn-stop simulations (2026-10-31). Tested only on synthetic results files
(`tests/test_analyze_rq3.py`, hand-computed expectations); it has not been run on RQ3 data. The only
RQ3 numbers seen so far are operational (infra errors, merged turns, first-turn stops); run_grid's
summary line also printed cumulative success counts during setup, which were not used for any choice
below. Choices that section 14 leaves open, fixed here:

- H3b's interval resamples tasks once for all four cells (per-task `d_t = (q_b - g_b) - (q_f - g_f)`,
  B = 10,000, seed 20261011), the same scheme as `metrics.paired_bootstrap_diff`.
- Rates are task means (pass^1); with balanced cells this equals the pooled rate.
- Exploratory re-analysis: each contrast uses the tasks that keep at least one simulation in every
  cell it needs.
- Hand-reading: `--export-blind-sheet` writes the flagged transcripts (strict or loose screen) in random
  order with the version hidden, ids salted with a random value kept only in the key; labels
  `expected_action` (yes/no) and `deciding` (yes/likely/no), as in RQ1.
- The script refuses partial data unless `--allow-partial` is given (outcomes wait for the end), and
  warns when an input's recorded tau2 commit does not match its version.

## 2026-11-07: RQ2 analysis script frozen before any RQ2 data

`scripts/analyze_rq2.py` (tag `rq2-analysis-v1`) implements sections 7, 8, 10 and 11 with amendment A1
(`en_pack` read as `en_plain`). Tested only on synthetic results files (`tests/test_analyze_rq2.py`);
no RQ2 data exist. Choices the pre-registration leaves open, fixed here:

- Holm across H2, H2b, H2e: the three are ordered by a two-sided percentile-bootstrap p-value (twice the
  smaller share of paired task-bootstrap draws on either side of 0); the i-th (i = 1, 2, 3) is decided by
  the percentile CI at level 1 - 0.05 / (4 - i) from the same draws, step-down.
- McNemar sensitivity on per-task majority verdicts: with R = 2 a task counts as passed only if both
  trials pass. The pass^2 contrasts use `metrics.paired_bootstrap_diff(k=2)`.
- Noise floor of `en_plain`: trials_per_run 2 (section 7 step 5) and 1 (section 2's "two identical single
  runs"); the report sets each |Delta| against the trials_per_run = 2 band.
- Section 11 infra rule: rates before re-runs when `--pre-rerun-infra` is given (counted from the run
  logs), else the rates left in the files; the worst case turns (Hindi minus en_plain infra errors) Hindi
  passes into failures (pooled pass rates).
- Section 11 leak rule: Devanagari letters as a share of all customer letters in `hi_romanized`, pooled.
- A1 item 5 caveat: any of merged turns, first-turn stops, premature stops differing from `en_plain` by
  more than 10 points (pooled rates). Its exploratory re-analysis of H2 and H2b uses the tasks that keep at
  least one simulation in both arms, without Holm.
- The script refuses partial data unless `--allow-partial` (section 10) and checks per arm the recorded
  task set, persona, text style, directive version, locale context, commit and the piloted run-name hash.
- Observation: every run on the branch records `timeout: 2400` (the branch default; run_grid does not pass
  `--timeout`, and the pilots ran the same way). Section 5 says tau2's timeout is not used: on the branch
  a simulation longer than 40 minutes would be cut and graded as a failure. The longest pilot simulation
  took 370 s; the report lists termination reasons per arm, so a cut would be visible.

## 2026-11-07: who reads RQ3's flagged stops; daily flag reading made blind to version

The author delegated the hand-reading of RQ3's flagged stops (section 14) to an LLM assistant (Claude Code with `claude-opus-5-5`; if the model differs when the reading is done, the one used is recorded in the RESULTS_LOG entry); it reads
the blinded sheet at the end of collection. Deviation row in PREREGISTRATION section 12 (2026-11-07), with
the assistant's earlier exposure to version-labelled material disclosed. From day 3 on the daily check
prints merged-turn messages pooled over both versions in random order (`rq3_daily_check.py --flags`), and
log entries quote them without version or trial; the per-cell counts table stays.

## 2026-11-07: RQ1 step 8 rerun on all 98 failures; labels withheld until the human check

The first audits (33 of RQ1's 98 failed simulations) kept their outputs but not their judge prompts, so
step 8 was rerun on all 98 under one rebuilt protocol (deviation row in PREREGISTRATION section 12;
frozen in `e8d98b8` before the main run). `scripts/build_step8_cases.py` builds
`results/audit/rq1_step8/cases.json` and reproduces the first audits' 33 case records exactly, except
that tool results are kept in full (they were cut at 1200 characters). `scripts/step8_judges.workflow.js`
ran judge A (root-cause lens) and judge B (simulator-fidelity lens) per case, one `claude-opus-5-5` agent
each, with a tiebreak judge on disagreement. Pilot: 2 cases outside the human sample
(`pilot_raw.json`, not used). Main run: 204 agents (196 judges, 8 tiebreaks), no errors, 10.0M tokens,
12 minutes; output unchanged in `judges_raw.json`; `scripts/analyze_step8.py` -> `report.md`.

| | A vs B agreement (primary cause) | Cohen's kappa |
|---|---|---|
| all 98 | 90/98 = 0.92 [0.85, 0.96] | 0.840 |
| gpt-oss-120b (60) | 52/60 = 0.87 [0.76, 0.93] | 0.781 |
| qwen3.8-27b (38) | 38/38 = 1.00 [0.91, 1.00] | 1.000 |

Wilson 95% intervals. A and B are the same model with different instructions, so their agreement shows
that the labels do not hinge on the lens; it is not agreement between independent raters and says
nothing about accuracy. That is what the human check is for: the author labels the 20 cases of
`human_sheet.md` (seed 20261107, 10 per simulator) without seeing any judge output. Label counts, the
comparison with the first audits and judge accuracy are withheld until then.

## 2026-11-08: RQ3 day 3 (chunk 3/15, tasks 18 and 26)

Base first (odd `k`), 12:27-12:45 IST: 24 simulations, 0 infra errors, all ended `user_stop`. All four
runs resumed without a "run config has changed" warning ("Resuming run from 12 runs. 6 runs
remaining."). Only operational checks were looked at (`scripts/rq3_daily_check.py --flags 18 26`).

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 1/6 | 0/6 |
| fix, gpt-oss-120b | 2/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

All 4 flagged messages were read blind to version (3 simulations, all task 18 with gpt-oss-120b): real
merges, several customer turns in one message, once with the agent's line written by the customer
("...a gray leather office chair with a fixed armrest instead. Use the same payment method.Got it. Let me
check if that gray leather chair with a fixed armrest is in stock for you.###STOP###").

## 2026-11-09 and 2026-11-11: RQ3 day 4 (chunk 4/15, tasks 27 and 32); Groq's daily limit, 3 re-runs

Fix first (even `k`), 2026-11-09 21:54-22:41 IST. Fix (12 simulations) and base with gpt-oss-120b (6)
finished with 0 infra errors. Base with qwen3.8-27b reached Groq's daily token limit for
`qwen/qwen3.8-27b` at 22:31 ("Rate limit reached ... tokens per day (TPD): Limit 200000, Used 197965,
Requested 2442"); tau2 tried each of the last 3 simulations 4 times and saved them as
`infrastructure_error`. Infra errors before re-runs (section 8): base × qwen3.8-27b 3/6 (task 27
trial 2, task 32 trials 1 and 2); every other cell 0/6; days 1-3 had none. Cause: run_grid budgets about
10K simulator tokens per qwen3.8-27b simulation (60K per version and day); chunk 4's saved simulations
used about 7K-25K each, about 145K over both versions. The rest of the 198K is probably the interrupted
attempt plus other use of the Groq account in the 24 h window (not checked).

Re-run (extra attempt 1 of 3, section 8), 2026-11-11 19:31-19:37 IST, started by hand at the author's
request (the timer is off since 2026-11-09): `--auto-resume` skipped the 21 finished simulations
("Resuming run from 21 runs. 3 runs remaining.") and all 3 completed, 0 infra errors. Nothing is dropped.
Those 3 simulations ran two days after the rest of chunk 4, so for them section 14's same-day blocking
does not hold; section 8 allows the re-run but does not say when. No deviation row was added (the
author's call).

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 1/6 | 0/6 |
| fix, gpt-oss-120b | 1/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

Both flagged messages were read blind to version (one per task, gpt-oss-120b): real merges, a customer
turn followed by its next turn ("...when I can expect the new boots.Okay, I'll wait for the return label
and the timeline for the exchange.###STOP###"). Days 1-4 (24 simulations per cell): merged_turns base
7/24, fix 7/24 with gpt-oss-120b, 0/24 with qwen3.8-27b in both versions; first_turn_stop 1/24 in each
gpt-oss cell, 0 with qwen3.8.

**Blinding slip.** On 2026-11-09, while finding out why chunk 4 was incomplete, the assistant printed
per-version user-turn and token counts for tasks 27 and 32 (qwen3.8-27b cells; no rewards or success).
At the blind reading at the end of RQ3, flagged items from tasks 27 and 32 are marked "seen with
version", as the 2026-11-07 deviation row requires for recognised items.

## 2026-11-15: RQ3 day 5 (chunk 5/15, tasks 33 and 42); paused for 4.5 h mid-run

Base first (odd `k`), started by hand at 11:10 IST: 24 simulations, 0 infra errors, no rate-limit
errors, all ended `user_stop`; all four runs resumed without a "run config has changed" warning
("Resuming run from 24 runs. 6 runs remaining."). At the author's request the run was paused at about
11:33 by freezing the service's cgroup, during the 20th simulation (fix, qwen3.8-27b, task 42, first
trial), and thawed at 16:04; the laptop was suspended in between (14:13). That simulation completed
after the stall and is valid (section 3: wall-clock duration is not an outcome). The run ended at
16:10, so the whole chunk ran on one day. Only operational checks were looked at
(`scripts/rq3_daily_check.py --flags 33 42`).

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 1/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

The one flagged message was read blind to version (task 42, gpt-oss-120b): a real merge, with the
agent's answer written by the customer ("...how long it'll take for the PayPal refund to show up? If
that's all, I'm good.The refund should appear in your PayPal account within 3-5 business days. Let me
know if there's anything else I can help with.###STOP###"). Days 1-5 (30 simulations per cell):
merged_turns base 7/30, fix 8/30 with gpt-oss-120b, 0/30 with qwen3.8-27b in both versions;
first_turn_stop 1/30 in each gpt-oss cell, 0 with qwen3.8.

## 2026-11-16 and 2026-11-18: RQ3 day 6 (chunk 6/15, tasks 49 and 51); laptop shut off mid-run

Fix first (even `k`), started by hand on 2026-11-16 at 17:00 IST. At 17:08 the lid was closed and at
17:09 the laptop was unplugged. The run's sleep inhibitor kept it awake, it reached CPU 91 °C / GPU
87 °C (17:20), and it shut off abruptly at 17:37:43 with the battery at 36%: the journal ends right after
CPU-throttling messages, with no shutdown sequence. It is not known whether a thermal cutoff or a forced
power-off ended it. By then fix with gpt-oss-120b had 6/6 simulations and fix with qwen3.8-27b had 4/6.
The simulation in progress was never written: tau2 records nothing for it, so it is not an infra error.
All four results files were intact. The chunk was restarted by hand on 2026-11-18, 10:08-10:48 IST:
`--auto-resume` ran the 2 missing fix simulations ("Resuming run from 34 runs. 2 runs remaining.") and
then all 12 base simulations. In total: 24 simulations, 0 infra errors, no rate-limit errors, all
ended `user_stop`.

**Same-day blocking does not hold for chunk 6.** Fix ran on 2026-11-16 (10 simulations) and
2026-11-18 (2); base ran on 2026-11-18. So for tasks 49 and 51 a day-to-day change in the hosted
simulators could line up with the version contrast (section 14). Discarding the 2026-11-16 simulations
would break section 8 (no valid simulation is excluded). Listed here; whether to add a deviation row or
an exploratory check without these tasks is the author's call. The author chose to keep the sleep
inhibitor as it is (closing the lid does not suspend a run), so runs need the lid open and AC power.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 3/6 | 0/6 |
| fix, gpt-oss-120b | 0/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

All 3 flagged messages were read blind to version (all task 51, gpt-oss-120b): real merges, several
customer turns in one message ("First name: Sofia. Last name: Li. Zip: 78260.Okay, I've given the name
and zip. I need this return processed today. When will the refund be issued?If you need anything else
to approve the return, tell me now..."). One ends with the customer transferring itself ("...Please put
me through to a supervisor right now...###TRANSFER###"). Days 1-6 (36 simulations per cell):
merged_turns base 10/36, fix 8/36 with gpt-oss-120b, 0/36 with qwen3.8-27b in both versions;
first_turn_stop 1/36 in each gpt-oss cell, 0 with qwen3.8.

## 2026-11-18 and 2026-11-19: RQ3 day 7 (chunk 7/15, tasks 53 and 55); Groq's daily limit, 1 re-run

Base first (odd `k`), 2026-11-18 21:48-22:27 IST, started by hand. The 24 h gate was skipped by
backdating `rq3_state/last_attempt` (the author asked for the run once the Groq quotas had refilled;
the chunk-6 re-run had ended at 10:48). Base (12 simulations) and fix with gpt-oss-120b (6) finished
with 0 infra errors. The last simulation of the day, fix with qwen3.8-27b, task 55 trial 2, reached
Groq's daily token limit ("Limit 200000, Used 197760, Requested 2576") and was saved as
`infrastructure_error`. Infra errors before re-runs (section 8): fix × qwen3.8-27b 1/6; every other
cell 0/6. The 11 valid qwen3.8-27b simulations used about 169K simulator tokens by our count. qwen3.8
days now come close to the 200K quota (chunk 1 ~180K, chunk 4 ~197K, chunk 7 at least 169K).
study_day.sh was not changed.

Re-run (extra attempt 1 of 3), 2026-11-19 23:00-23:02 IST, started by hand: "Resuming run from 41 runs.
1 runs remaining."; it completed, 0 infra errors. That one simulation ran a day after the rest of
chunk 7 (section 14's same-day blocking, as on day 4). All 24 ended `user_stop`.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 3/6 | 1/6 |
| fix, gpt-oss-120b | 2/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

All 6 flagged messages were read blind to version (5 simulations, all gpt-oss-120b; the glue points
were checked too, one lies past the 500 printed characters: `out.Got`). All are real merges; in two the
customer also wrote the agent's reply ("...process that refund right away.Sure thing, Sofia. I've
initiated the refund for the damaged bike. The amount will be credited back to your credit card ending
in 8484 within 3-5 business days...No, that's all. Thanks. ###STOP###"). Days 1-7 (42 simulations per
cell): merged_turns base 13/42, fix 10/42 with gpt-oss-120b, 0/42 with qwen3.8-27b in both versions;
first_turn_stop base 2/42, fix 1/42 with gpt-oss-120b, 0 with qwen3.8.

## 2026-11-19: RQ3 day 8 (chunk 8/15, tasks 56 and 61)

Fix first (even `k`), 23:05-23:30 IST, started by hand right after the chunk-7 re-run. The 24 h gate
was skipped by backdating `rq3_state/last_attempt` at the author's request. Before starting, the
remaining Groq quota was estimated from the simulations of the last 24 h with a 1.3 margin (gpt-oss-120b
~200K, qwen3.8-27b ~179K), against ~87K per simulator from RQ1 for these tasks. 24 simulations,
0 infra errors, no rate-limit errors, all ended `user_stop`; all four runs resumed without a "run
config has changed" warning.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 1/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

The one flagged message was read blind to version (task 61, gpt-oss-120b): a real merge of two short
turns ("Yes, go ahead with that change.Okay, thanks. Let me know once it's all set."). Days 1-8 (48
simulations per cell): merged_turns base 13/48, fix 11/48 with gpt-oss-120b, 0/48 with qwen3.8-27b
in both versions; first_turn_stop base 2/48, fix 1/48 with gpt-oss-120b, 0 with qwen3.8.

## 2026-11-21: RQ3 day 9 (chunk 9/15, tasks 64 and 65)

Base first (odd `k`), 21:00-23:12 IST, started by hand at the author's request after the 24 h gate had
passed and both Groq quotas had refilled. 24 simulations, 0 infra errors, no rate-limit errors, all
ended `user_stop`; all four runs resumed without a "run config has changed" warning.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 2/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

Both flagged messages were read blind to version (gpt-oss-120b): real merges of two short turns,
"Yes.Okay, sounds good. Let me know once it's all set." (task 64) and "Yes, please go ahead with the
return.Okay, sounds good. Let me know once the return is set up.###STOP###" (task 65). Days 1-9 (54
simulations per cell): merged_turns base 13/54, fix 13/54 with gpt-oss-120b, 0/54 with qwen3.8-27b
in both versions; first_turn_stop base 2/54, fix 1/54 with gpt-oss-120b, 0 with qwen3.8.

## 2026-11-24 and 2026-11-26: RQ3 day 10 (chunk 10/15, tasks 71 and 74); Groq's daily limit, 2 re-runs

Fix first (even `k`), 2026-11-24 23:14 to 2026-11-25 00:06 IST, started by hand after the 24 h gate
had passed. Fix (12 simulations) and base with gpt-oss-120b (6) finished with 0 infra errors. In the
last cell, base with qwen3.8-27b, Groq's daily token limit was reached at 23:59 ("Limit 200000, Used
199437, Requested 1258"): task 71 trial 3 (three rate-limit retries, then a connection reset) and task
74 trial 3 were saved as `infrastructure_error`. Infra errors before re-runs (section 8): base ×
qwen3.8-27b 2/6; every other cell 0/6. study_day.sh was not changed.

Re-run (extra attempt 1 of 3), 2026-11-26 12:40-13:15 IST, started by hand: "Resuming run from 58
runs. 2 runs remaining."; both completed, 0 infra errors. Those two simulations ran two days after the
rest of chunk 10 (section 14's same-day blocking, as on days 4 and 7). All 24 ended `user_stop`; no
run printed a "run config has changed" warning.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 0/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

No messages were flagged. Days 1-10 (60 simulations per cell): merged_turns base 13/60, fix 13/60 with
gpt-oss-120b, 0/60 with qwen3.8-27b in both versions; first_turn_stop base 2/60, fix 1/60 with
gpt-oss-120b, 0 with qwen3.8.

Blinding slip: shortly after the start on 2026-11-24, Claude printed the unfiltered end of the day log
while checking progress. tau2's progress line in it shows a running mean reward for the cell being run,
fix × gpt-oss-120b, over its 55 simulations so far. This was one aggregate for one cell: no
per-simulation outcome was shown, and no flagged message was linked to a version, so the blind reading
of flagged stops is not affected. The number is not recorded here. Since then every read of a day log
filters out lines with "reward" or "success".

## 2026-11-26: RQ3 day 11 (chunk 11/15, tasks 77 and 79)

Base first (odd `k`), 14:24-15:45 IST, started by hand at the author's request right after the
chunk-10 re-run. The 24 h gate was skipped by backdating `rq3_state/last_attempt`. Before starting,
the remaining Groq quota was estimated from the simulations of the last 24 h with a 1.3 margin
(gpt-oss-120b ~200K, qwen3.8-27b ~160K); the author was told qwen3.8-27b might run out. 24
simulations, 0 infra errors, no rate-limit errors, all ended `user_stop`; all four runs resumed
without a "run config has changed" warning.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 0/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

No messages were flagged. Days 1-11 (66 simulations per cell): merged_turns base 13/66, fix 13/66
with gpt-oss-120b, 0/66 with qwen3.8-27b in both versions; first_turn_stop base 2/66, fix 1/66 with
gpt-oss-120b, 0 with qwen3.8.

## 2026-11-29: RQ3 day 12 (chunk 12/15, tasks 86 and 90); paused, ended by a reboot, last cell re-run

Fix first (even `k`), started by hand at 00:11 IST after the 24 h gate had passed and both Groq quotas
had refilled. A system update at 00:12, one minute after the start, upgraded the NVIDIA userspace
libraries from 620.70 to 620.73 while the 620.70 kernel module stayed loaded. The agent server had
started at 00:11 and kept its CUDA context, so the run was not affected. Fix (12 simulations) and base
with gpt-oss-120b (6) finished with 0 infra errors. At 01:11 the author paused the run (cgroup
freeze) during the first simulation of base × qwen3.8-27b. The laptop was then rebooted with the run
still paused, which ended it; no base × qwen3.8-27b simulation had been saved, so none was lost or
saved as `infrastructure_error`.

Re-run of that cell, 21:52-22:01 IST the same day, started by hand at the author's request. The 24 h
gate was skipped by backdating `rq3_state/last_attempt` (estimated remaining qwen3.8-27b quota
~190K). "Resuming run from 66 runs. 6 runs remaining."; all 6 completed, 0 infra errors. That cell
ran about 21 h after the rest of chunk 12 but on the same calendar day, so section 14's same-day
blocking holds. It ran on NVIDIA driver 620.73 after the reboot, while the other three cells of chunk
12 ran on 620.70; from chunk 13 on, every cell runs on 620.73. (Corrected 2026-12-07: this entry first
said that all earlier chunks ran on 620.70. Chunks 2-4 ran on 615.78.08; see the 2026-12-07 entry.) All 24 ended
`user_stop`; no run printed a "run config has changed" warning, and no rate-limit errors occurred.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 2/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

Both flagged messages were read blind to version (gpt-oss-120b), and both are real merges. Task 86
glues two short turns ("...the red, half-zipper option.Sounds good, I'll wait."). Task 90 glues many
turns into one message, ending in a run of repeated confirmations ("Yes.Okay, please go ahead and
cancel order #W9284598.Yes, please proceed with the cancellation.Yes, go ahead and cancel
it.Yes.Yes.Yes.Yes.Yes.Yes.Yes.Yes.###STOP###"). Days 1-12 (72 simulations per cell): merged_turns base
13/72, fix 15/72 with gpt-oss-120b, 0/72 with qwen3.8-27b in both versions; first_turn_stop base 2/72,
fix 1/72 with gpt-oss-120b, 0 with qwen3.8.

## 2026-11-29: RQ3 day 13 (chunk 13/15, tasks 94 and 97)

Base first (odd `k`), 22:06-22:37 IST, started by hand at the author's request right after the
chunk-12 re-run. The 24 h gate was skipped by backdating `rq3_state/last_attempt`. Before starting,
the remaining Groq quota was estimated from the simulations of the last 24 h with a 1.3 margin
(gpt-oss-120b ~190K, qwen3.8-27b ~100K); the author was told the last cell might hit qwen3.8-27b's
limit. It did not: 24 simulations, 0 infra errors, no rate-limit errors, all ended `user_stop`; all
four runs resumed without a "run config has changed" warning. All four cells ran on NVIDIA driver
620.73.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 2/6 | 2/6 |
| fix, gpt-oss-120b | 0/6 | 0/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

Both flagged messages were read blind to version (task 94, gpt-oss-120b), and both are real merges of
several customer turns in the first message, e.g. "...I want that swap done ASAP.My name's Lei Wilson,
zip 32255. I don't have my email handy right now.The order number is 987654321.Okay, what's the next
step?###STOP###". Days 1-13 (78 simulations per cell): merged_turns base 15/78, fix 15/78 with
gpt-oss-120b, 0/78 with qwen3.8-27b in both versions; first_turn_stop base 4/78, fix 1/78 with
gpt-oss-120b, 0 with qwen3.8.

## 2026-12-04 and 2026-12-06: RQ3 day 14 (chunk 14/15, tasks 100 and 101); Groq's daily limit, 4 re-runs

Fix first (even `k`), 2026-12-04 22:04-22:55 IST, started by hand after the 24 h gate had passed, with
both Groq quotas full. Fix (12 simulations) and base with gpt-oss-120b (6) finished with 0 infra
errors. These two tasks are long for qwen3.8-27b: its daily token limit was reached at 22:41, after
only 8 qwen3.8-27b simulations ("Limit 200000, Used 198744, Requested 2736"). Trials 2 and 3 of both
tasks in base × qwen3.8-27b were saved as `infrastructure_error`. Infra errors before re-runs (section
8): base × qwen3.8-27b 4/6; every other cell 0/6. study_day.sh was not changed.

Re-run (extra attempt 1 of 3), 2026-12-06 10:59-11:14 IST, started by hand after the gate had passed:
"Resuming run from 80 runs. 4 runs remaining."; all 4 completed, 0 infra errors, no rate-limit errors.
Those four simulations ran two days after the rest of chunk 14 (section 14's same-day blocking, as on
days 4, 7 and 10). All 24 ended `user_stop`; no run printed a "run config has changed" warning. All
cells ran on NVIDIA driver 620.73.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 0/6 | 0/6 |
| fix, gpt-oss-120b | 4/6 | 2/6 |
| base, qwen3.8-27b | 0/6 | 0/6 |
| fix, qwen3.8-27b | 0/6 | 0/6 |

All 4 flagged messages were read blind to version (gpt-oss-120b, two per task), and all are real
merges of several customer turns in the opening message, e.g. task 101 "...set to night mode, but
still with the HEPA filter. That's it.Sure, my name's Noah Ito. Zip's 98187..." and task 100 "...I
want to pay with my credit card.Okay, I'm also not sure I have the right email on file...". Days 1-14
(84 simulations per cell): merged_turns base 15/84, fix 19/84 with gpt-oss-120b, 0/84 with
qwen3.8-27b in both versions; first_turn_stop base 4/84, fix 3/84 with gpt-oss-120b, 0 with qwen3.8.

## 2026-12-06 and 2026-12-07: RQ3 day 15 (chunk 15/15, task 102); network failure, 7 re-runs; RQ3 collection complete

Base first (odd `k`), 2026-12-06 12:11-13:23 IST, started by hand at the author's request right after
the chunk-14 re-run. The 24 h gate was skipped by backdating `rq3_state/last_attempt`; the remaining
qwen3.8-27b quota was estimated at ~160K. Base with gpt-oss-120b (3 simulations) and the first two
base × qwen3.8-27b simulations finished. From 13:01 every Groq call failed with "SSL:
CERTIFICATE_VERIFY_FAILED ... self-signed certificate in certificate chain": the laptop had joined a
network that intercepts TLS. The handshake failed before any request was sent. Base × qwen3.8-27b
trial 3 and all of fix (3 per simulator) were saved as `infrastructure_error`. Infra errors before
re-runs (section 8): base × qwen3.8-27b 1/3, fix × gpt-oss-120b 3/3, fix × qwen3.8-27b 3/3, base ×
gpt-oss-120b 0/3. No rate-limit errors.

Re-run (extra attempt 1 of 3), 2026-12-07 00:28-01:39 IST, started by hand at the author's request,
gate backdated. Before starting, the Groq certificate chain was checked (Google Trust Services,
verify OK) and the remaining quota was estimated (gpt-oss-120b ~180K, qwen3.8-27b ~130K). All 7
completed, 0 infra errors, no rate-limit or certificate errors. Fix ran entirely on 2026-12-07 and base
mostly on 2026-12-06, so this chunk breaks section 14's same-day blocking, as on day 6. All 12 ended
`user_stop`; no run printed a "run config has changed" warning. All cells ran on NVIDIA driver 620.73.

| Cell | merged_turns | first_turn_stop |
|---|---|---|
| base, gpt-oss-120b | 1/3 | 0/3 |
| fix, gpt-oss-120b | 1/3 | 0/3 |
| base, qwen3.8-27b | 0/3 | 0/3 |
| fix, qwen3.8-27b | 0/3 | 0/3 |

All 3 flagged messages (2 simulations, gpt-oss-120b) were read blind to version, and all are real
merges: "...still with the HEPA filter. That's it.My name's Noah Ito.The address is the same one...",
"...Go ahead and make those updates.Okay, sounds good. Let me know once it's all updated.", and one
turn written twice in a row ("...Otherwise I'm good.Alright, got it. Thanks for sorting that
out..."). Days 1-15 (87 simulations per cell): merged_turns base 16/87, fix 20/87 with gpt-oss-120b,
0/87 with qwen3.8-27b in both versions; first_turn_stop base 4/87, fix 3/87 with gpt-oss-120b, 0 with
qwen3.8.

**RQ3 collection complete (2026-12-07 01:39 IST).** All four cells hold 87 valid simulations (29 tasks
× 3 trials), 348 in all. Every infrastructure error was replaced by a valid re-run on extra attempt 1;
no cell needed a second extra attempt and no task was dropped (section 8). Things to carry into the
analysis write-up:

- Infra errors before re-runs came from Groq's qwen3.8-27b daily limit (chunks 4, 7, 10 and 14), a
  laptop shutdown (chunk 6), a reboot during a pause (chunk 12, no simulation saved), and a
  TLS-intercepting network (chunk 15).
- Section 14's same-day blocking was broken for part or all of chunks 4, 6, 7, 10, 14 and 15. In each
  case base and fix still ran on the same commits, machine, agent build and flags.
- The NVIDIA userspace changed from 620.70 to 620.73 during chunk 12. Base × qwen3.8-27b of chunk 12
  and every cell of chunks 13-15 ran on 620.73.
- Two blinding slips: per-version turn and token counts for tasks 27 and 32 (day 4), and one cell's
  running mean reward (fix × gpt-oss-120b, day 10; not recorded here).
- The daily check prints each cell's merged_turns count next to the version-hidden flag list. On days
  when every flag came from one cell, the version could be deduced, and the day entries above pair
  the quotes with those tables. The end-of-study blind labelling should therefore be done by an agent
  that has seen only the blind sheet.

## 2026-12-07: RQ3 analysis (blind reading of the flagged stops, frozen analysis): CONFIRMATORY

**Blind reading (section 14; deviation 2026-11-07).** `scripts/analyze_rq3.py --export-blind-sheet`
wrote 48 flagged simulations (strict or loose stop screen) to `results/rq3_analysis/blind_reading/`. They
were labelled by a fresh Claude Code subagent running `claude-opus-5-5`, the model named in the
deviation row. The main session did not label them, because it had seen the daily write-ups, which pair
flagged quotes with per-cell counts (day 13 caveat), and because of the two blinding slips. The
subagent was given only `blind_sheet.md`, the empty `blind_labels.csv` and the RQ1 criteria. It was told
not to open anything else, including the key, and it marked no item "seen with version". After its
first pass it listed labels that rested on guesses about the gold arguments or the policy. It then got
the gold actions of the 24 tasks on the sheet (`gold_actions_given_to_reader.json`) and the retail
policy. Both are byte-identical in base and fix. With them it changed 4 labels: 3 from yes/likely to
yes/yes, and 1 from yes/no to no/no. The author did not check the labels before the key was opened.
Pooled: expected_action 22 yes / 26 no; deciding 10 yes / 7 likely / 31 no. The reader judged 8 of the
48 flags "not a premature stop". Two are customers who agree to wait and leave. Six are a different
simulator failure that the RQ1 labels do not capture: the customer ends the call with something still
unserved, during authentication (2) or on a new request the agent never proposed (4). This class was
not pre-registered and is reported here only as an observation.

**Results** (`results/rq3_analysis/report.md`; mode final, 29 of 29 tasks, 87 valid simulations per
cell, B = 10,000, seed 20261011):

- **H3a (confirmatory): not supported.** gpt-oss-120b strict premature stops base 28/87 (0.322), fix
  17/87 (0.195); D_stop = -0.126 [-0.253, 0.000]. The upper bound reaches 0, so the CI is not entirely
  below 0. The direction is the predicted one.
- **H3b (confirmatory): not supported.** Simulator gap pass^1(qwen3.8) - pass^1(gpt-oss): base 0.253,
  fix 0.276; DiD = -0.023 [-0.195, 0.161]. Not detected at this sample size (weakly powered).
- **H3c (secondary).** pass^1 fix - base: gpt-oss-120b 0.172 -> 0.253, +0.080 [0.000, 0.172];
  qwen3.8-27b 0.425 -> 0.529, +0.103 [-0.034, 0.241]. pass^3: gpt-oss 0.069 -> 0.138, qwen3.8 0.379 ->
  0.345. Both simulators gained by similar amounts, which is why the gap did not shrink. qwen3.8 has no
  premature stops in either version, so its gain is not from fewer stops.
- **H3d (secondary).** Loose stops gpt-oss 30 -> 18, qwen3.8 0 and 0. Merged turns gpt-oss 16 -> 20,
  qwen3.8 0 and 0. First-turn stops gpt-oss 4 -> 3. Mean customer turns gpt-oss 5.2 -> 5.9, qwen3.8 7.9
  -> 8.6. No `max_steps` terminations. Hand-read (blind): base 30 flagged, 12 on an expected action, the
  stop deciding in 5 and likely deciding in 4; fix 18 flagged, 10 on an expected action, 5 deciding and
  3 likely. The fix removed mostly flags where the stop did not cost a correct action; deciding or
  likely-deciding stops went from 9 to 8.
- **H3e (exploratory).** No variance component or share differs between versions (every fix - base
  CI for them includes 0). The mean pass rate pooled over both simulators, p_bar, is higher with the
  fix: +0.092 [0.017, 0.161]. This is exploratory and not a pre-registered decision.
- **Exploratory (deviation 2026-10-31), without merged-turn or first-turn-stop simulations:** H3a
  -0.155 [-0.292, -0.012] (CI below 0), H3b -0.054 [-0.226, 0.131]. This analysis is exploratory and
  does not change the confirmatory verdict.
- Context (exploratory, different tau2 version): RQ3 base reproduces RQ1's pass^1 gap of 0.253, with
  both simulators 0.138 lower than on `main` (0.310 / 0.563). gpt-oss-120b's strict stops are 28/87 on
  2.0 base vs 11/87 on `main`. The 2.0 default caller persona (#710) is one candidate cause; it was not
  tested.

**Verification.** `results/rq3_analysis/verify_rq3_independent.py` recomputes the numbers with its own
arithmetic and bootstrap (seed 12345, not the frozen one); only the stop screen is shared, through
`whose_noise.fidelity.simulation_fidelity`. All 12 pass^k values, both strict-stop counts, every point
estimate and the hand-read table match. Its intervals agree within bootstrap noise, and H3a's upper
bound is again 0.000, with 3.4% of resamples at or above 0.

**Caveats for the write-up:** same-day blocking broken for parts of chunks 4, 6, 7, 10, 14 and 15;
NVIDIA 620.70 -> 620.73 from chunk 12; two blinding slips (day 4, day 10); and the blind reading was done
by an LLM, as the 2026-11-07 deviation row states. Every infra error was replaced on extra attempt 1;
no task was dropped.

## 2026-12-07: RQ3 record completed: driver history, GPU power state, deviation rows

Three rows were added to PREREGISTRATION section 12 (dated 2026-12-07), all recorded after the
analysis had run and changing none of its numbers:

1. **Blocking and schedule as run:** the gate skips, the five dates with more than one chunk, and the
   six chunks where base and fix did not run on the same day (4, 6, 7, 10, 14, 15), with the
   simulations concerned.
2. **NVIDIA driver and GPU power state.** Correction of the day-12, day-15 and analysis entries, which
   named only the 620.70 -> 620.73 change: `/var/log/pacman.log` shows the driver had already gone from
   615.78.08 to 620.70.06 on 2026-11-10. Chunks 2-4 ran on 615.78.08; chunk 4's 3 re-run simulations,
   chunks 5-11 and three cells of chunk 12 on 620.70.06; the last cell of chunk 12 and chunks 13-15 on
   620.73.04. New finding from `llama_server.log`: in 9 of the 21 agent-server sessions the agent
   generated about 4.5 tokens/s instead of about 42 (prompt evaluation about 360 instead of 1,600
   tokens/s). These are chunk 6 and its re-run, chunks 9 and 11, the first run of chunk 12, chunk 15 and
   its re-run, and the re-runs of chunks 10 and 14. GPU utilisation was 99-100% at 50-57 °C when it was
   checked live in four of them (chunks 9 and 11, chunk 15 and its re-run), and VRAM use was 4.9 GB
   (chunk 9), so the model was on the GPU. In the four sessions whose boot
   history survives, the slow ones followed a resume from suspend and the fast ones a fresh boot.
   (Corrected 2026-12-08: the conclusion drawn here, that the GPU stays power-limited after any
   resume, is wrong as stated. RQ2 day 1 ran at about 43 tokens/s after one resume on mains power. In
   the two slow sessions with surviving logs the laptop had woken from sleep on battery since boot.
   The cause is not established.) No request timed out. This changes run time
   only (chunk 9 took 2 h 12 min; chunk 13 took 31 min), which is not an outcome (section 3).
3. **How the flagged stops were read:** the fresh `claude-opus-5-5` reader, the gold actions and policy
   it was given for its recheck, and the main session's three exposures.

Practical note for RQ2 (revised 2026-12-08): a fresh boot has given full speed every time; whether
sleeping on mains power is safe is not settled. The speed of a session can be read from the
`eval time` lines of `llama_server.log` a minute after it starts.

## 2026-12-08: RQ2 day 1 (task 1/12, task 5)

All three arms in one grid, 00:31-00:43 IST, started by hand at the author's request. The 24 h gate
was skipped by backdating `rq3_state/last_attempt`: the start came 22 h 52 min after RQ3's last run
ended (2026-12-07 01:39), not 24 h after it as the 2026-11-07 deviation row says. Before the start,
gpt-oss-120b's remaining quota was estimated at ~199K of 200K (1.3 margin) and Groq's certificate
chain was checked. 6 simulations, 0 infra errors, no rate-limit errors, all ended `user_stop`; no "run
config has changed" warning. The agent ran at full speed (41 tokens/s, NVIDIA 620.73.04).

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.05, 0.24 |
| hi_code_mixed | 0/2 | 0/2 | 0.04, 0.04 |

The leak share is Devanagari letters over all customer letters. All four Hindi simulations contain
some Devanagari. Section 11's rule is about the pooled romanized share (above 50%), which is computed
when collection ends. Simulator tokens: 106K by our count for the 6 simulations (138K with the 1.3
margin; the largest simulation 39K), against 194K planned, so this task fitted the daily quota. No
outcome was looked at (section 10).

## 2026-12-09: RQ2 day 2 (task 2/12, task 9)

All three arms in one grid, 09:43-09:54 IST, started by hand at the author's request, 33 h after day 1
ended (no gate skip). Before the start, gpt-oss-120b's remaining quota was estimated at ~200K and
Groq's certificate chain was checked on the campus Wi-Fi. A guard stopped the run on the first
certificate error; it did not fire. 6 simulations, 0 infra errors, no rate-limit or certificate
errors, all ended `user_stop`; all three runs resumed ("Resuming run from 2 runs. 2 runs remaining.")
without a "run config has changed" warning. The agent ran at full speed (41 tokens/s, fresh boot).

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 1/2 | 0/2 | 0.10, 0.01 |
| hi_code_mixed | 0/2 | 0/2 | 0.03, 0.06 |

The flagged `hi_romanized` message was read (no outcome shown) and is a real merge of several customer
turns: "...aap please meri order ki details check kar dijiye.Theek hai, aapko koi aur detail chahiye
ho toh batayein.Haan, dono items ke exchange ke liye aapko confirmation chahiye hoga, theek
hai.Actually, maine socha tha dono exchange karunga...". The same message switches to Devanagari
partway. This is the first merged turn in a Hindi arm; the pilots' Hindi simulations had none.
Days 1-2 (4 simulations per arm): merged_turns en_plain 0/4, hi_romanized 1/4, hi_code_mixed 0/4;
first_turn_stop 0/4 in every arm. Simulator tokens: 101K by our count (132K with the 1.3 margin; the
largest simulation 27K). A forecast scaled from RQ1's English token use had put this task at about
52K; with two days at 138K and 132K, plan every RQ2 day at about 140K. No outcome was looked at
(section 10).

## 2026-12-11: tau2 replaces a simulation after any error; conversations dropped in RQ1, RQ3 and RQ2

Found on 2026-12-10 during RQ2 day 3. tau2's `run_with_retry` (`src/tau2/runner/progress.py`) retries a
simulation up to 3 times on any exception and saves only the attempt that completes. An attempt that
fails on the agent's side therefore leaves no record: no `infrastructure_error`, nothing in
`results.json`. Only a "Retry n/3 for task" line in the run log shows it. Sections 3 and 8 did not
anticipate this. All logs were searched for such lines with an agent-side cause:

| Study | Cell | Task, trial | Cause | Saved replacement |
|---|---|---|---|---|
| RQ1 | qwen3.8-27b | 100, all 3 trials (2026-10-24, 10-25) | agent request over the 16,384-token context (16,453; 16,453; 16,614 tokens) | passed, 3 of 3 |
| RQ1 | gpt-oss-120b | 102, trial 3 (2026-10-25) | same (16,567 tokens) | failed |
| RQ3 | fix × qwen3.8-27b | 55, trial 2 (2026-11-18) | same (16,436 tokens) | failed |
| RQ3 | base × qwen3.8-27b | 74, trial 3 (2026-11-26) | same (16,452 tokens) | failed |
| RQ2 | hi_romanized | 12, trial 1 (2026-12-10) | agent's first reply never ended; request cancelled after 600 s, 7 times | saved; outcome not looked at |
| RQ2 | hi_romanized | 12, trial 2 (2026-12-11) | agent's first reply never ended and was cut at the context limit (11,330 tokens); the next call, to Groq, then failed on DNS | saved; outcome not looked at |

Retries after rate limits, certificate errors and connection resets are not listed; they are the
infra errors already reported day by day.

**Why it matters.** A conversation that outgrows the agent's context, or in which the agent cannot
stop writing, is one the agent was losing. Replacing it with a fresh conversation favours the agent.
The effect can differ between simulators (qwen3.8-27b's conversations are longer) and may differ
between language arms.

**Worst-case bound** (exploratory; each replaced conversation counted as a failure in place of its
replacement):

- RQ3: no number changes. Both replacements failed too, so every estimate in
  `results/rq3_analysis/report.md` stands.
- RQ1: only qwen3.8-27b's task 100 changes. pass^1 0.563 -> 0.529, pass^3 0.517 -> 0.483, and the
  paired contrast gpt-oss-120b minus qwen3.8-27b -0.253 [-0.425, -0.092] -> -0.218 [-0.379, -0.069]
  (own task-cluster bootstrap, B = 10,000, seed 12345; it reproduces the report's interval for the
  analysed data). The simulator gap remains, a little smaller.
- RQ2: computed when collection ends.

**GPU speed and the endless reply.** The 2026-12-07 entry and deviation row said the slow GPU state
changes run time only. That is not established. On 2026-12-10 the agent had dropped to 3.3 tokens/s,
each attempt at the endless reply hit the 600 s request timeout, and after 7 attempts (20:06-21:16)
tau2 replaced the conversation. On 2026-12-11 the same reply came at full speed, on the first agent
turn of trial 2: it was cut at the context limit after 11,330 tokens (5 min 19 s) and tau2 went on to
the customer's turn. A DNS failure on the campus Wi-Fi then ended that attempt, so it is still not
known how such a conversation ends when nothing interrupts it; the agent's next request would be over
its context. GPU speed therefore changes how the reply is cut off (timeout or context limit) and how
long that takes; whether it changes what is saved is open. No agent request timed out in RQ1 or RQ3
(no such line in any of their 34 logs). The endless first reply has now occurred in 2 of the 5
`hi_romanized` task-12 conversations that were started.

**From now on** the daily check counts "Retry n/3" lines with an agent-side cause, and each RQ2 day
starts only after a GPU speed probe shows full speed.

## 2026-12-10 and 2026-12-11: RQ2 day 3 (task 3/12, task 12); stopped once, arms split over two days

Started by hand on 2026-12-10 at 20:04 IST, 34 h after day 2 (no gate skip), on the campus Wi-Fi with a
full quota. `en_plain` finished by 20:06 (2 simulations). At 20:09:29 the charger was unplugged for 14
seconds; the agent's speed dropped from 42 to 3.3 tokens/s and stayed there. This is the clearest
evidence so far for the slow GPU state: it began when the laptop went onto battery while the GPU was
working. The first `hi_romanized` conversation hit the agent's endless reply (2026-12-11 entry above)
and was replaced by tau2 at 21:16; the replacement was saved. The author chose to stop the run, and it
was stopped at 21:28:44 during `hi_romanized` trial 2, which was not saved.

The rest ran on 2026-12-11, 20:26-20:39 IST, started by hand once the quota was full again (no gate
skip; a 10-second probe on a separate port showed the GPU at full speed first). `hi_romanized` trial
2 lost its first conversation as described above (endless reply, then a DNS failure at 20:35) and its
second one was saved; both `hi_code_mixed` simulations followed. In total 6 simulations saved, 0 infra
errors, no rate-limit or certificate errors, all ended `user_stop`; no "run config has changed"
warning. The agent ran at 42 tokens/s on 2026-12-11.

**Arms split over two days (section 10).** `en_plain` and `hi_romanized` trial 1 ran on 2026-12-10;
`hi_romanized` trial 2 and both `hi_code_mixed` simulations ran on 2026-12-11.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.01, 0.00 |
| hi_code_mixed | 0/2 | 0/2 | 0.01, 0.02 |

Days 1-3 (6 simulations per arm): merged_turns en_plain 0/6, hi_romanized 1/6, hi_code_mixed 0/6;
first_turn_stop 0/6 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 2, both `hi_romanized` task 12. Simulator tokens of the 6 saved simulations: 60K by our count (78K
with the 1.3 margin); the replaced and unsaved conversations used more, which is not in the files. No
outcome was looked at (section 10).

## 2026-12-12: RQ2 day 4 (task 4/12, task 17); power cuts, slow GPU, one conversation replaced

Started by hand at 12:20:07 IST, the 24 h gate skipped at the author's request (it would have opened at
20:40). Before the start: fresh boot at 12:16, GPU probe 55.2 tokens/s, charger in, Groq certificate
chain valid on the Gehu Central Block Wi-Fi, quota about 184K. Ended 14:04:52 with all 6 simulations
saved, 0 infra errors, no rate-limit, certificate or DNS errors, all ended `user_stop`, no "run config
has changed" warning.

`en_plain` (12:20-12:21) and `hi_romanized` (12:21-12:23) ran at 42-44 tokens/s. `hi_code_mixed` trial 1
started at 12:23:35, and the agent's first reply, 2 s in, never ended. At 12:26:45 the laptop lost mains
power for 14 s; the agent dropped from about 44 to 3.65 tokens/s within 3-6 s and stayed there for the
rest of the run. This is the same trigger as on 2026-12-10. The Wi-Fi access point disappeared 6 s
later and there were five more power losses (12-48 s) by 13:19, so these were probably building power
cuts, not the charger. That is not confirmed. The endless reply reached 8,723 tokens by the 600 s
request timeout (12:33); six more attempts at the same request, now at about 4 tokens/s, also timed
out, and at 13:33:42 tau2 replaced the conversation ("Retry 1/3"). The replacement (381 s) was saved.
Trial 2 (13:40-14:04, 1,487 s at 3.6 tokens/s) had one agent request time out at 13:50:42 after 2,161
tokens. LiteLLM sent the same prompt again and got a 241-token reply, and the conversation went on. So
the saved trial 2 contains a regenerated agent turn. Its conversation was not replaced.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.16, 0.02 |
| hi_code_mixed | 0/2 | 0/2 | 0.08, 0.08 |

Days 1-4 (8 simulations per arm): merged_turns en_plain 0/8, hi_romanized 1/8, hi_code_mixed 0/8;
first_turn_stop 0/8 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 3, all after an endless first reply (`hi_romanized` task 12 twice, `hi_code_mixed` task 17 trial 1
once). Simulator tokens of the 6 saved simulations: 82K by our count (106K with the 1.3 margin).

**Blinding slip.** While finding the cause of the retry, Claude printed a range of the day log that
included tau2's summary box for one simulation, the saved replacement of `hi_code_mixed` task 17 trial
1. The box shows that simulation's database and action checks, so this one RQ2 outcome is known to
Claude. It is not recorded here and was not passed on to the author. `analyze_rq2.py` was frozen
before any RQ2 data (9a9e140), and the worst-case bound for replaced conversations is fixed by the
2026-12-11 entry, so no analysis choice depends on it. From now on, reads of a day log also drop the
summary-box lines (lines starting with a box-drawing character).

## 2026-12-14: RQ2 day 5 (task 5/12, task 18); one conversation replaced after a context overflow

Started by hand at 22:12:30 IST, 56 h after day 4 (gate open, full quota), on a phone hotspot (Groq
certificate chain valid, 0% packet loss). Same boot as day 4, yet the GPU probe showed 55.4 tokens/s:
the slow state of 2026-12-12 had cleared without a reboot. The agent ran at 31-44 tokens/s (median 42)
for the whole day, with no change of mains power. Ended 22:22:19 with all 6 simulations saved, 0 infra
errors, no rate-limit, certificate, DNS or timeout errors, all ended `user_stop`, no "run config has
changed" warning.

`hi_code_mixed` trial 1 was replaced by tau2 at 22:19:54. The conversation grew turn by turn (agent
context 12.7K, 14.1K, 15.7K tokens; longest single reply of the day 983 tokens) until the next agent
request, 16,754 tokens, was over the 16,384-token context. LiteLLM sent it 4 times, then tau2 started
the simulation again ("Retry 1/3"); the replacement was saved. This is the overflow seen in RQ1 and
RQ3 (2026-12-11 entry), not an endless reply.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 1/2 | 0/2 | 0.00, 0.03 |
| hi_code_mixed | 0/2 | 0/2 | 0.06, 0.00 |

The flagged `hi_romanized` message (trial 1) was read (no outcome shown): "Main same leather office
chair ka exchange chahti hoon, payment method credit card se karungi.Agar same product available nahi
hai, toh please mujhe gray leather office chair with fixed armrest de dijiye.###STOP###". The cue is
the missing space at "karungi.Agar"; the text reads as one turn (a request and a fallback), unlike the
day-2 message, which held several turns. The message ends with `###STOP###`.

Days 1-5 (10 simulations per arm): merged_turns en_plain 0/10, hi_romanized 2/10, hi_code_mixed 0/10;
first_turn_stop 0/10 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 4 (3 endless first replies, 1 context overflow; `hi_romanized` 2, `hi_code_mixed` 2). Simulator
tokens of the 6 saved simulations: 78K by our count (102K with the 1.3 margin). No outcome was looked
at (section 10).

## 2026-12-16: RQ2 day 6 (task 6/12, task 26); an endless reply at full speed, conversation replaced

At 23:38 on 2026-12-15 the GPU probe showed the slow state (6.2 tokens/s). Mains power had dropped
several times that evening (19:24-19:34 while the laptop slept, and for 12 s each at 20:44 and 20:46
while it was awake), and the laptop then slept from 22:46 to 23:36. Which of these caused it is not
known. The day was not started; the author rebooted at 23:54, the probe then showed 55.2 tokens/s, and
the run was started by hand at 00:00:07 on 2026-12-16 so that all three arms fall on one date (gate
open, 26 h after day 5; full quota; Groq certificate chain valid, 0% packet loss). Ended 00:14:10 with
all 6 simulations saved, 0 infra errors, no rate-limit, certificate, DNS or timeout errors, all ended
`user_stop`, no "run config has changed" warning. Agent speed 31-44 tokens/s (median 42), no change of
mains power.

`hi_romanized` trial 2 was replaced by tau2 at 00:10:06. At 00:05:03, with 5.7K tokens of conversation
before it, the agent began a reply that did not end; at full speed (35.5 tokens/s) it ran for 301 s and
was cut at the context limit after 10,688 tokens. The customer's turn followed, and the agent's next
request (16,455 tokens) was over the 16,384-token context. LiteLLM sent it 4 times, then tau2 started
the simulation again ("Retry 1/3"). The replacement was saved. This answers the question left open on
2026-12-11 for this one case: at full speed an endless reply is cut at the context limit and the
conversation is then replaced all the same, so GPU speed changed how long it took, not what was saved.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.02, 0.06 |
| hi_code_mixed | 0/2 | 0/2 | 0.01, 0.06 |

Days 1-6 (12 simulations per arm): merged_turns en_plain 0/12, hi_romanized 2/12, hi_code_mixed 0/12;
first_turn_stop 0/12 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 5, all in the Hindi arms (`hi_romanized` 3, `hi_code_mixed` 2, `en_plain` 0); 4 after an endless
reply, 1 after gradual growth past the context. Simulator tokens of the 6 saved simulations: 76K by our
count (99K with the 1.3 margin). No outcome was looked at (section 10).

## 2026-12-18: RQ2 day 7 (task 7/12, task 27); again an endless reply, conversation replaced

On 2026-12-16 at 22:58 the probe had shown the slow state again (6.2 tokens/s), after the laptop slept on
battery and woke at 22:52 still on battery; the day was not started then. On 2026-12-18 (boot 16:07) the
probe showed 55.3 tokens/s, and the run was started by hand at 17:32:16, gate open (65 h after day 6),
full quota, on a wired USB network link (10 of 10 HTTPS requests to Groq answered, certificate chain
valid). Ended 17:47:36 with all 6 simulations saved, 0 infra errors, no rate-limit, certificate, DNS,
timeout or connection errors, all ended `user_stop`, no "run config has changed" warning. Agent speed
33-44 tokens/s (median 42), no change of mains power during the run. Written up on 2026-12-20.

`hi_code_mixed` trial 2 was replaced by tau2 at 17:45:45, in the same way as on day 6: with 5.3K tokens
of conversation before it, the agent wrote a reply that did not end (11,043 tokens in 311 s at 35.5
tokens/s), cut at the context limit; the agent's next request (16,486 tokens) was over the 16,384-token
context, LiteLLM sent it 4 times, and tau2 started the simulation again ("Retry 1/3"). The replacement
was saved.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.00, 0.00 |
| hi_code_mixed | 0/2 | 0/2 | 0.09, 0.07 |

Days 1-7 (14 simulations per arm): merged_turns en_plain 0/14, hi_romanized 2/14, hi_code_mixed 0/14;
first_turn_stop 0/14 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 6, all in the Hindi arms (`hi_romanized` 3, `hi_code_mixed` 3, `en_plain` 0); 5 after an endless
reply, 1 after gradual growth past the context. Simulator tokens of the 6 saved simulations: 89K by our
count (116K with the 1.3 margin). No outcome was looked at (section 10).

## 2026-12-20: RQ2 day 8 (task 8/12, task 32); conversation replaced, slow GPU after a power loss

Started by hand at 12:21:38 IST, gate open (43 h after day 7), full quota, fresh boot at 12:09, probe
55.2 tokens/s, on Wi-Fi with a valid Groq certificate chain (10 of 10 HTTPS requests answered). Ended
12:48:35 with all 6 simulations saved, 0 infra errors, no rate-limit, certificate, DNS, timeout or
connection errors, all ended `user_stop`, no "run config has changed" warning.

`hi_romanized` trial 2 was replaced by tau2 at 12:31:40, as on days 6 and 7: with 8.5K tokens of
conversation before it, the agent wrote a reply that did not end (7,846 tokens in 230 s at 34 tokens/s),
cut at the context limit; the next agent request (16,437 tokens) was over the context, LiteLLM sent it
4 times, and tau2 started the simulation again. The replacement was saved.

Mains power was lost from 12:38:56 to 12:43:40, during `hi_code_mixed` trial 2. The agent dropped from
about 37 to 4 tokens/s and stayed there after the power came back; its last 4 replies ran at 3.6-4.2
tokens/s. No request reached the 600 s timeout, so this changed run time only. This is the third time
the slow state began when mains power was lost while the GPU was working (2026-12-10, 12-12, 12-20).

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.00, 0.02 |
| hi_code_mixed | 1/2 | 0/2 | 0.06, 0.05 |

The flagged `hi_code_mixed` message (trial 2) was read (no outcome shown): "Mera order ID #W9319364 hai.
कृपया इस tablet ka refund ya reorder karne mein madad karein.Mera order ID #W9319364 hai, aur yeh order
15 December 2026 ko place hua tha. कृपया is information se dobara check kar dijiye." The order-ID
sentence comes twice, the second time with a follow-up request, so it reads as two customer turns in
one message. It is the first merged turn in `hi_code_mixed`.

Days 1-8 (16 simulations per arm): merged_turns en_plain 0/16, hi_romanized 2/16, hi_code_mixed 1/16;
first_turn_stop 0/16 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 7, all in the Hindi arms (`hi_romanized` 4, `hi_code_mixed` 3, `en_plain` 0); 6 after an endless
reply, 1 after gradual growth past the context. Simulator tokens of the 6 saved simulations: 143K by our
count (185K with the 1.3 margin), the heaviest RQ2 day so far and above the 140K planned per day; Groq
reported no rate limit. No outcome was looked at (section 10).

## 2026-12-21: RQ2 day 9 (task 9/12, task 33); no retries

Started by hand at 13:54:13 IST, gate open (25 h after day 8), full quota, on the wired USB link (Groq
certificate chain valid, 10 of 10 HTTPS requests answered). Boot at 11:31; mains power was lost from
13:16 to 13:31 while the laptop slept, and it woke on mains power; the probe then showed 55.1 tokens/s,
so a power loss during sleep did not bring on the slow state this time. Ended 14:04:58 with all 6
simulations saved, 0 infra errors, no rate-limit, certificate, DNS, timeout or connection errors, all
ended `user_stop`, no "run config has changed" warning, and no "Retry" line. Agent speed 36-44
tokens/s (median 41), longest reply 1,213 tokens, no change of mains power during the run.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.01, 0.00 |
| hi_code_mixed | 0/2 | 0/2 | 0.00, 0.00 |

Days 1-9 (18 simulations per arm): merged_turns en_plain 0/18, hi_romanized 2/18, hi_code_mixed 1/18;
first_turn_stop 0/18 in every arm. Conversations replaced by tau2 so far in RQ2: 7 (unchanged).
Simulator tokens of the 6 saved simulations: 109K by our count (142K with the 1.3 margin). No outcome
was looked at (section 10).

## 2026-12-22: RQ2 day 10 (task 10/12, task 42); no retries, heaviest day

Started by hand at 15:10:35 IST, gate open (25 h after day 9), full quota, on the wired USB link (Groq
certificate chain valid, 10 of 10 HTTPS requests answered). Boot at 13:27; the laptop slept from 13:52
to 15:08 on mains power; probe 55.2 tokens/s. Ended 15:26:51 with all 6 simulations saved, 0 infra
errors, no rate-limit, certificate, DNS, timeout or connection errors, all ended `user_stop`, no "run
config has changed" warning, and no "Retry" line. Agent speed 31-44 tokens/s (median 39), longest reply
1,729 tokens, no change of mains power during the run. Long conversations: the agent's context passed
14K tokens in several of them and reached 15,618 of 16,384, but none went over.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.03, 0.01 |
| hi_code_mixed | 0/2 | 0/2 | 0.04, 0.01 |

Days 1-10 (20 simulations per arm): merged_turns en_plain 0/20, hi_romanized 2/20, hi_code_mixed 1/20;
first_turn_stop 0/20 in every arm. Conversations replaced by tau2 so far in RQ2: 7 (unchanged).
Simulator tokens of the 6 saved simulations: 157K by our count (204K with the 1.3 margin), the
heaviest RQ2 day; Groq reported no rate limit, so the margin is conservative. No outcome was looked at
(section 10).

## 2026-12-23: RQ2 day 11 (task 11/12, task 49); conversation replaced, and the replacement ends in a cut-off reply

At 18:20 the probe showed the slow state (6.2 tokens/s): the laptop had slept on battery and woke at
18:15 still on battery. The author plugged in and rebooted at 18:48; the probe then showed 55.3
tokens/s. Started by hand at 18:50:33 IST, gate open (27 h after day 10), full quota, on Wi-Fi (Groq
certificate chain valid, 10 of 10 HTTPS requests answered). Ended 19:08:17 with all 6 simulations
saved, 0 infra errors, no rate-limit, certificate, DNS, timeout or connection errors, all ended
`user_stop`, no "run config has changed" warning. Agent speed 31-44 tokens/s (median 40), no change of
mains power during the run.

`hi_romanized` trial 1 was replaced by tau2 at 18:56:56: the agent wrote a reply that did not end (5,997
tokens in 182 s), cut at the context limit; the next agent request (16,474 tokens) was over the
context, LiteLLM sent it 4 times, and tau2 started the simulation again. The replacement (18:56:58 to
19:01:12) had an endless reply too: 4,585 tokens, in Devanagari, cut mid-sentence at the context limit
at 19:01:10. The customer's next message ended the conversation, so no further agent request was made
and nothing overflowed. The replacement was saved with the cut-off reply as its last agent turn
(message 22 of 24). It is the first saved RQ2 conversation with such a reply.

| Arm | merged_turns | first_turn_stop | script leak share per simulation |
|---|---|---|---|
| en_plain | 0/2 | 0/2 | - |
| hi_romanized | 0/2 | 0/2 | 0.15, 0.06 |
| hi_code_mixed | 0/2 | 0/2 | 0.04, 0.08 |

Days 1-11 (22 simulations per arm): merged_turns en_plain 0/22, hi_romanized 2/22, hi_code_mixed 1/22;
first_turn_stop 0/22 in every arm. Conversations replaced by tau2 after an agent-side event so far in
RQ2: 8, all in the Hindi arms (`hi_romanized` 5, `hi_code_mixed` 3, `en_plain` 0); 7 after an endless
reply, 1 after gradual growth past the context. Simulator tokens of the 6 saved simulations: 100K by our
count (130K with the 1.3 margin). No outcome was looked at (section 10).

## Engineering notes that affect results

- Tasks with NL assertions need an OpenAI judge; without a key they end in
  `infrastructure_error` at evaluation. Primary task set = 29 judge-free test tasks.
- Groq per-minute limits require `"retry_strategy": "exponential_backoff_retry"` in simulator
  `llm_args`; LiteLLM's default `constant_retry` retries instantly and kills whole tasks.
- Groq daily quota is per model and rolling (24 h), so quota from the previous evening carries over.
- tau2 2.0 hashes the raw bytes of language-pack and rule files and refuses to resume when they change,
  so a checkout must keep the same line endings (`core.autocrlf`) for the whole of a run.
- Right after a resume from suspend, logind refuses sleep inhibitors for a moment; the timer's catch-up
  run then failed at `systemd-inhibit` (2026-11-07 15:34, an idle check, no day lost). `study_day.sh` now
  takes the inhibitor itself, retries for two minutes, and otherwise runs without it.

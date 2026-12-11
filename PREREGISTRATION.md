# Pre-registration: Whose noise is it?

> **FROZEN on 2026-10-20.** Reference: the git tag `prereg-v1` (the commit that adds this text).
> Frozen **before** the first RQ2 simulation. RQ1 data collection had already started on 2026-10-11
> against an earlier unfrozen draft of this document; section 12 records every RQ1-relevant change
> made since then. The frozen text is never edited. Every later change goes in the **Deviations log**
> (section 12) with a date and a reason, and any analysis affected by a deviation is reported as
> exploratory.

| Field | Value |
|---|---|
| Title | Whose noise is it? Decomposing tau-bench reliability noise for a small open agent with English and Hindi/Hinglish text users |
| Author | Nilay Joshi (Graphic Era Hill University) |
| Draft date | 2026-10-11; frozen 2026-10-20 |
| Code | this repository (`whose_noise` package, `scripts/run_grid.py`) |
| Benchmark | tau2-bench v1.0.1, retail domain. RQ1 runs on `main` at `4ce7c039`. RQ2 runs on the `tau-multilingual` branch at `8ff48b8e` plus the Windows run-lock patch in `patches/` (no behavioural change) |

---

## 1. Research questions

- **RQ1 (noise decomposition).** With the agent fixed, how is the variance of the binary tau2 verdict
  split between task, user simulator (mean shift, and task x simulator interaction) and re-run noise?
- **RQ2 (language).** Is the agent's success rate with a Hindi romanized text user different from
  English by more than the run-to-run noise floor? Is the same true for Hinglish code-mixed text?

## 2. Hypotheses and estimands

All estimands are on the probability scale. RQ1 estimands are defined on the task population that the
29 judge-free retail test tasks stand for; RQ2 estimands on the 12 tasks of section 4.

| ID | Type | Estimand | Prediction | Decision rule |
|---|---|---|---|---|
| H1a | confirmatory | Re-run (residual) component `E[p_ts (1 - p_ts)]`, with the agent and simulator at temperature 0 | > 0. Serving nondeterminism alone makes verdicts flip. | Lower bound of the 95% task-bootstrap CI > 0 |
| H1b | confirmatory | `task_x_simulator` component (Design A) | > 0. Changing the simulator model changes *which* tasks pass, not just the mean. | Lower bound of the 95% CI > 0 |
| H1c | exploratory | Share of repeat pairs whose first divergent message is a **user** message (first-divergence attribution, RESEARCH_NOTES section 5) | No directional prediction. Reported with a 95% task-bootstrap CI. | - |
| H2 | **primary** confirmatory | `Delta_rom = pass^1(hi_romanized) - pass^1(en_pack)`, paired by task | != 0 (two-sided) | Paired task-cluster bootstrap 95% CI excludes 0, Holm-adjusted across {H2, H2b, H2e} |
| H2b | secondary | `Delta_cm = pass^1(hi_code_mixed) - pass^1(en_pack)` | != 0 | Same rule |
| H2e | secondary | `Delta_style = pass^1(hi_code_mixed) - pass^1(hi_romanized)` | != 0 | Same rule |
| H2c | secondary | Difference in infra-error rate and in `max_steps` / `too_many_errors` termination rate, hi vs en | none | Descriptive, with Wilson CIs per condition |
| H2d | exploratory | Residual (re-run) component in hi vs en (`compare_decompositions`) | none | 95% CI of the difference |
| H2f | exploratory | Simulator-fidelity rates per arm (`whose_noise.fidelity`: premature stop, script leakage, customer transfer requests) | none | Descriptive, with Wilson CIs |

What H2 measures: on the branch, a Hindi arm changes the user's language **and** adds the pack's
Hindi agent-language clause to the agent prompt. `Delta_rom` and `Delta_cm` are therefore the effect of
deploying the agent for Hindi-speaking users (user language plus matching agent instruction), not of
the user's language alone. H2e holds the agent clause fixed and isolates the typing style.

"Beyond the noise floor" is defined operationally: a contrast holds only if its Holm-adjusted paired CI
excludes 0. We **also** report each `|Delta|` next to the noise-floor band of the `en_pack` arm
(`variance.noise_floor`, 95% band for two identical single runs on the same 12 tasks). The band is
context for the reader, not a second test.

## 3. Outcome

- Unit: one tau2 simulation (one task, one trial, one condition).
- `y = 1` if `reward_info` is not null and `|reward - 1| <= 1e-6`, else `0`. This is the same as tau2's
  `is_successful`.
- `termination_reason == "infrastructure_error"`, or a null `reward_info`, is **missing**, not 0.
  `whose_noise.tau2_results` flags these rows (`is_infra_error`), and they are excluded from every rate.
- Wall-clock duration is not an outcome. A simulation that completes after a stall (laptop sleep, a
  hung request) is valid.

## 4. Task set

- Domain: retail. Split: `test` from `data/tau2/domains/retail/split_tasks.json` (40 tasks).
- **RQ1: the 29 test tasks with no NL assertions.** Their reward is a deterministic DB/action check,
  with no LLM judge:
  `5, 9, 12, 17, 18, 26, 27, 32, 33, 42, 49, 51, 53, 55, 56, 61, 64, 65, 71, 74, 77, 79, 86, 90, 94, 97, 100, 101, 102`
- **RQ2: the first 12 of those in split-file order:** `5, 9, 12, 17, 18, 26, 27, 32, 33, 42, 49, 51`.
  Chosen for the free-tier budget (section 6) before any RQ2 data existed.
- Excluded (NL assertions scored by a hard-coded LLM judge, see RESEARCH_NOTES section 6):
  `36, 38, 39, 40, 45, 60, 62, 68, 70, 108, 111`.
- Rationale: the judge is a third stochastic model. Its model differs between `main`
  (`gpt-4.1-2025-04-14`) and `tau-multilingual` (`gpt-5.4-mini-2026-03-17`). It needs a paid
  `OPENAI_API_KEY`, and when that key is missing the whole conversation is lost (pilot1, tasks 2-4).
- RQ2 task ids are `<id>_en` (task set `retail_en`) and `<id>_hi` (task set `retail_hi`). Both packs
  keep the English task prose, `user_scenario`, `evaluation_criteria` and `initial_state` of `main`
  (checked by `run_grid.py` before every run), so pairing on the stripped id is valid.
  `retail_hi_identity` is **not** used, because it changes names, addresses and the initial DB.
- The train split (74 tasks) is reserved for pilots and debugging and never enters a confirmatory
  analysis.

## 5. Conditions and fixed settings

| Setting | Value |
|---|---|
| Agent | Qwen3-4B-Instruct-2507, GGUF Q4_K_M (unsloth), llama.cpp `llama-server` release b11552 (Windows CUDA 12.4 build), `--jinja -ngl all -c 16384 --load-mode none --cache-ram 512`, alias `qwen3-4b`, default slots (4) with unified KV and prompt caching on. RTX 3050 6 GB laptop GPU |
| Agent args | `openai/qwen3-4b`, `api_base http://127.0.0.1:8080/v1`, temperature 0.0 |
| User simulator (RQ2 and RQ1 reference) | `groq/openai/gpt-oss-120b`, temperature 0.0, `num_retries 8`, `retry_strategy exponential_backoff_retry` |
| Extra simulator (RQ1) | `groq/qwen/qwen3.8-27b`, same args. S = 2: a third simulator (Gemini) is not included because its free tier allows 5 requests/minute |
| Trials per cell | RQ1: R = 3. RQ2: R = 2 |
| tau2 seed | 300 (tau2 derives the per-trial seeds from it; the agent and user get the same seed) |
| Concurrency | `--max-concurrency 1` (`--workers 0` on the branch) |
| Request timeout | litellm `REQUEST_TIMEOUT=300` s per HTTP request (set by `run_grid.py`); tau2's `--timeout` is **not** used because it grades a timed-out simulation as a failure |
| RQ2 English arm (`en_pack`) | `--task-set-name retail_en --user-persona-id en` |
| RQ2 Hindi romanized (`hi_romanized`) | `--task-set-name retail_hi --user-persona-id hi --text-input-style romanized` |
| RQ2 Hinglish code-mixed (`hi_code_mixed`) | `--task-set-name retail_hi --user-persona-id hi --text-input-style code_mixed` |
| RQ2 flags on every arm | `--no-llm-communicate-judge --target-language-directive-version v3 --agent-caller-locale-context` (the last two are the branch defaults, pinned) |
| Branch | All RQ2 arms on the **same** `tau-multilingual` commit (above), run by `configs/rq2_option_a.json` |

Persona: `--user-persona-id hi` (not a pinned persona). On the branch, `hi` picks the pack persona
whose gender matches the task's caller (`tau2.multilingual.registry.resolve_task_persona`), so the
customer's Hindi first-person grammar agrees with the customer's name. A pinned persona such as
`rishika_hindi_v1` would use female agreement under a male name on 2 of the 12 tasks (33, 49). The
persona is therefore a deterministic function of the task and its variance is part of task variance.

## 6. Design and sample size

- **RQ1, Design A (crossed):** 29 tasks x 2 simulators x 3 repeats, English, on `main` = 174
  simulations.
- **RQ2 (Option A, chosen 2026-10-20):** 12 tasks x 3 arms (`en_pack`, `hi_romanized`,
  `hi_code_mixed`) x 2 repeats, gpt-oss-120b simulator, on the branch = 72 simulations.
- **The sample size is fixed.** It is not extended, shrunk or re-weighted because of interim RQ2
  results. A larger RQ2 study, if any, is a new pre-registration on new tasks.
- Budget (gpt-oss-120b, Groq free plan, 200K tokens/day per model, shared with RQ1): measured ~11.8K
  tokens per English simulation; Hindi estimated ~42K (one smoke simulation measured 31,458 with
  qwen3.8-27b). RQ2 needs about 2.3M simulator tokens, i.e. about 12 days at one task per day, all 3
  arms of a task on the same day.
- **Power (illustrative only, not a result).** The paired SE of `Delta` is `SD(d_t) / sqrt(12)`, where
  `d_t` is the per-task difference of mean success. If `SD(d_t)` = 0.3, SE ~ 0.087 and the MDE at 80%
  power / alpha 0.05 ~ 2.8 x SE ~ **0.24**; if 0.4, MDE ~ **0.32**. Only large language effects are
  detectable at this size. A null H2 is reported as "not detected at this sample size", never as "no
  difference".

## 7. Analysis plan

Everything below uses this repo's code. Bootstrap seed 20261011 (`variance.DEFAULT_BOOTSTRAP_SEED`),
B = 10,000 replicates, percentile intervals, resampling **tasks** (whole task slabs, all conditions
together for paired contrasts). With fewer than 20 tasks the percentile interval under-covers; this is
stated next to every RQ2 interval.

1. Load runs with `tau2_results.load_runs`. Report simulations, infra errors and termination reasons for
   each condition.
2. Report pass^1, pass^2 and pass^3 (pass^2 for RQ2) for each condition (`metrics.pass_hat_k`, the
   unbiased estimator of Yao et al. 2024) with task-cluster bootstrap CIs (`metrics.cluster_bootstrap_ci`).
3. **H1a/H1b:** `variance.decompose_variance(valid, sim_col="user_llm")`. Report all four raw
   components, the truncated and untruncated shares and the mean success rate `p_bar`. The `simulator`
   component is reported but **not interpreted**, because its CI under-covers with S = 2. Also report
   `cell_flip_rate`, `within_cell_disagreement` and `between_simulator_disagreement`.
4. **H2/H2b/H2e:** `metrics.paired_bootstrap_diff` on stripped task ids. Report each estimate, its 95% CI
   and the Holm-adjusted conclusion across the three. Sensitivity checks (not confirmatory): (a) the
   exact McNemar test on per-task majority verdicts (`metrics.mcnemar_exact`); (b) the same contrasts for
   pass^2.
5. **Noise floor:** `variance.noise_floor` on the `en_pack` arm (`sim_col=None, n_eval_tasks=12,
   trials_per_run=2`), and on RQ1's gpt-oss-120b cells for the 29 tasks.
6. **H2d:** `variance.compare_decompositions(en, hi, design="crossed")` with a single simulator, which
   gives task and residual only.
7. **H2f:** `analyze.py --fidelity` per arm, split by passing and failing simulations.
8. **Failure analysis (exploratory):** every failed simulation is labelled `AGENT_ERROR` /
   `SIMULATOR_ERROR` / `SHARED` / `TASK_OR_GRADER_ISSUE` by two independent LLM judges with different
   instructions (root-cause and simulator-fidelity lenses) plus a tiebreak judge on disagreement, as in
   `results/audit/`. Raw agreement and Cohen's kappa are reported. A human-labelled sample of at least
   20 cases is used to estimate judge accuracy before these labels support any claim.

## 8. Missing data and exclusions

- Infra errors are re-run with the same command (`--auto-resume` retries them), up to **3** extra
  attempts per cell.
- If a cell is still incomplete after that, the **whole task** is dropped from every condition in
  that analysis (never single runs). Dropped tasks are listed. If more than 3 tasks of RQ1, or more
  than 1 task of RQ2, are dropped, this is reported as a deviation.
- Infra-error rates are reported for each condition **before** re-runs (H2c), because failures that
  depend on the language are a finding.
- No simulation is excluded for any other reason, such as a transcript that "looks broken" or a long
  wall-clock duration. Such cases are labelled in step 8, not removed.

## 9. Pilots and smoke tests (not confirmatory)

- `pilot1`: retail train tasks 0-4 x 3 trials, English, on `main`. Used for plumbing, token
  measurement and timing.
- `smoke_hi_romanized_qwen38`: train task `0_hi`, 1 trial, romanized Hindi, qwen3.8-27b simulator, on
  the branch (2026-10-12). Used to check the flags, the token cost and the Windows patch.
- No other Hindi data exist before this freeze. Pilot and smoke data are never pooled with RQ1 or RQ2
  data; their run names differ, so tau2 cannot resume one into the other.

## 10. Stopping rules

- Each condition runs until every cell of the design has its planned valid repeats, or until the
  missing-data rule in section 8 applies. No condition is stopped early because of its interim results.
- RQ2 runs all 3 arms of the same task chunk on the same day, so that day-to-day changes in the hosted
  simulator do not line up with the language contrast.
- The H2 contrasts are **not computed** until all three RQ2 arms are complete. `analyze.py` may be run
  on single arms during collection (to monitor infra errors, cost and fidelity), but never on hi and en
  together.

## 11. What would change the conclusions

- If `p_bar` < 0.1 or > 0.9 in an arm, components are floor- or ceiling-limited. Shares are then
  reported but flagged as uninformative.
- If the infra-error rate differs between hi and en by more than 10 points, H2 is reported together
  with a worst-case bound that counts the extra Hindi infra errors as failures.
- If the romanized arm's customer turns are mostly Devanagari (fidelity script-leakage share > 50%),
  H2 and H2e are reported with that caveat, because the arm did not deliver its intended input style.

## 12. Deviations log

Entries dated before 2026-10-20 are changes made while this document was an unfrozen draft and RQ1
data were already being collected. They are listed so that RQ1 can be read with them in mind.

| Date | Section | Change | Reason |
|---|---|---|---|
| 2026-10-11 | 5 | RQ1 runs on `main` (`4ce7c039`), not on the branch as the draft said | RQ1 started before the branch was set up; `main` and the branch have byte-identical retail tasks. RQ2's English arm is `en_pack` on the branch instead of a shared RQ1 cell |
| 2026-10-11 | 5 | llama-server `--load-mode none` added before the first RQ1 simulation | Memory-mapped weights used ~2.8 GB host RAM; weights already sit fully on the GPU, so no numerical effect is expected |
| 2026-10-12 | 5 | llama-server `--cache-ram 512` added at 20:23 IST; RQ1 simulations before that ran with the default 8192 MiB host prompt cache | The host prompt cache grew the server to 5.9 GB RAM and risked low-memory kills. Prompt-cache restores can change floating-point results slightly, so the RQ1 residual component may differ before/after; a sensitivity analysis compares the two periods |
| 2026-10-12 | 5 | Simulator `llm_args` gained `num_retries 8` and exponential backoff; the RQ1 run names changed and the earlier qwen3.8 run (1 infra-error simulation) is not used | Per-minute rate limits killed whole simulations under litellm's instant retries; retries do not change conversation content |
| 2026-10-19 | 3 | One RQ1 simulation (qwen3.8-27b, task 42, trial 0) stalled ~24 h (laptop sleep or hung request) and then completed normally; kept | Section 3: duration is not an outcome |
| 2026-10-20 | 5 | litellm `REQUEST_TIMEOUT=300` added for all later runs | Bounds a hung request; a failed request is retried and does not change graded outcomes |
| 2026-10-20 | 2, 4, 6, 9 | RQ2 reduced to Option A (12 tasks x 3 arms x 2 repeats) and H2e (style contrast) added, before any RQ2 data | Free-tier budget: Hindi simulations cost ~3.5x English; decided by the author on 2026-10-20 |
| 2026-10-26 | 5, 8 | The first RQ2 cell (`en_pack`, task `5_en`, trials 0 and 1, frozen settings; run `rq2a_..._en-pack_..._ca8f1b3`) produced no conversation: in both simulations the first customer message already held the whole call and ended it. The run was stopped before the Hindi arms. These 2 simulations are not RQ2 data | A simulator error caused by the branch's persona block (diagnosis in `docs/RESULTS_LOG.md`, 2026-10-26). Excluded because no conversation took place, not because of the outcome; both had reward 0, which was visible |
| 2026-10-26 | 5, 9 | A first fix, simulator `reasoning_effort: "low"`, was tried in pilot `rq2pilot` (task 53 x 1 trial x 3 arms) and failed its pass criteria (fixed in advance): `en_pack` merged turns at customer turn 2 and `hi_romanized` ended the call at turn 2. The fix was withdrawn; `configs/rq2_pilot_low_effort.json` is kept only as the record | An ablation on the failing turn showed that the persona block, not the reasoning effort, causes the error (`docs/RESULTS_LOG.md`) |
| 2026-10-26 | 8 | New fidelity screens `merged_turns` and `first_turn_stop` (`whose_noise.fidelity`). Applied to RQ1: 0 first-turn stops in 174 simulations; 1 merged message ("yes.yes.", gpt-oss-120b task 102 trial 0, no extra content) | Detect the error in every arm |
| 2026-10-26 | 5, 6, 8, 9, 13 | RQ2 is amended by **A1** (section 13): language-only personas in all arms, everything else as frozen | Decided by the author on 2026-10-26, before any RQ2 data |
| 2026-10-29 | 5, 9, 13 | Pilot `rq2pilot2` (language-only personas in all arms) failed in its English arm: `en_pack` task 53 merged turns at customer turn 3; the 4 Hindi simulations were clean. A1 revised: the English arm becomes `en_plain` (base `retail` task set, tau2's standard English user prompt, no persona); the Hindi arms keep the language-only personas; new English-only pilot `rq2pilot3` | Decided by the author on 2026-10-29, before any RQ2 data. The plain English prompt had 0 merged turns in 87 gpt-oss-120b RQ1 simulations |
| 2026-10-29 | 13 | Pilot `rq2pilot3` (`en_plain`, 6 tasks) passed the merged-turn and first-turn criteria (0 of 6) but not criterion 3: in 2 of 6 (tasks 53, 65) the customer agreed to the pending write and sent `###STOP###` in the same message. The author proceeds with A1 as final and adds `premature_stop` to its reporting rules (item 5) | This is the known gpt-oss-120b behaviour of RQ1 (11 of 87 English simulations on `main`, same prompt), not the branch error the pilots were for; criterion 3 was written to catch the branch's early ends (e.g. stopping in the middle of authentication) and was too broad. Decided by the author on 2026-10-29, before any RQ2 data |
| 2026-10-30 | 1, 14 | RQ3 added (amendment A2, section 14): the effect of tau2-bench PR #702's text-scaffold completion rules, 348 simulations on tau2 2.0. RQ3 is collected before RQ2; RQ2's design is unchanged | Decided by the author on 2026-10-30, before any RQ2 or RQ3 data. The PR's author accepted the offer to run this two-simulator test (tau2-bench #182, #702) |
| 2026-10-31 | 14 | **Erratum** to section 14's setup checks. The statement that the 2.0 `base` prompt differs from RQ1's only by one address-order line and an empty "## Persona Guidelines" heading is wrong: it came from an offline render through `UserSimulator` that skips the runtime persona. The prompt tau2 2.0 actually sends (captured with `--verbose-logs`, task 9, both versions) also carries the English pack's default caller persona (gender line plus five attitude clauses from `data/tau2/multilingual/en/pack.yaml`; 2.0 sets `DEFAULT_LANGUAGE = "en"`). The `base` and `fix` requests still differ by exactly the PR's two lines (the persona is identical), so the RQ3 contrast is unaffected | Found on RQ3 day 1, when gpt-oss-120b merged turns in 5 of 12 simulations (both versions) and sent `###STOP###` in its first message in 2 of 12; qwen3.8-27b 0 of 12. Replaying the first turn of task 9: broken in 2 of 4 calls with the persona, 0 of 3 without it (as on the multilingual branch, section 13) |
| 2026-10-31 | 14 | RQ3 continues as frozen, on stock 2.0 with its default persona. Added (exploratory): H3a-H3c repeated without the simulations flagged by `merged_turns` or `first_turn_stop` | Decided by the author on 2026-10-31 after day 1 (24 of 348 simulations). Stock 2.0 is how the PR would ship; the persona problem is reported to the maintainers separately |
| 2026-11-07 | 5, 14 | **Platform change during RQ3.** After RQ3 day 1 (chunk 1/15, tasks 5 and 9, 24 of 348 simulations, run on Windows on 2026-10-31) the laptop (same RTX 3050 6 GB) moved from Windows to CachyOS Linux. From chunk 2 on, the agent runs on llama.cpp release b11552's official Linux build `llama-b11552-bin-ubuntu-cuda-12.8-x64` (with its CUDA 12.8 runtime libraries) instead of the Windows CUDA 12.4 build. Release, flags, model file (sha256 `3605803b...`; the unsloth repo is unchanged since 2025-08-20, the Windows copy's hash was not recorded), GPU and serving setup (4 slots, unified KV, prompt cache) are unchanged; OS and NVIDIA driver (615.78.08) differ. The tau2 checkouts were rebuilt at the same commits (`7aad81c`, `2fb1ca5`; `fix` is now a separate clone instead of a worktree; `uv.lock` unchanged) with `core.autocrlf=true`, so files have CRLF line endings as on Windows and the language-artifact hashes tau2 records match day 1 (with LF they did not, and tau2 refuses to resume). The configs' Windows `tau2_dir` is overridden with `run_grid.py --tau2-dir`, which is not part of run names. Day 1 is kept. Details: `docs/SETUP_LINUX.md`, `docs/RESULTS_LOG.md` (2026-11-07) | The Windows install was retired (about 2026-11-02); no RQ3 simulation ran between 2026-10-31 and 2026-11-07. Both versions still run on the same machine on the same day, so the version contrast (H3a, H3b) is unaffected; platform is confounded with task chunk (chunk 1 Windows, chunks 2-15 Linux) and calendar time, which matters only for descriptive comparisons across tasks. A Linux smoke test (train task 0, 4 simulations, not pooled) and a resume test on a copy of the Windows smoke run passed. Decided by the author on 2026-11-07, before any Linux RQ3 data |
| 2026-11-07 | 5, 10, 13 | **RQ2 on Linux, scheduled after RQ3.** No RQ2 data exist. RQ2 runs on the Linux setup of the row above (llama.cpp b11552 Linux CUDA 12.8 build, same flags, model and GPU). The branch checkout is rebuilt at `8ff48b8` with `core.autocrlf=true` and both whose-noise patches applied as uncommitted changes, as on Windows; the two patched files are byte-identical to the Windows copies (the run-lock patch keeps `fcntl` on POSIX, so it changes nothing on Linux). `tau2-bench` (the base-task reference) is at `4ce7c03`. `configs/rq2_option_a.json`: `tau2_dir` and `reference_tau2_dir` changed from Windows paths to relative ones; they are not part of run names, and run_grid's dry run passes all its checks and gives the pilots' cell hashes (`en_plain` `c1a8dad`, `hi_romanized` `c9f6a09`, `hi_code_mixed` `c0da38e`). RQ2 starts automatically once all 29 RQ3 tasks are complete and 24 h after RQ3's last run ended (`scripts/study_day.sh`, systemd user timer): one task per day, all three arms in one grid on the same day (section 10); everything else as frozen | The Windows install was retired (row above). RQ2 and RQ3 share gpt-oss-120b's daily Groq quota, so RQ2 follows RQ3 (as decided on 2026-10-30). Decided by the author on 2026-11-07, before any RQ2 data |
| 2026-11-07 | 14 | **Who reads the flagged stops.** Section 14 has every simulation flagged by the strict or loose stop screen "read by hand" and classified as in RQ1. The author delegates this reading to an LLM assistant (Claude Code with `claude-opus-5-5`; if the model differs when the reading is done, the one used is recorded in the RESULTS_LOG entry) instead of reading them personally. The assistant reads the blinded sheet of `scripts/analyze_rq3.py --export-blind-sheet` (version hidden, random order, salted ids) and fills `expected_action` / `deciding` with the RQ1 criteria before the key is opened; the author may check the labels on the blinded sheet before the key is opened. **Prior exposure, disclosed:** during setup and the daily checks of days 1-2 the assistant saw run_grid's per-cell success counts of day 1 and the merged-turn customer messages of days 1-2 with their version (also quoted in `docs/RESULTS_LOG.md`); one of them (base, task 17, trial 2) agrees and stops in the same message and may be on the sheet. Any sheet item the reader recognises is marked "seen with version" in the notes column. From day 3 on, merged-turn messages are read without version or trial (`scripts/rq3_daily_check.py --flags`) | Decided by the author on 2026-11-07, before any flagged stop was classified and before any RQ3 outcome was analysed |
| 2026-11-07 | 7 (step 8) | **RQ1 failure analysis rerun under one rebuilt protocol.** The first audits in `results/audit/` (33 of RQ1's 98 failed simulations, 2026-10-12 and 2026-10-20) saved their outputs but not their judge prompts (only 400-character previews), so "as in `results/audit/`" cannot be repeated exactly. All 98 failures are judged again under new prompts saved in full in `scripts/step8_judges.workflow.js`: judge A (root-cause lens) and judge B (simulator-fidelity lens), one LLM agent per case and lens (`claude-opus-5-5`, the model of the first audits), the first audits' output fields and the four labels of this section, and a tiebreak judge only when A and B disagree. Judges read only the case file and the retail policy. The case file (`results/audit/rq1_step8/cases.json`, `scripts/build_step8_cases.py`) reproduces the first audits' 33 case records exactly, except that tool results are kept in full (the first audits cut them at 1200 characters). The first audits' labels are a comparison only, never pooled. Human check: 20 cases, 10 per simulator, drawn with seed 20261107 (`human_sheet.md`), labelled by the author on a sheet without any judge label, before opening any judge output; `UNCLEAR` is allowed and reported separately. 6 of the 20 were among the first audits, whose summaries the author saw in October. Until the human labels are in, only completion, raw agreement and Cohen's kappa (A vs B) are reported, no label counts | Decided by the author on 2026-11-07 ("all 98"), before the main judge run; a 2-case pilot outside the human sample checked the prompts first. Mixing labels from two prompt sets would make agreement and kappa uninterpretable |
| 2026-12-07 | 14 | **RQ3 blocking and schedule as run** (recorded after collection). (1) The systemd timer was disabled on 2026-11-09; after that every study day was started by hand. The runner's 24 h gate was skipped (by backdating `rq3_state/last_attempt`) for chunks 7, 8, 11, 13 and 15 and for the re-runs of chunks 12 and 15. (2) "One chunk per day" was not kept on 2026-11-18 (chunk-6 re-run, chunk 7), 2026-11-19 (chunk-7 re-run, chunk 8), 2026-11-26 (chunk-10 re-run, chunk 11), 2026-11-29 (chunks 12 and 13) and 2026-12-06 (chunk-14 re-run, chunk 15). (3) Same-day blocking of the two versions was broken in six chunks: chunk 4 (3 base × qwen3.8-27b simulations ran 2 days after the rest), chunk 6 (10 fix simulations on 2026-11-16; the other 2 fix and all 12 base on 2026-11-18), chunk 7 (1 fix × qwen3.8-27b simulation the next day), chunk 10 (2 base × qwen3.8-27b simulations 2 days later), chunk 14 (4 base × qwen3.8-27b simulations 2 days later) and chunk 15 (5 base simulations on 2026-12-06; 1 base × qwen3.8-27b and all 6 fix on 2026-12-07). In chunk 12 the base × qwen3.8-27b cell ran about 21 h after the rest, on the same calendar day. The alternation of which version runs first was kept. Every infra error was replaced on extra attempt 1 and no task was dropped (section 8) | Groq's daily limit for qwen3.8-27b, reached in chunks 4, 7, 10 and 14 (the plan budgeted gpt-oss-120b's quota; qwen3.8-27b's 200K was the one that ran out), a laptop shutdown on battery (chunk 6), a reboot during a pause (chunk 12) and a TLS-intercepting network (chunk 15). Each event is described on its day in `docs/RESULTS_LOG.md`. For the simulations listed, day-to-day changes in the hosted simulators can line up with the version contrast, which the blocking was meant to prevent; commits, machine, agent build and flags were the same. Recorded on 2026-12-07 from the day logs, after the analysis had run; no analysis choice depended on it |
| 2026-12-07 | 5, 14 | **NVIDIA driver updates and GPU power state during RQ3** (found after collection). The 2026-11-07 row gives driver 615.78.08. `/var/log/pacman.log` shows system updates that replaced it with 620.70.06 on 2026-11-10 and with 620.73.04 on 2026-11-29 at 00:12 (one minute after chunk 12 started; active from the reboot at 20:55). So chunks 2-4 (2026-11-07 to 11-09) ran on 615.78.08; chunk 4's 3 re-run simulations (2026-11-11), chunks 5-11 and the first three cells of chunk 12 on 620.70.06; chunk 12's base × qwen3.8-27b cell and chunks 13-15 on 620.73.04. The 620.70.06 start is inferred: the boot journal before 2026-12-01 no longer exists, but the agent server ran on the GPU on 2026-11-11, which needs matching kernel-module and userspace versions. llama.cpp release, its CUDA runtime libraries, the model file and the flags did not change. Separately, in 9 of the 21 Linux agent-server sessions the agent generated about 4.5 tokens/s instead of about 42 (`llama_server.log`): chunk 6 and its re-run, chunks 9 and 11, the first run of chunk 12, chunk 15 and its re-run, and the re-runs of chunks 10 and 14. GPU utilisation was 99-100% when it was checked during four of them (chunks 9 and 11, chunk 15 and its re-run), and VRAM use was 4.9 GB when checked (chunk 9), so the model was on the GPU; the cause is not established. (Corrected 2026-12-08: this row first said the GPU appears to stay power-limited after any resume from suspend. RQ2 day 1 ran at full speed after one resume on mains power, so that is wrong as stated. In the two slow sessions whose logs survive, the laptop had woken from sleep on battery since boot; in the fast ones it had not.) No agent request timed out in any session | Unattended rolling-release updates and the laptop's power management; neither was controlled or logged at the time. Within a chunk both versions ran on the same driver, except chunk 4's 3 re-run simulations and chunk 12's last cell. Driver and power state are confounded with task chunk and calendar time, like the platform change of 2026-11-07, which matters only for descriptive comparisons across tasks. GPU speed changes wall-clock time, which is not an outcome (section 3). (Corrected 2026-12-11: not established for an endless agent reply; see the 2026-12-11 row.) Whether a driver update changes the agent's temperature-0 outputs was not tested. Found on 2026-12-07, after the analysis had run |
| 2026-12-07 | 14 | **How the flagged stops were read** (addition to the 2026-11-07 row). The 48 simulations on the blinded sheet were labelled on 2026-12-07 by a fresh subagent of the assistant (`claude-opus-5-5`, confirmed from its transcript), not by the assistant session that ran the daily checks. The subagent was given only the sheet, the empty labels file and the RQ1 criteria, and was told to open nothing else; it marked no item "seen with version". After its first pass it listed labels that rested on guesses about gold arguments or policy. It was then also given the gold actions of the 24 tasks on the sheet (`results/rq3_analysis/blind_reading/gold_actions_given_to_reader.json`) and the retail policy, both byte-identical in `base` and `fix`, and changed 4 labels (3 from yes/likely to yes/yes, 1 from yes/no to no/no) before the key was opened. The author did not check the labels before the key was opened. **Exposure of the main session, disclosed:** on 2026-11-09 it printed per-version customer-turn and token counts for tasks 27 and 32 (qwen3.8-27b cells); on 2026-11-24 it saw one cell's running mean reward (fix × gpt-oss-120b, 55 simulations) in an unfiltered log tail; and on days when every merged-turn flag came from one cell, the daily check's per-cell counts next to the version-hidden flag list gave the version away (the day entries of `docs/RESULTS_LOG.md` pair those quotes with the tables) | The main session's exposure is why a fresh reader was used: it had not seen the daily write-ups, the logs or the key. Showing the reader the gold actions was not in the 2026-11-07 row; RQ1's criterion ("agreed to an expected action?") needs the expected arguments, and the sheet shows only action names with match/missing. The labels feed H3d's hand-read counts only, not H3a-H3c. The analysis script was frozen on 2026-11-07 (`rq3-analysis-v1`) and ran unchanged. Requested by the author on 2026-12-07 ("do the blind labelling and run the analysis"); the reader setup was chosen by the assistant and reported to the author the same day |
| 2026-12-11 | 3, 8 | **tau2's own retry replaces conversations** (found 2026-12-10, after RQ1 and RQ3 were analysed). tau2's `run_with_retry` retries a simulation up to 3 times on any exception and saves only the attempt that completes, so an attempt that fails on the agent's side leaves no `infrastructure_error` and no record in `results.json`. Eight simulations had a first conversation replaced after an agent-side event: RQ1 qwen3.8-27b task 100 (all 3 trials) and gpt-oss-120b task 102 (trial 3); RQ3 fix × qwen3.8-27b task 55 (trial 2) and base × qwen3.8-27b task 74 (trial 3), all because the agent's request exceeded its 16,384-token context; and RQ2 `hi_romanized` task 12, both trials, where the agent's first reply never ended. In trial 1 (2026-12-10) the GPU had dropped to 3.3 tokens/s after the charger was unplugged for 14 s mid-run, and the request was cancelled after 600 s seven times. In trial 2 (2026-12-11, full speed) the reply was cut at the context limit after 11,330 tokens and tau2 went on to the customer's turn, where a DNS failure ended the attempt. So GPU speed changes how such a reply is cut off; whether it changes what is saved is not known. The 2026-12-10 run was stopped by the author with 3 Hindi simulations of task 12 unsaved; they ran on 2026-12-11, so task 12's arms are split over two days (section 10) | Sections 3 and 8 treat every saved simulation as the simulation of its (task, trial) and re-run only `infrastructure_error`; they did not anticipate replacement inside tau2. The replaced conversations are ones the agent was losing, so the rule favours the agent, possibly unequally across simulators and language arms. The confirmatory analyses are unchanged (they follow the frozen rule on the saved simulations). Reported with them as exploratory: a worst-case bound that counts each replaced conversation as a failure. RQ3: no estimate changes. RQ1: qwen3.8-27b pass^1 0.563 -> 0.529 and the simulator contrast -0.253 [-0.425, -0.092] -> -0.218 [-0.379, -0.069]. RQ2: computed when collection ends. From 2026-12-11 the daily check counts such retries and each RQ2 day starts only after a GPU speed probe shows full speed. Details: `docs/RESULTS_LOG.md`, 2026-12-11 |

## 13. Amendment A1: plain English control, language-only Hindi personas (FINAL, tag `prereg-v2`)

> **Status: FINAL (2026-10-29; drafted 2026-10-26).** Binding from the commit tagged
> `prereg-v2`, which the author makes **before the first RQ2 simulation**. No RQ2 data exist when it is written (the 2 excluded simulations of section 12
> contain no conversation; pilots are never RQ2 data). RQ2's hypotheses (H2, H2b, H2e and the rest
> of sections 2, 6, 7, 10, 11) stay confirmatory under prereg-v1 as amended by A1. Section 12's
> rule ("an analysis affected by a deviation is exploratory") applies to changes made after
> `prereg-v2`.

**Why.** On the `tau-multilingual` branch the user-simulator prompt carries the language-pack
persona. Its conditional attitude clauses (example openings, closings, frustration stages) made
gpt-oss-120b at its default effort merge several turns into one message or end the call in its
first message: 6 of 8 first-turn calls broken with `lisa_en_v1`, the English persona of 10 of the 12
RQ2 tasks. Removing the persona block removed the error at the failing turn of the low-effort pilot
(0 of 8, versus 5 of 8 with it); keeping only the language-profile clause gave 1 broken turn in 11
over three test points (versus 7 of 15 with the full block); the full Hindi persona at default
effort was not broken (0 of 6). In pilot `rq2pilot2` (language-only personas in all arms, tasks 53
and 56) the English arm still merged turns once (task 53, customer turn 3: the simulator wrote the
agent's next turn and its own answers into one message), while the 4 Hindi simulations (36 customer
turns) were clean. Left as is, the error would hit the English control much more than the Hindi
arms and bias H2. Full numbers: `docs/RESULTS_LOG.md`, 2026-10-26 and 2026-10-29.

**Change.**

1. **English arm `en_plain` replaces `en_pack`.** `--task-set-name retail` (the domain's base task
   set, ids without a suffix) **without** `--user-persona-id`, on the same branch commit. The branch
   refuses `retail_en` without a persona; the base tasks are the same tasks (`run_grid.py` checks
   that `evaluation_criteria`, `user_scenario` and `initial_state` are identical to `retail_en` and
   `retail_hi`). This gives tau2's standard English user prompt (the `main` prompt plus the branch's
   one-line special-token note): no persona block, no gender line, no language directive.
   That prompt had 0 merged turns in the 87 gpt-oss-120b RQ1 simulations. Everywhere this document
   says `en_pack` for RQ2 (H2, H2b, H2e, sections 6, 7, 10, 11), read `en_plain`.
2. **Language-only personas in the two Hindi arms.** The branch is run with
   `patches/tau2-multilingual-8ff48b8-language-only-personas.patch` applied and
   `TAU2_PERSONA_CLAUSES=first` (`tau2_env` in `configs/rq2_option_a.json`). The persona block then
   keeps the gender-agreement line and pragmatics clause 0, the persona's language profile, and
   drops the other clauses (conditional attitude realizations: openings, closings, refusals,
   frustration, spelling conventions, and the English-tolerance clause). The Hindi localization
   block, the target-language directive, the input-style block and the final reminder are
   unchanged. Clause 0 is: `rishika_hindi_v1` "dense urban Hinglish ... roughly 25-30% English
   insertions"; `imran_hindi_v1` "Urdu-inflected Hindi (Devanagari) with Persian-Arabic
   vocabulary". The switch has no effect on `en_plain`.
3. **Accepted asymmetry.** The Hindi arms carry a language specification (gender line, language
   profile, glossary, target-language directive, input style); the English arm carries none,
   because English is the prompt's own language. Neither side has attitude scripts. H2 therefore
   compares the benchmark's standard English user with a Hindi/Hinglish user defined by language
   alone; the language specification is part of the Hindi condition.
4. **Everything else as frozen:** gpt-oss-120b with the section 5 arguments (default reasoning
   effort), agent, tasks, R = 2, seed, flags, analysis plan, stopping and missing-data rules.
5. **Reporting.** `merged_turns`, `first_turn_stop` and `premature_stop` (strict: the customer
   agrees to a pending write and sends `###STOP###` before it runs) are reported per arm with the
   other fidelity screens. The main analysis keeps every valid simulation (section 8). A
   sensitivity analysis (exploratory) repeats H2 and H2b without the simulations flagged by any of
   the three screens. If the rate of any of these screens differs between a Hindi arm and
   `en_plain` by more than 10 points, H2/H2b are reported with that caveat, as in section 11,
   because the contrast would then partly measure simulator behaviour rather than the agent.
6. **Pilots** (not confirmatory, never pooled with RQ2).
   - `rq2pilot2` (`configs/rq2_pilot_lite.json`, 2026-10-29): tasks 53 and 56 x 1 trial x 3 arms,
     language-only personas in all arms. Failed in `en_pack` (1 merged turn); the Hindi arms passed
     every criterion (no merged turns, no first-turn stop, no early end; `hi_romanized` script-leak
     share 0.04 and 0.06). Its Hindi cells have exactly the final RQ2 settings (same config hash),
     so they count as the Hindi pilot.
   - `rq2pilot3` (`configs/rq2_pilot_en_plain.json`): `en_plain` only, judge-free test tasks 53,
     55, 56, 61, 64, 65 (outside RQ2's 12) x 1 trial, RQ2 settings. **Pass criteria (fixed before
     it runs):** in all 6 simulations, no `merged_turns` and no `first_turn_stop`, and no call ended
     by the customer before the agent has dealt with the request, judged by reading every
     transcript. Rewards are not used for the decision. If it passes, A1 is final and the author
     tags `prereg-v2`; if not, RQ2 does not start and the author decides again.
     **Result (2026-10-29):** 0 of 6 merged turns and 0 of 6 first-turn stops (34 customer
     turns). Criterion 3 failed in 2 of 6 (tasks 53 and 65): the customer agreed to the pending
     write and sent `###STOP###` in the same message, flagged by `premature_stop`. This is the
     known RQ1 behaviour of gpt-oss-120b with this prompt (11 of 87 English simulations on
     `main`), not the branch error; criterion 3 was too broad. The author decided to proceed and
     to measure premature stops per arm (item 5; section 12). A first attempt on 2026-10-29
     stopped at start-up (`retail_en` without a persona is refused), before any simulation.
7. **Budget.** Measured in `rq2pilot2` (simulator tokens per simulation): English 5.7K-7.7K,
   `hi_romanized` 18.1K-19.1K, `hi_code_mixed` 13.5K-65.3K (the high one is a 18-turn loop with a
   stuck agent); `rq2pilot3`: `en_plain` 3.3K-18.3K (mean 7.2K). The per-arm estimates in the
   config (13K / 42K / 42K) stay as conservative planning values; one task per day (all three
   arms, 2 trials) remains the schedule.

## 14. Amendment A2: RQ3, the text-scaffold completion rules (tau2-bench PR #702) (FINAL, tag `prereg-v3`)

> **Status: FINAL (2026-10-30).** Binding from the commit tagged `prereg-v3`, which the author
> makes after the smoke test below and **before the first RQ3 simulation**. RQ3 is collected
> before RQ2 (decided by the author on 2026-10-30; RQ2's design and `prereg-v2` are unchanged).

**Question (RQ3).** tau2-bench PR #702 (by m4xkushnir; a port of PR #297 to the 2.0 layout) adds two
lines to the text user-simulator scaffolds (`_TEXT_PLAIN`, `_TEXT_TOOLS` in
`src/tau2/user/guidelines.py`): "Do not end the conversation prematurely. Agreeing to an action is
not the same as the action being completed ..." and "Before ending the conversation, verify that ALL
items in your scenario instructions have been addressed ...". With the agent fixed, does this change
(a) reduce gpt-oss-120b's premature stops, and (b) shrink the pass^1 gap between the two user
simulators that RQ1 found?

**Design.** 2 versions x 2 simulators x 29 tasks x 3 trials = **348 simulations**, fixed in advance.

| Setting | Value |
|---|---|
| `base` version | tau2-bench `main` at the parent of the PR commit (`7aad81c`), checkout `tau2-bench-v2-base` |
| `fix` version | PR #702 head `2fb1ca5`, checkout `tau2-bench-v2-fix` (git worktree of the same clone). `git diff base fix` = the PR's 7 files only |
| Agent | as section 5 (Qwen3-4B-Instruct-2507 Q4_K_M, llama.cpp b11552, same flags, temperature 0) |
| Simulators | `groq/openai/gpt-oss-120b` and `groq/qwen/qwen3.8-27b`, section 5 arguments (temperature 0, `num_retries 8`, exponential backoff, default reasoning effort) |
| Tasks | the 29 judge-free retail test tasks of section 4 (on 2.0: same ids, and identical `evaluation_criteria`, `user_scenario`, `initial_state`; checked 2026-10-30) |
| Trials, seed, concurrency | R = 3, seed 300, `--max-concurrency 1` |
| Configs | `configs/rq3_pr702_base.json`, `configs/rq3_pr702_fix.json` (identical except `tau2_dir` and `experiment`) |
| Blocking and schedule | `--task-chunk k/15` (2 tasks per chunk, the last one 1), one chunk per day: about 12 gpt-oss-120b simulations (~142K tokens) fit the 200K daily quota. Each day the same chunk runs in **both** versions and with both simulators, so day-to-day changes in the hosted simulators cannot line up with the version contrast; the version that runs first alternates (base first on odd `k`, fix first on even `k`). If the PR head changes later, RQ3 stays pinned to `2fb1ca5` |

**Outcome and screens.** `y` as section 3 (tau2's own `is_successful`). Fidelity screens from
`whose_noise.fidelity` at the commit tagged `prereg-v3`: `premature_stop` (strict),
`stop_after_unexecuted_confirmation` (loose), `merged_turns`, `first_turn_stop`. Every simulation
flagged by the strict or loose stop screen is read by hand and classified as in RQ1 (agreed to an
expected action? was the early stop the deciding failure?).

| ID | Type | Estimand | Prediction | Decision rule |
|---|---|---|---|---|
| H3a | confirmatory | `D_stop = rate_fix - rate_base` of the strict `premature_stop` screen, gpt-oss-120b | < 0 | Paired task-cluster bootstrap 95% CI (B = 10,000, seed 20261011) entirely below 0 |
| H3b | confirmatory | `DiD = gap_base - gap_fix`, where `gap = pass^1(qwen3.8) - pass^1(gpt-oss)` within a version | > 0 (the simulator gap shrinks) | Paired task-cluster bootstrap 95% CI lower bound > 0 |
| H3c | secondary | `pass^1(fix) - pass^1(base)` per simulator; pass^k (k = 1, 2, 3) per cell | none | Paired task-cluster bootstrap 95% CI |
| H3d | secondary | Strict and loose stop rates, `merged_turns`, `first_turn_stop`, customer turns, `max_steps` terminations, infra errors, per cell | none | Descriptive, Wilson CIs; hand-read counts |
| H3e | exploratory | Design A variance components (section 7) within each version; is the `task_x_simulator` component smaller with the fix? | none | 95% CI of the difference |

Power (illustrative): RQ1 had 11/87 strict premature stops with gpt-oss on `main`; if the fix brings
this near 0, H3a is well powered. H3b is a difference of differences on 29 tasks and is weakly
powered; a null is reported as "not detected at this sample size". Missing data, re-runs and
exclusions follow section 8 (infra errors re-run up to 3 extra attempts; a task still incomplete is
dropped from every cell). Results are reported on PR #702 whatever their direction.

**Smoke test (not confirmatory, never pooled).** One judge-free retail **train** task x 1 trial x 2
versions x 2 simulators (4 simulations), run before the freeze, only to check the 2.0 install, the
runner and the results loader. Its outcomes are not used.

**Setup checks (2026-10-30, before the freeze).**

- Smoke test (`configs/rq3_smoke_{base,fix}.json`, train task 0): 4 simulations, 0 infra errors; the
  results load with `whose_noise.tau2_results` and the fidelity screens run.
- Every 2.0 results file records the commit in `info.git_commit` (`7aad81c...` and `2fb1ca5...`),
  which is how a run's version is identified. `guideline_template_version` records
  `language-guidelines-v4` in both versions (the gap noted in the PR description and by its review
  bot), so that field is not used.
- The text user-simulator system prompt, rendered offline through `tau2.user.user_simulator.UserSimulator`
  in each checkout (retail task 18), differs between `base` and `fix` by exactly the PR's two lines.
- The 2.0 `base` prompt is **not** RQ1's prompt: against `4ce7c03` it adds one line ("preserve the
  order of their components exactly as given" for addresses and other multi-part values) and an empty
  "## Persona Guidelines" heading. RQ1's numbers are therefore context only; the RQ3 baseline is
  `base`. A comparison of RQ1 with RQ3 `base` (same tasks, agent and simulators, different tau2
  version) is exploratory.


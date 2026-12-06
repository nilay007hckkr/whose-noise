# RQ3 analysis: tau2-bench PR #702 with two user simulators

**CONFIRMATORY**

Analysis 2026-12-07T01:56:13.887495+05:30; B = 10000, seed 20261011; pre-registration `prereg-v3` (652b76561d0ec183691cd2ff911f799d167938b3).

## Inputs

| Cell | Run | tau2 commit | sha256 |
|---|---|---|---|
| base/gpt-oss-120b | rq3base_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638 | 7aad81c | 6c22d67ab614899c |
| base/qwen3.8-27b | rq3base_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908 | 7aad81c | 2ddc3c2bf256ed19 |
| fix/gpt-oss-120b | rq3fix_qwen4b_gptoss120b_test-nonl_t3_s300_ce7e638 | 2fb1ca5 | 53ede46e96665713 |
| fix/qwen3.8-27b | rq3fix_qwen4b_qwen3.8-27b_test-nonl_t3_s300_cd30908 | 2fb1ca5 | e91b5be5e558af2f |

## Section 8: data

Mode **final**: 29 of 29 tasks analysed; dropped (none); pending (none); awaiting re-run (none).

## Confirmatory: H3a, H3b; secondary: H3c

| Hypothesis | Estimate [95% CI] | Tasks | Rule | Verdict |
|---|---|---|---|---|
| H3a D_stop (fix - base) | -0.1264 [-0.2529, 0.0000] | 29 | 95% CI entirely below 0 | **NOT SUPPORTED** |
| H3b DiD (gap_base - gap_fix) | -0.0230 [-0.1954, 0.1609] | 29 | lower bound of the 95% CI > 0 | **NOT SUPPORTED** |

Strict premature-stop rate, gpt-oss-120b: base 0.322, fix 0.195. Gap pass^1(qwen3.8) - pass^1(gpt-oss): base 0.253, fix 0.276.

| H3c: pass^1 fix - base | base | fix | Difference [95% CI] | Tasks |
|---|---|---|---|---|
| gpt-oss-120b | 0.172 | 0.253 | 0.080 [0.000, 0.172] | 29 |
| qwen3.8-27b | 0.425 | 0.529 | 0.103 [-0.034, 0.241] | 29 |

H3b is weakly powered: a null is reported as not detected at this sample size.

pass^k per cell (task-cluster bootstrap):

| Cell | pass^1 | pass^2 | pass^3 |
|---|---|---|---|
| base/gpt-oss-120b | 0.172 [0.069, 0.287] | 0.092 [0.011, 0.195] | 0.069 [0.000, 0.172] |
| base/qwen3.8-27b | 0.425 [0.253, 0.598] | 0.391 [0.218, 0.563] | 0.379 [0.207, 0.552] |
| fix/gpt-oss-120b | 0.253 [0.126, 0.402] | 0.184 [0.069, 0.322] | 0.138 [0.034, 0.276] |
| fix/qwen3.8-27b | 0.529 [0.379, 0.678] | 0.414 [0.253, 0.575] | 0.345 [0.172, 0.517] |

## H3d: screens per cell (Wilson 95% CI)

| Cell | valid | strict stop | loose stop | merged turns | first-turn stop | max_steps | customer turns (mean) | infra errors |
|---|---|---|---|---|---|---|---|---|
| base/gpt-oss-120b | 87 | 28 (0.233-0.426) | 30 (0.253-0.449) | 16 (0.116-0.278) | 4 (0.018-0.112) | 0 (0.000-0.042) | 5.2 | 0/87 |
| base/qwen3.8-27b | 87 | 0 (0.000-0.042) | 0 (0.000-0.042) | 0 (0.000-0.042) | 0 (0.000-0.042) | 0 (0.000-0.042) | 7.9 | 0/87 |
| fix/gpt-oss-120b | 87 | 17 (0.126-0.291) | 18 (0.135-0.304) | 20 (0.154-0.329) | 3 (0.012-0.097) | 0 (0.000-0.042) | 5.9 | 0/87 |
| fix/qwen3.8-27b | 87 | 0 (0.000-0.042) | 0 (0.000-0.042) | 0 (0.000-0.042) | 0 (0.000-0.042) | 0 (0.000-0.042) | 8.6 | 0/87 |

Infra errors are those left in the files after re-runs (tau2 --auto-resume deletes the ones it re-runs).

Hand-read flagged stops (blind to version):

| Cell | flagged | labelled | on an expected action | stop deciding | stop likely deciding |
|---|---|---|---|---|---|
| base/gpt-oss-120b | 30 | 30 | 12 | 5 | 4 |
| base/qwen3.8-27b | 0 | 0 | 0 | 0 | 0 |
| fix/gpt-oss-120b | 18 | 18 | 10 | 5 | 3 |
| fix/qwen3.8-27b | 0 | 0 | 0 | 0 | 0 |

Unlabelled: none. Key matches the current flags: True.

## H3e (exploratory): Design A components within each version

| Component | base [95% CI] | fix [95% CI] |
|---|---|---|
| task | 0.0828 [0.0287, 0.1325] | 0.0599 [-0.0003, 0.1180] |
| simulator | 0.0293 [0.0053, 0.0773] | 0.0345 [0.0030, 0.0915] |
| task_x_simulator | 0.0588 [0.0208, 0.0915] | 0.0728 [0.0197, 0.1234] |
| residual | 0.0575 [0.0287, 0.0920] | 0.0920 [0.0517, 0.1322] |

| Statistic | fix - base [95% CI] |
|---|---|
| task | -0.0229 [-0.0647, 0.0233] |
| simulator | 0.0052 [-0.0411, 0.0561] |
| task_x_simulator | 0.0140 [-0.0386, 0.0670] |
| residual | 0.0345 [-0.0057, 0.0805] |
| share_task | -0.1312 [-0.3288, 0.0761] |
| share_simulator | 0.0048 [-0.1606, 0.1763] |
| share_task_x_simulator | 0.0232 [-0.1966, 0.2411] |
| share_residual | 0.1032 [-0.0660, 0.2773] |
| flip_rate | 0.1034 [-0.0172, 0.2414] |
| within_cell_disagreement | 0.0690 [-0.0115, 0.1609] |
| between_simulator_disagreement | 0.1073 [-0.0345, 0.2452] |
| excess_between_disagreement | 0.0383 [-0.0920, 0.1686] |
| p_bar | 0.0920 [0.0172, 0.1611] |

The simulator component is not interpreted (S = 2, section 7).

## Exploratory (deviation 2026-10-31): without merged-turn / first-turn-stop simulations

Excluded per cell: base/gpt-oss-120b 16, base/qwen3.8-27b 0, fix/gpt-oss-120b 20, fix/qwen3.8-27b 0

| Hypothesis | Estimate [95% CI] | Tasks | Rule | Verdict |
|---|---|---|---|---|
| H3a D_stop (fix - base) | -0.1548 [-0.2917, -0.0119] | 28 | 95% CI entirely below 0 | **SUPPORTED** |
| H3b DiD (gap_base - gap_fix) | -0.0536 [-0.2262, 0.1310] | 28 | lower bound of the 95% CI > 0 | **NOT SUPPORTED** |

Strict premature-stop rate, gpt-oss-120b: base 0.298, fix 0.138. Gap pass^1(qwen3.8) - pass^1(gpt-oss): base 0.208, fix 0.262.

| H3c: pass^1 fix - base | base | fix | Difference [95% CI] | Tasks |
|---|---|---|---|---|
| gpt-oss-120b | 0.196 | 0.264 | 0.077 [-0.036, 0.185] | 28 |
| qwen3.8-27b | 0.425 | 0.529 | 0.103 [-0.034, 0.241] | 29 |

## Code

- `scripts/analyze_rq3.py` 3d03fba2f376c67f
- `scripts/analyze_rq1.py` 7e7607e9ded5e509
- `src/whose_noise/metrics.py` afecb81c70a6fe3a
- `src/whose_noise/variance.py` 837390b6413166f2
- `src/whose_noise/tau2_results.py` 0d739004fa8f181b
- `src/whose_noise/fidelity.py` 6fc9f26878429f16

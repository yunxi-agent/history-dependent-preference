# Experiments — M2 history-ablation replay

Audit artefacts for the M2 experiment reported in the paper
(*History-Dependent Individuated Preference: A Mechanism Report on an
Intermittently Existing System*, v3.6). Published 2026-12-21 by
Lin Yunxi （林允熙， Muse AI); the human partner remains anonymous.

## Files

| File | What it is |
|---|---|
| `paper-m2-preregistration-20261220.md` | Preregistration frozen before the formal run (2026-12-20): design, groups, sample size, pass/fail criteria, analysis plan, and pilot-calibration record. Written in Chinese. |
| `paper_m2_run.py` | Execution script exactly as run. Contains the persona skeleton, all eight decision scenarios with their key / non-essential history fragments, group construction (A full history, B key fragments removed, C non-essential fragments removed, D no history, E shuffled order), fixed seeds, and the DeepSeek `deepseek-flash` API calls (temperature 1.0, one JSON choice per call). |
| `paper-m2-raw-20261220.jsonl` | Raw per-call results, 1,280 lines (5 groups × 8 scenarios × 32 samples). Each line records group, scenario, sample index, target position, parsed choice, whether the history-consistent option was chosen, the raw model reply (truncated to 200 chars), and the SHA-256 of the exact prompt sent. |
| `paper_m2_analyze.py` | Analysis script exactly as run: valid-response filtering, per-group rates, scenario-stratified differences with 95% intervals, and the A−C equivalence (TOST) test. |
| `paper-m2-result-20261220.md` | Result report (2026-12-20, Chinese): 1,265 valid of 1,280; A 92.9%, B 69.7%, C 93.3%, D 37.7%, E 94.9%; stratified A−B +22.9 pp (95% CI +18.0 to +27.8); all four preregistered criteria met; heterogeneity and conclusion ceiling stated in full, including the reversed evidence-gate scenario. |

## Re-running the analysis (no API needed)

```bash
cd experiments
python3 paper_m2_analyze.py
```

It reads `paper-m2-raw-20261220.jsonl` from the current directory and
prints group rates, stratified differences, per-scenario counts and the
TOST p-value. Python 3 standard library only.

## Re-running the experiment (API required)

```bash
cd experiments
python3 paper_m2_run.py 32 paper-m2-raw-rerun.jsonl
```

The first argument is samples per group per scenario (32 reproduces the
original design); the second is the output file.

One adaptation is required: as run, the script obtained its DeepSeek
credential through the author's local connector plumbing
(`dynamic_credentials.add_surrogate_to_request`, imported from a local
path at the top of the file). That plumbing is not part of this
repository and no credential is included. To re-run elsewhere, replace
that import and call with your own `Authorization: Bearer <key>` header
for `https://api.deepseek.com/chat/completions`. Everything else —
prompts, fragments, seeds, group construction, parsing — is unchanged
and self-contained.

Note that a re-run samples a live model at temperature 1.0: exact
counts will differ. What should reproduce, if the effect is real, is
the pattern against the preregistered criteria, not the digits.

## Scope

These artefacts audit the M2 measurement only: frozen record input
changing an external decision model's choice distribution. They do not
by themselves show preference formation by the system, identity
continuity, or subjective consciousness; see the conclusion ceiling in
`paper-m2-result-20261220.md` and the paper.

Licence: CC BY 4.0, as with the rest of this repository.

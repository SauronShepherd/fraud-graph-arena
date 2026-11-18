# Iteration 02 qualification

Run `python scripts/run_iteration_02_gate.py` from the repository root. The command writes `gate.json` with commit, platform, commands, return codes, durations, and captured output. A missing or hanging mandatory frontend check is not qualified as green.

The historical-branch review and its failures, corrections, evidence, and lessons are recorded in [FGA02_CROSS_ARTICLE_REVIEW.md](FGA02_CROSS_ARTICLE_REVIEW.md). The final gate is intentionally not fully qualified because the external approved-artwork requirement remains unsatisfied; the executable checks are green.

# Audio/radio continuation audit — 2026-12-07

## Scope and baseline

The requested work is limited to the audio catalogue, generated radio/tag assets, the browser radio, the FGA Radio Lab and the related documentation/article. The current worktree is `main` and has substantial pre-existing changes outside this scope. Those changes remain unstaged and are not part of the task commits: README/API/backend/economy/Genie work, unrelated E2E changes, regenerated case PNGs and YAML packages, existing board/Genie work, and the pre-existing article/assets renumbering worktrees.

The earlier continuation state recorded 8 Python radio/media tests, 6 adaptive-radio Vitest tests and a passing frontend typecheck. On this resumed state, the first targeted Python run was executed before the pressure rewrite: 11 passed and 1 failed because the old assertion expected the 60 radio files to be the entire audio directory even though the five named special assets now correctly sit beside them. That test is being corrected to distinguish the radio pool from special assets. No result is considered final until the corrected suite and final build are rerun.

## Findings

1. The authoritative round state already exposes `credits_remaining` and `time_remaining_seconds`. The round domain starts with the case package's `initial_credits` and `DEFAULT_TIME_REMAINING_SECONDS = 20 * 60`. The frontend previously kept local current values in `BoardPage` for command costs; the radio did not receive them. The scoped fix exposes `coins_start` and `time_start_seconds` in the workspace projection and passes current/start values to `BoardRadio`.
2. The board contained a small station control backed by a hard-coded five-file queue. The scoped fix replaces that queue with the real catalogue/graph selector and keeps `AudioManager` responsible for mute, reduced sensory mode, autoplay and fallback. Audio-volume preferences remain valid sensory preferences; station changes now provide a bounded in-memory song-preference signal for the current case, with no radio persistence.
3. There is no Databricks bundle or `app.yaml` in this repository. The deployable application is the Vite frontend plus FastAPI runtime described in `README.md`; the release manifests and qualification scripts are the repository's deployment boundary. The tagger is under `tools/audio_tagger/`, has its own requirements file and emits only checked-in generated assets. A hygiene test/report will verify that the runtime package does not import or package `tools/`, model weights or its dependencies.
4. The local authoring environment is Python 3.13 with PyYAML, NumPy and imageio-ffmpeg available; MP3 decoding uses the imageio-ffmpeg executable on Windows. The game/browser does not decode audio for analysis.
5. The current radio article is FGA 16 (`articles/src/content/articles/fga/16-panel-by-panel.md`), already the editorial slot for the audio work. It is being rewritten in place so the existing numbering and URL remain stable. The standalone lab is generated at `/interactive/fga-radio-lab.html` in the article site and the web public tree.

## Design decision

The previous preference/skips/bandit selector was replaced by a bounded policy:
objective pressure supplies the musical target, while an ephemeral station-change
count supplies the only personal signal. Pressure is:

```text
max(1 - coins_left / coins_start,
    1 - time_left / time_start)
```

The selector maps pressure to a declared tempo/energy/tension target, chooses among graph neighbours using target fit, graph affinity, novelty, role weight and exploration, and samples a temperature-scaled softmax. It persists no radio state. A station button is a plain advance; only the audio `ended` callback advances automatically.

## Worktree safety

No temporary worktree was created for this task. The only active worktree is the user's existing checkout on `main`; it will not be deleted. External article/assets changes will be staged only by explicit path if they are part of this task, never by a broad `git add .`.

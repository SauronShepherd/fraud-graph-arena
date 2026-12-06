# FGA-16 Panel by Panel implementation log

## Scope

This iteration adds the timed comic layer that was missing from the FGA-15 narrative contract. Every published case package receives a declarative FGA-16 YAML script for its opening and closing scenes. The browser renders one panel at a time, places speech bubbles from percentages and origins, types the words, optionally speaks English through the browser voice API and loops optional noir music after user activation.

## Decisions

- YAML is authoring truth; the existing FGA-15 JSON narrative manifest remains the compatibility fallback.
- The schema is `fga16-comic-v1` and rejects missing images, empty dialogue, invalid geometry and incomplete voice/typewriter settings.
- Quiet background art is copied to stable `fga16/<path>_<OPEN|CLOSE>_<case>_<panel>.png` names. Composite legacy sheets remain editorial references and are not layered under live bubbles.
- Closing scripts keep `EXCELLENT`, `PARTIAL` and `FAILED` variants.
- Music and SpeechSynthesis are optional and user-triggered. The transcript remains complete when audio or motion is unavailable.
- The repository prefers the YAML timeline whenever a package has one, preventing the legacy registry from returning a composite sheet plus the new panels.

## Coverage

- 14 published case packages.
- 14 YAML scripts.
- 181 stable panel assets.
- Opening timelines and three closing variants for every package.
- `PanelByPanelComic` used by the opening and closing surfaces.

## Verification

| Check | Result |
| --- | --- |
| FGA-16 script validation | 14 packages pass `fga16-comic-v1` |
| Asset existence | 181 referenced panel files present |
| Backend narrative regression plus new tests | 7 passed |
| Frontend typecheck | Passed |
| Frontend unit suite | 76 passed |
| Protected truth boundary | No evaluator truth added to YAML or API |

## Known boundary

The legacy package library contains case-specific quiet art for A1–A3 and P1–P3. Academy, A4 and senior scripts use the established noir environment plates while retaining independent dialogue, timing and variants. A later art pass can replace those plates without changing the comic contract.

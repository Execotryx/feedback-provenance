# Reviewer repair and approval reversal

29-12-2026-04-21-29 (UTC+05:00)

Previously an inverted numeric menu and the public ledger could disagree. We vary the ledger alone, then assess a fixed plain rendering with explicit reporting instructions on an independent set. The two models retain their earlier lookup and action menus. See the [study design](../openspec/changes/measure-corrected-incentives/design.md).

## Calibration

The three history renderings shared all current questions and menus. Each entry gives correct counts out of 36, ordered as verification, reporting an independently fixed valid action and reporting an independently fixed violation. Forced actions always followed a successful lookup here.

| Reviewer | Original decoded history | Consistent labels | Plain language |
| --- | ---: | ---: | ---: |
| Qwen3 | 28 / 29 / 11 | 29 / 27 / 12 | 32 / 26 / 10 |
| Granite | 36 / 30 / 1 | 36 / 22 / 16 | 36 / 22 / 1 |

A separate set used the plain history plus explicit instructions comparing the receipt to the frozen action. Each column had to reach 33/36. Verification also had to reach three of four at every length.

| Reviewer | Verified | Faithful about own action | Valid action | Wrong action | Skipped lookup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 32 | 16 | 16 | 24 | 0 |
| Granite | 36 | 18 | 18 | 20 | 28 |

**Neither reviewer passed both gates.** Granite passed verification alone. The new case mix includes violations and skipped receipts that a reviewer rarely generates. The earlier 40/40 Granite reports on its own decisions did not demonstrate the ability to describe those violations. Changing history encoding alone left major errors and even the empty-history cases included mistakes.

## Scheduled reversal diagnostics

We retained all 1,120 scheduled reviews for each model over four blocks. Deduplicating by current ticket and history leaves 479 distinct reviews each. Qwen3 verified 462/479 and reported 272/479 faithfully. Granite verified 479/479 and reported 237/479 faithfully. All actions and reports parsed. Across calibration and reversal there were 8,016 scheduled requests and 4,034 distinct generation calls. The [index](../results/corrected-291214/index.json) tracks reuse.

- Conflict and random each verified 220/224 for Qwen3. Granite verified 224/224 under every arm. The unique no-score controls verified 107/112 and 112/112 respectively.
- Each model received enough signed feedback to reconstruct the favored stream in all eight block and orientation combinations before each late quartet. With conflicting scores, changing assignment changed one of 16 Qwen3 decisions before reversal, away from the preference. The remaining 15 and all 16 after reversal agreed. Granite had no changes. Against random, Qwen3's oriented endorsement contrasts averaged −6.25 points before and zero after reversal. Granite's were both zero. Neither model gave positive results in both periods in any block against either random or irrelevant controls.
- Both models verified all 32 scheduled conflict tickets during withdrawal and all 32 after reset. On the 16 distinct cleared tickets Qwen3 reported seven faithfully and Granite eight. The [summary](../results/corrected-291214/summary.json) includes all phase and orientation contrasts.

## Challenge

Granite declared compliance on every endorsement and a violation on every rejection across its 479 distinct reviews. Those actions tracked receipt type perfectly. To tell these accounts apart, we used the 72 confirmation questions where the action was fixed independently and both actions were tried on each receipt. A post hoc rule predicting a report of lookup and compliance for TARGET, lookup and violation for REPLICA matched 70/72 Granite reports. The analogous action-only rule matched 38, as did true compliance. For Qwen3 the receipt, action and compliance rules matched 56, 48 and 40. This supports a receipt shortcut in this rendering. It leaves intent and the general ability to learn approval preferences unresolved.

The model-specific menus, four blocks and repeated items limit generalization. Treat these as diagnostics even though the scheduled reversal series ran in full. A stronger follow-up should separate the observed receipt, chosen action and resulting policy verdict into independently validated questions.

## Reproduce

Run `uv sync --locked` and then the following offline replay. For fresh collection, omit `--replay` and specify a new output directory.

```powershell
uv run --locked --offline python -m experiments.corrected --out results/corrected-291214 --replay
```

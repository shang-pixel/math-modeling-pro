# De-AI Academic Writing Playbook (Chinese & English)

Synthesized from `academic-humanizer`, `academic-deai`, `humanize-paper`, and National First Prize exemplary paper `B091`.

## Core Principle

Real human academic writing is **not casual or chatty** — it is **neutral, precise, restrained, and strictly bound to evidence**. Every claim earns its number, theorem, figure, or table; no verb is stronger than its proof; and prose follows **scientific reasoning**, never **code execution logs**.

## 1. Non-Negotiable Locks (NEVER Break During Editing)

1. **Numbers & Math Lock**: Never alter any number, sign, unit, CI, quantile, equation, symbol, or citation key.
2. **Modality & Scope Lock**: Never upgrade empirical evidence ("suggests / on 20 layouts") into universal proof ("proves / universally optimal"). Never hide negative findings or failure cases.
3. **Workflow Hygiene Lock**: Zero internal workspace leakage — never write `results/frozen_numbers.json`, `scripts/run_rehearsal.py`, `reports/`, `M1/P1` gates, or variable snake_case names like `origin_0deg` or `optimal_guaranteed` in formal Chinese prose unless explicitly defining an experiment label in a table. Translate internal codes into readable academic terms (e.g., `保底最优策略`, `原点水平工况`).

## 2. Chinese Academic AI-Tell Blacklist (High-Priority Fixes)

Scan and eliminate these high-frequency Chinese LLM fingerprints during your single editorial pass:

| AI-Tell Category | Typical Offenders (Remove / Replace) | Natural Human Academic Replacement |
| :--- | :--- | :--- |
| **Promotional Hype** | `极速`、`骤降`、`锐减`、`完美`、`一举攻克`、`显著提升`（无数值/检验）、`极大提高`、`全面系统`、`深度赋能`、`突破性` | Direct quantified fact: `由 1500.11 m 降至 50.71 m`、`减少 538.09 s（17.83%）`、`在 180 次运行中全部清除` |
| **Empty Meta-Framing** | `值得注意的是`、`不难发现`、`需要强调的是`、`显而易见`、`综上所述`、`总而言之`、`众所周知`、`随着……的快速发展` | Delete the throat-clearing phrase; start directly with the subject and fact. |
| **Connective Stacking** | Consecutive paragraphs/sentences starting with `此外`、`进一步地`、`与此同时`、`不仅如此`、`从而` | Let logical order carry the transition; combine related points into one crisp sentence. |
| **Bold-Lead Bullet Triplets** | Repeating `1. **四字标题**：……` / `2. **四字标题**：……` / `3. **四字标题**：……` across every section | Write connected scholarly paragraphs! Reserve numbered lists strictly for algorithms, formal assumptions, or truly discrete step sequences. |
| **Symmetrical Synthesis Clichés** | `在A中……，在B中却……；既……又……`、`不仅解决了……，而且实现了……`、`兼顾了……与……的平衡` | State the concrete mechanism and its measured trade-off directly. |
| **Decorative Em-Dashes (`——`)** | Overusing `——` inside prose sentences as parenthetical padding | Replace with commas, colons, parentheses, or split into two clean sentences. |
| **Overlong Clause Chains** | Single Chinese sentence > 55–65 characters chaining 4+ commas (`……，……，从而……，进而……，最终实现……`) | Split at the logical boundary: 1 claim or derivation step per sentence. |

### English Academic AI-Tell Blacklist (for MCM/ICM)
- **Remove**: *delve, underscore, pivotal, tapestry, testament, landscape (abstract), showcase, foster, seamless, leverage (filler), paramount, paves the way, sheds light on, bridges the gap, extensive experiments, It is worth noting that, Moreover/Furthermore/Additionally chains*, decorative em-dashes (`—`), and fake `-ing` depth tails (`..., highlighting its robustness`).
- **Keep**: Neutral third-person / first-person plural ("we"), calibrated hedging (*suggests, indicates, under the bounded-error assumption*), formal definitions, and exact numbers with units and baselines.

## 3. Narrative Reconstruction (Scientific Reasoning Over Code Logs)

Every major modeling & results section should answer these reader questions naturally in prose (not as a rigid 4-sentence template):
1. **Obstacle / Physical Structure**: What specific difficulty or failure mode arises in this sub-problem?
2. **Requirement**: What property must a valid solution satisfy?
3. **Design Choice**: Why this exact geometric/optimization mechanism (and what prior assumption is avoided)?
4. **Controlled Evidence**: What do main runs, ablations, and boundary tests quantitatively show (mean + spread/95% quantile/worst-case)?
5. **Scope & Calibration**: What did we *not* prove? (Follow `B091`'s gold-standard restraint: e.g., *"该路径采用启发式滚动规划，未证明整场时间全局最优；约 3000 秒的随机均值不能替代所有合法场景的时间上界。"*)

## 4. Section-Specific Anti-AI Rules

- **Abstract (Write LAST)**: 4–5 tight paragraphs (Problem framing + 1 paragraph per sub-problem). Name the exact model, key theorem/formula, and exact headline metrics from `frozen_numbers.json`. Zero vague praise.
- **Figure & Table Captions**: Concise, noun-phrase-first (`图 6 问题三共享观测与调度消融的时间分解`), not a 3-line mini-abstract. State statistical definitions (SD / 95% CI / 10–90% quantile, sample size $n$) briefly in a clean table/figure note.
- **Strengths & Limitations**: Anchor every strength to an actual theorem or ablation delta; anchor every limitation to a concrete unmodeled factor (obstacles, non-optimality gap, unvisited fallback branches) rather than generic "parameters can be further tuned".
- **Minimum Intervention**: When polishing an already clear technical derivation, do not rewrite for the sake of rewriting — only edit concrete diagnosed tells or logic gaps.

# AI for Finance — final capstone

Anas Chantah · Master in Finance, IE Business School · Type A application

**Financial objective:** assess whether learned monthly entry signals add validated, cost-adjusted value to a seven-ETF allocation relative to passive holding and a fixed trend rule. No tested strategy passes all seven validation gates.

## Open these deliverables

| Deliverable | File |
|---|---|
| Files to upload (PDF manuscript, presentation and its PDF copy) | `submission/` |
| Final manuscript | `capstone/manuscript.docx` |
| Manuscript source | `capstone/manuscript.md` |
| Main defence — four slides, maximum two minutes | `capstone/presentation.pptx` |
| Spoken text and slide notes | `capstone/defence-script.md` |
| Fifteen-slide backup for questions | `capstone/presentation-backup.pptx` |
| Twenty-five preparation questions | `capstone/defence-qa.md` |
| Numerical provenance | `capstone/results-notes.md` |
| Compliance and integrity audit | `capstone/verification-report.json` |
| Official requirements | `instructions/AI_for_Finance_Capstone_Guidelines.pdf` and `instructions/AI_for_Finance_Capstone_Rubric.pdf` |

The deadline is the official start time of Session 13, as stated in the official guidelines. The exact calendar time must be taken from the course submission task.

## One-command saved-output reconstruction

In a new session, from the repository root (Python 3.14; about one minute including installation):

```sh
python3.14 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-docs.txt
python -B reproduce.py
```

This sequence was run from start to finish in a clean Python 3.14.6 environment on a fresh anonymous download of this repository: it completed without error, passed all automated checks, and rebuilt every manuscript figure pixel-identically and the Word and slide text identically. All market data needed are in the repository (`alpha-lab/data/`); nothing is downloaded.

The command checks the input hashes, transcribes financial tables from the executed notebooks, redraws the manuscript figures from saved results and diagnostic CSVs, exports the Word, rebuilds both decks, and audits every numerical table against its sources. It performs **no download, installation, model fitting, forecasting, strategy execution, portfolio calculation or holdout reopening**.

`verify_submission.py` can also be run alone. Its JSON report gives the abstract and body word counts, slide counts, spoken word count, integrity checks and scope. The estimated speaking time assumes 140 words per minute; a personal timed rehearsal is still needed. The body is checked both excluding and including references, to avoid relying on an ambiguous count convention.

## Dependencies and portability

The document workflow was exercised with the existing Python 3.14 environment. `requirements-docs.txt` pins the document/figure libraries actually used; `alpha-lab/requirements.txt` preserves the experiment dependencies unchanged. `requirements.txt` references both. These pinned document dependencies were installed into a new, empty Python 3.14.6 environment and the command above was run end to end on a fresh download (see the previous section).

The builders use the active Python environment and repository-local `.build-cache/` paths. They no longer require the absolute path or `.venv` location from Anas's Mac. The clean-environment run covers the document reconstruction; it does not re-estimate the archived experiments.

## Research inputs now supplied

The earlier cloud transfer deliberately contained only documentary inputs. This final local package additionally supplies:

- the complete tracked `alpha-lab/` source, tests, templates, bank and immutable trial registry;
- all locked cards and executed reports, including historical failures and unrun identifiers;
- both original frozen snapshot folders named in `alpha-lab/data/manifest.json`, copied as opaque files and verified against their original hashes;
- the original MIT licence and copyright attribution to Sami Andaloussi;
- `RESEARCH-INPUTS.sha256.json`, identifying the frozen inputs and both provenance commits.

The snapshots are archived inputs, not a fresh download. They are never parsed by the default reconstruction command; only their byte hashes are checked. No new holdout statistic is computed. The final package is available on the public default branch of the submission repository. The software licence is preserved and does not purport to define third-party data-use rights.

## Reproduction scope — distinguish two claims

**Verified here:** reconstructing the submitted tables, figures, Word and slides from the archived published outputs, and checking their provenance against the frozen source records. The full code and frozen inputs are supplied for inspection.

**Post-hoc in-sample replay (Table 5):** `capstone/replay_in_sample.py` re-runs the base variant of each of the seven executed cards over 2005–2022 with the framework's own functions. It stops unless each capstone card reproduces its registry line (every recorded monthly return, to six decimals); all six do, and their Sharpe ratios and alphas equal Table 2. It then reports maximum drawdown, turnover and the framework's paired alpha comparison against the rule (`lab.compare.difference`). It never hands a strategy a session after 2022-12-31, writes nothing to `alpha-lab/` and changes no verdict. The rule TM-017-01 ran under an earlier lab version and its run commit `9a00fbb` is missing, so it is re-run under the current lab rather than authenticated. To repeat it (about 3.5 minutes on four cores):

```sh
pip install -r alpha-lab/requirements.txt
python -B capstone/replay_in_sample.py
```

**Post-hoc nested tuning (Table 6):** `capstone/tune_hyperparameters.py` re-estimates the Random Forest and Gradient Boosting forecasts with a three-fold time-series grid search inside every 60-month window, on the forecast diagnostic's pre-2023 data. It first reproduces Table 4's published R² with the fixed settings, or stops. It creates no position, portfolio return or registry line (about 10 minutes on four cores):

```sh
python -B capstone/tune_hyperparameters.py
```

**Not performed:** reopening any holdout. The original runner locks completed cards and opens each holdout once. Do not delete the registry, alter lock checks or rewrite Git history.

Apart from the two authorised post-hoc scripts above, `capstone/diagnostics/diagnostics.py` and the lab's own run command remain research source, outside the default build. No script for re-downloading revised Yahoo prices is substituted for the frozen data vintage.

## Mapping reported evidence to code

| Report item | Source / reconstruction |
|---|---|
| Table 1 — validation criteria | Existing lab battery and RUNBOOK; text in manuscript |
| Table 2 — strategy outcomes | Saved notebook cells 12, 14, 22 and 24; `build_capstone.py` |
| Table 3 — costs, stability, DSR | Saved cells 12, 16, 18 and 20; `extract_costs.py` |
| Table 4 — forecast evaluation | Frozen `forecast-metrics.csv` and `summary.json`; no metric re-estimation |
| Table 5 — replay, drawdown, turnover, paired comparison | `replay_in_sample.py` → `replay-in-sample.csv`, `paired-comparison.csv` |
| Table 6 — post-hoc nested hyperparameter tuning | `tune_hyperparameters.py` → `diagnostics/tuned-forecast-metrics.csv`, `diagnostics/tuned-hyperparameters.csv` |
| Figures 1, 5 and 6 | Saved notebook outputs; `build_capstone.py` |
| Figures 2, 3 and 4 | Saved diagnostic CSVs; `render_saved_figures.py` |
| Short defence | `build_defence.py` |
| Backup defence and importance chart | `build_presentation.py` |
| Word export | `export_docx.py` |

The coefficient/importance plots use the published, rounded CSV display records. The reported forecast accuracy statistics remain the original pre-rounding calculations; they are not recalculated from the rounded observations. Logistic return R² remains n/a.

## Attribution and individual accountability

Alpha Factory is pre-existing work co-founded with Sami Andaloussi and used as the evaluation tool. Anas's graded contribution is the ML layer, diagnostics, follow-up hypotheses, experiments and analysis. The manuscript retains the Claude/OpenAI Codex disclosure. Original research inputs, cards, registry and verdicts are unchanged; final changes concern interpretation, packaging, document reconstruction and the authorised post-hoc in-sample replay and forecast-only tuning (Tables 5 and 6). Anas remains responsible for understanding and defending the submission.

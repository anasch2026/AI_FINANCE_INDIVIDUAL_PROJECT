# Final capstone deliverables

Use the repository-root README.md as the current entry point. The official guidelines supersede the historical 4800-word and ten-minute briefings.

- manuscript.docx and manuscript.md: final short manuscript, with six tables and six figures.
- presentation.pptx: four-slide main defence; defence-script.md contains the spoken text.
- presentation-backup.pptx: rebuilt fifteen-slide backup, with presentation-outline.md.
- defence-qa.md: twenty-five preparation questions.
- results.csv, costs-robustness.csv, diagnostics/: frozen reported evidence.
- replay_in_sample.py, replay-in-sample.csv, paired-comparison.csv: post-hoc in-sample replay, drawdown, turnover and paired comparison (Table 5).
- tune_hyperparameters.py, diagnostics/tuned-*.csv: post-hoc nested hyperparameter tuning, forecasts only (Table 6).
- verification-report.json: numerical consistency and formal compliance checks.

Run `python -B reproduce.py` from the repository root to reconstruct the documents from saved outputs without fitting or strategy execution; the two post-hoc scripts above are run separately with the experiment environment. See the root README for the exact scope and limitations.

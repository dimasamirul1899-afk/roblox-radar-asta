# Undervisited Radar

A deterministic, offline Roblox breakout forecaster for make.fun. Run `python3 main.py` with snapshots at `/input/<id>.in`; answers are compact JSON at `/output/<id>.out`. Runtime uses only the Python standard library and is compatible with Python 3.13.

The program ranks eligible games (fewer than 25,000 visits) using recent traffic, log-linear growth, favorites share, session length, and total visits. Regression residuals and sudden jumps penalize unstable spikes. Short launch histories have their growth estimates shrunk toward a platform-adjusted prior. Median growth across established games estimates platform drift; sharply declining weeks receive an empty answer. Names, creators, dates and identifiers are excluded from the model. Identifiers are used only to write the selected records.

Development used all 12 public practice snapshots and their outcomes. An initial regularized logistic model, evaluated with whole snapshots held out, missed too many quiet-week breakouts. The final transparent scoring model adds explicit smoothness and jump evidence. Its weights and selection threshold were fitted with a deterministic, seeded parameter search against discounted ranking scores, then rounded and rechecked. The search rewarded reaching a 0.6 score while also rewarding improvements above that bar. The no-breakout drift cutoff lies between the practice quiet and no-breakout distributions.

The simulation includes unpredictable late risers, so tuned practice results do not guarantee hidden-test performance. The model contains no practice identities or answers. This entry has not been submitted; submission and recording management remain with the parent workflow.

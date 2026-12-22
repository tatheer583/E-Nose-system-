# Example recordings

All ten readings in [sessions.csv](sessions.csv) are synthetic. The file exercises two labels with separate training and evaluation sessions. These rows carry no evidence of real-world accuracy.

From the repository root, with backend dependencies installed, run

```sh
python backend/train_model.py --csv examples/sessions.csv --holdout baseline-b gas-b
python backend/replay.py examples/sessions.csv --dry-run
python backend/analyze.py examples/sessions.csv --reference 3
```

Expect six training rows and four evaluation rows. The analyzer uses the first three readings as its reference and processes the rest in file order. The CSV replay tool ignores labels and session IDs. Remove `--dry-run` to send the samples to a running local server.

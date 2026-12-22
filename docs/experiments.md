# From recordings to a local model

Use independent reference labels for your experiments. The supplied model uses synthetic data. Its outputs cannot establish what is in the air. Use the [synthetic example](../examples/) to learn the workflow without hardware.

## Collect a recording

Stop the bridge before using the recorder. Create a local `experiments` directory. Git ignores it by default.

```sh
mkdir experiments
python backend/record.py experiments/run1.csv --port COM4 --count 60
python backend/analyze.py experiments/run1.csv --reference 10
```

The recorder writes the UTC acquisition time, raw values and an optional label. It creates a new file and flushes each row. Interrupting a recording keeps completed samples. Pass `--label "Clean Air"` only when the entire run has that independently established reference label.

The analyzer takes the median of the first ten readings for each channel. It reports the population standard deviation in that reference window, largest absolute deviation, final signed deviation and ADC limit counts. It flags constant signals across at least ten samples. These statistics describe a recording and do not convert the values to concentrations.

## Train and evaluate

The required headers are `mq2,mq3,mq5,mq7,mq135,label`. Accepted labels are `Clean Air`, `Smoke Detected`, `Gas Leak`, `Alcohol Presence` and `Polluted Air`. A dashboard export contains a **prediction**, which must never be silently used as the reference label.

For separately recorded, labeled files, combine them with one unique filename per session.

```sh
python backend/combine.py experiments/training.csv experiments/run1.csv experiments/run2.csv experiments/run3.csv
python backend/train_model.py --csv experiments/training.csv --holdout run3
```

The training sessions must contain at least two classes and cover every class in the held-out session. Hold out multiple session names to cover more labels. Without `--holdout`, the command stratifies individual rows, normally reserving 20%. Adjacent readings may be correlated. Prefer independent sessions across different days and devices when assessing generalization.

The JSON matrix uses true labels as rows and predicted labels as columns in the reported label order. Inspect class support and per-class recall. Feature importance reflects the fitted forest and does not identify a chemical cause.

## Use a local model

Set `ENOSE_DATASET` to the CSV path before starting the API. Use an absolute path when the working directory might change.

```powershell
$env:ENOSE_DATASET = (Resolve-Path examples/sessions.csv).Path
python backend/app.py
```

```sh
ENOSE_DATASET=examples/sessions.csv python backend/app.py
```

The service fits 100 trees on **all** supplied rows at startup. Use a training-only file if reserving a test set. Restart after changing the data. The default fits 1,000 synthetic rows with seed 42. The browser demo always uses its bundled synthetic recording.

The model score is the largest mean class probability across trees. It can be high even on unfamiliar signals. No real-world validation or probability calibration ships with this repository.

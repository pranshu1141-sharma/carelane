"""Evaluate additional regularization settings without replacing deployed artifacts."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import joblib
import pandas as pd
from sklearn.base import clone
from healthcare_ml.common import ROOT, write_json, journal, source_hashes
from healthcare_ml.metrics import classify_metrics


def main():
    output = ROOT / 'experiments' / time.strftime('specialty-%Y%m%d-%H%M%S')
    output.mkdir(parents=True, exist_ok=False)
    parts = {s: pd.read_csv(ROOT / f'data/processed/{s}.csv') for s in ['train', 'validation', 'test']}
    existing = joblib.load(ROOT / 'models/specialty_baseline/model.joblib')
    results = []
    best = None
    started = time.perf_counter()
    journal('EXPERIMENT_STARTED', {'output': str(output), 'purpose': 'validation-selected regularization search; unchanged coverage'})
    for c in [0.25, 0.5, 1, 2, 4, 8, 16, 32]:
        model = clone(existing).set_params(classifier__C=c)
        begin = time.perf_counter()
        model.fit(parts['train'].text, parts['train'].specialty)
        metrics = classify_metrics(parts['validation'].specialty, model.predict_proba(parts['validation'].text), model.classes_.tolist())
        result = {'C': c, 'seconds': time.perf_counter()-begin, 'validation_macro_f1': metrics['macro_f1']}
        results.append(result)
        write_json(output / 'progress.json', {'state': 'running', 'candidates': results})
        print(result, flush=True)
        if best is None or metrics['macro_f1'] > best[0]:
            best = (metrics['macro_f1'], model, c)
    score, selected, c = best
    joblib.dump(selected, output / 'model.joblib')
    report = {'selected_C': c, 'validation_macro_f1': score, 'candidates': results,
        'test': classify_metrics(parts['test'].specialty, selected.predict_proba(parts['test'].text), selected.classes_.tolist()),
        'previous_model_validation': classify_metrics(parts['validation'].specialty, existing.predict_proba(parts['validation'].text), existing.classes_.tolist()),
        'training_seconds': time.perf_counter()-started, 'source_hashes': source_hashes(),
        'limitations': 'Same small dataset and unreviewed proxy labels. This search adds no new clinical knowledge. Previously used test set is not independent external validation.',
        'deployed': False}
    write_json(output / 'metrics.json', report)
    write_json(output / 'progress.json', {'state': 'completed', 'selected_C': c})
    journal('EXPERIMENT_COMPLETED', {'output': str(output), 'validation_macro_f1': score, 'selected_C': c, 'deployed': False})


if __name__ == '__main__':
    main()

"""The saved 2026 test was locked before it ran, and its summary matches its own paths."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / 'results' / 'test_2026'


def test_plan_was_locked_before_the_run():
    evidence = json.loads((OUT / 'evidence.json').read_text(encoding='utf-8'))
    lock = json.loads((OUT / 'lock.json').read_text(encoding='utf-8'))
    assert lock['locked_at'] == evidence['locked_at'] < evidence['run_at']
    assert evidence['archive_drift'] < 1e-5 and evidence['retraining_error'] < 1e-5
    assert (OUT / 'PLAN.md').exists()


def test_summary_matches_paths():
    paths, summary = np.load(OUT / 'paths.npz'), pd.read_csv(OUT / 'summary.csv').set_index('key')
    assert all(d.startswith('2026') for d in paths['dates'])
    for key, row in summary.iterrows():
        end = paths[key][:, -1] - 1
        assert len(end) == 21 and abs(end.mean() - row.mean_return) < 1e-5
        assert int((paths[key][:, -1] > paths['equal'][:, -1]).sum()) == row.starts_above_equal

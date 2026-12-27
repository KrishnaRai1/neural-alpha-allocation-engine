"""Open the Luck Detector in its light theme: python scripts/open_luck_detector.py [streamlit options]"""
import subprocess, sys
from pathlib import Path

LIGHT = {'base': 'light', 'backgroundColor': '#f7f9fc', 'secondaryBackgroundColor': '#ffffff',
         'textColor': '#191919', 'primaryColor': '#257de0'}
ROOT = Path(__file__).resolve().parents[1]
sys.exit(subprocess.call([sys.executable, '-m', 'streamlit', 'run', 'dashboards/luck_app.py',
    *[x for k, v in LIGHT.items() for x in (f'--theme.{k}', v)], *sys.argv[1:]], cwd=ROOT))

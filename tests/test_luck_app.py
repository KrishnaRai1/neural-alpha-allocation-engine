"""The Luck Detector screen renders every portfolio and model choice."""
from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_screen_and_controls():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'dashboards' / 'luck_app.py'), default_timeout=60).run()
    assert not app.exception
    for option in ('growth', 'guarded', 'control'):
        app.selectbox[0].set_value(option).run()
        assert not app.exception
    app.slider[0].set_value(21).run()
    app.radio[0].set_value('21-day models').run()
    assert not app.exception

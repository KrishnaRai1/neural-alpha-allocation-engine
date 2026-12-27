"""Every workspace of the research terminal renders, including Luck & Profit."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / 'dashboards' / 'app.py')
PAGES = ['Overview', 'Allocation desk', 'Conviction lab', 'Luck', 'Mathematics', 'Models', 'Evidence']


@pytest.mark.parametrize('page', PAGES)
def test_workspace_renders(page):
    app = AppTest.from_file(APP, default_timeout=90).run()
    assert app.sidebar.radio[0].options and len(app.sidebar.radio[0].options) == len(PAGES)
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception
    if page == 'Overview':
        text = ' '.join(m.value for m in app.markdown)
        assert all(v in text for v in ('19.81%', '17.15%', '11.51%', '8.98%', '10.98%', '10.57%', '11.40%', '37.7%', '11.16%', '19.63%'))
    if page == 'Luck':
        assert '21 parallel portfolios' in [t.label for t in app.tabs]
        assert '2026 test' in [t.label for t in app.tabs]
        assert 'did not beat the equal split' in ' '.join(m.value for m in app.markdown)
        box = next(b for b in app.selectbox if b.label == 'Portfolio' and b.value == 'k05')
        for key in ('growth', 'guarded', 'control'):
            box.set_value(key).run()
            assert not app.exception

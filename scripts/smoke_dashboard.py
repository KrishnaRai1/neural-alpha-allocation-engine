import faulthandler
faulthandler.dump_traceback_later(30,repeat=False)
from streamlit.testing.v1 import AppTest
from pathlib import Path
print('start',flush=True)
a=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'dashboards'/'app.py'),default_timeout=20).run()
assert not a.exception, list(a.exception)
print('overview passed',flush=True)
for page in ['Allocation desk','Model laboratory','Risk and costs','Research evidence','Architecture','Documents']:
    a.sidebar.radio[0].set_value(page).run();assert not a.exception, list(a.exception);print(page+' passed',flush=True)
for period in ['Development','Retrospective holdout']:
    a.sidebar.radio[0].set_value('Overview').run()
    a.sidebar.selectbox[0].set_value(period).run();assert not a.exception, list(a.exception);print(period+' passed',flush=True)
faulthandler.cancel_dump_traceback_later()

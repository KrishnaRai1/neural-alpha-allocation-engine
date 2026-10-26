"""Build an auditable historical allocation decision passport."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results'
def main():
    w=pd.read_csv(R/'weights.csv').iloc[-1]; d=pd.read_csv(R/'diagnostics.csv').iloc[-1]; facts=json.loads((R/'facts.json').read_text()); prices=pd.read_csv(R/'prices.csv',index_col=0); forecasts=np.load(R/'forecasts.npz'); assets=facts['assets']; date=w['date']; exposure=float(w[assets].sum())
    cases={'Equity gap -10%':{a:-.1 for a in assets},'Technology shock -20%':{a:(-.2 if a in ['AAPL','MSFT','AMZN','GOOGL','IBM'] else -.05) for a in assets},'Energy shock -25%':{a:(-.25 if a in ['XOM','CVX'] else -.03) for a in assets}}
    passport={'as_of':date,'snapshot_type':'Historical holdings and forecast monitoring; not a new order','last_scheduled_rebalance':str(pd.read_csv(R/'weights.csv').iloc[::21].iloc[-1].date),'status':'HISTORICAL_REVIEW_ONLY','feature_cutoff':prices.index[-3],'proxy_fill':prices.index[-2],'model_fit_end':str(pd.read_csv(R/'lineage.csv').iloc[-1].train_end),'source_snapshot_end':facts['data_end'],'equity_exposure':exposure,'cash':float(w['cash']),'forecast_reliability':float(d.reliability),'uncertainty_gate':float(d.gate),'decision_reason':'Forecast tilt shrinks to zero when trailing ensemble MSE is no better than a zero-return forecast. Cash exposure responds to realized forecast uncertainty.','evidence':{'risk_matched_alpha':'Not established','prospective_validation':False,'timestamp_verified_news':False},'assets':[{'asset':a,'weight':float(w[a]),'forecast_daily_return':float(forecasts['ensemble'][-1,i]),'illustrative_notional_per_100k':float(w[a]*100000)} for i,a in enumerate(assets)],'hypothetical_stress_pnl':{k:sum(float(w[a])*v[a] for a in assets) for k,v in cases.items()},'artifact_sha256':{name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in ['ledger.csv','weights.csv','lineage.csv','forecasts.npz']}}
    (R/'decision_passport.json').write_text(json.dumps(passport,indent=2));pd.DataFrame(passport['assets']).to_csv(R/'allocation_review.csv',index=False)
if __name__=='__main__':main()

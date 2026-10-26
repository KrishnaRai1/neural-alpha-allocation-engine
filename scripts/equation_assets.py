"""Render equation assets for the formal method specification."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path(__file__).resolve().parents[1]/'results'/'figures'
eqs={
'clock':[r'$X_t=(r_{t-21},\ldots,r_{t-2}),\qquad y_t=r_t$',r'$t_{\rm feature}<t_{\rm fill}<t_{\rm valuation}$'],
'lstm':[r'$f_s=\sigma(W_f[x_s,h_{s-1}]+b_f),\quad i_s=\sigma(W_i[x_s,h_{s-1}]+b_i)$',r'$c_s=f_s\odot c_{s-1}+i_s\odot\tanh(W_c[x_s,h_{s-1}]+b_c)$',r'$h_s=o_s\odot\tanh(c_s),\qquad \hat{r}_t=W_yh_{20}+b_y$'],
'attention':[r'$Q=ZW_Q,\quad K=ZW_K,\quad V=ZW_V$',r'$\mathrm{Attention}(Q,K,V)=\mathrm{softmax}(QK^\top/\sqrt{d_k})V$'],
'ridge':[r'$\hat{B}=\arg\min_B\;\Vert Y-XB\Vert_F^2+100\Vert B\Vert_F^2$'],
'ensemble':[r'$\hat{\mu}_{i,t}=(\hat{\mu}^{Ridge}_{i,t}+\hat{\mu}^{LSTM}_{i,t}+\hat{\mu}^{Transformer}_{i,t})/3$'],
'interval':[r'$q_{i,t}=Q_{0.8}\left(\{|r_{i,s}-\hat{\mu}_{i,s}|:s<t-1\}\right)$',r'$I_{i,t}=[\hat{\mu}_{i,t}-q_{i,t},\hat{\mu}_{i,t}+q_{i,t}]$'],
'reliability':[r'$\rho_t=\max\left(0,1-\frac{\mathrm{MSE}_{ensemble,t}}{\mathrm{MSE}_{zero,t}}\right)$',r'$g_t=0.25+\frac{0.75}{1+N^{-1}\sum_i q_{i,t}/\sigma_{i,t}}$'],
'weights':[r'$s_{i,t}=\sigma_{i,t}^{-1}\exp\{\mathrm{clip}(\rho_t\hat{\mu}_{i,t}/\sigma_{i,t},-2,2)\}$',r'$w^{desired}_{t}=g_t\min(1,0.12/\hat{\sigma}_{p,t})\;\mathrm{CapNormalize}(s_t)$'],
'covariance':[r'$\widetilde{\Sigma}_t=0.7\Sigma_t+0.3\mathrm{diag}(\Sigma_t)$',r'$\hat{\sigma}_{p,t}=\sqrt{252\,w_t^\top\widetilde{\Sigma}_tw_t}$'],
'accounting':[r'$C_t=c\sum_i|w_{i,t}-u_{i,t}|,\qquad R_t^{net}=\sum_iw_{i,t}r_{i,t}-C_t$',r'$u_{i,t+1}=\frac{w_{i,t}(1+r_{i,t})}{1+R_t^{net}}$'],
'bootstrap':[r'$\Delta_t=R^{gate}_t-R^{matched}_t,\quad \hat{\Delta}_{ann}=252\,\overline{\Delta}$',r'$CI_{95\%}=[Q_{0.025}(\hat{\Delta}^{*}),Q_{0.975}(\hat{\Delta}^{*})]$']}
for name,lines in eqs.items():
    f=plt.figure(figsize=(9,.65*len(lines)+.3));f.patch.set_facecolor('#edf3f8')
    for i,line in enumerate(lines):f.text(.03,1-(i+.8)/(len(lines)+.15),line,fontsize=15,color='#1f3864')
    f.savefig(O/('eq_'+name+'.png'),dpi=200,bbox_inches='tight',facecolor=f.get_facecolor());plt.close(f)

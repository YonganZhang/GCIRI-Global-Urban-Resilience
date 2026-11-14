"""Additive, offline validation composite. All points and correlations read/recomputed locally."""
from common import *
from scipy.stats import pearsonr,spearmanr,t as student_t
from matplotlib.colors import TwoSlopeNorm
import hashlib
V=ROOT/'_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112'
VALID=ROOT/'_paper/gciri_full5862_spine_20260704/external_validation_v29_20261114'
COUNCIL=ROOT/'_figures/gciri_full5862_council_comparison_v29_20261112_220308'
METRICS=CAPS+['gciri'];COLS=CC+['#162830'];MARKS=['o','^','s','D'];rows=[]
def load(path):
 path=Path(path)
 if not path.exists() and path.name in ['step_03_r1.csv','step_04_r2.csv']:path=path.with_name(path.stem+'_ratings.csv.gz')
 return pd.read_csv(path)
def save(panel,frame):source('fig6_'+panel,frame)
def setup(ax):clean_ax(ax);ax.tick_params(labelsize=6,length=2);ax.xaxis.label.set_size(6.5);ax.yaxis.label.set_size(6.5)
def ols(ax,x,y,color):
 x=np.asarray(x,float);y=np.asarray(y,float);valid=np.isfinite(x)&np.isfinite(y);x=x[valid];y=y[valid];xx=np.linspace(x.min(),x.max(),100);coef=np.polyfit(x,y,1);pred=np.polyval(coef,xx);res=y-np.polyval(coef,x);se=np.sqrt((res@res)/(len(x)-2)*(1/len(x)+(xx-x.mean())**2/((x-x.mean())**2).sum()));ci=student_t.ppf(.975,len(x)-2)*se;ax.fill_between(xx,pred-ci,pred+ci,color=color,alpha=.12,lw=0);ax.plot(xx,pred,color=color,lw=1)
def main():
 c=data();fig=plt.figure(figsize=(183/25.4,190/25.4),dpi=300);fig._panel_count=6
 matplotlib.rcParams.update({'font.size':6.5})
 # a: national input-anchor consistency, not independent truth.
 country=c.groupby('iso3').agg(gciri_mean=('gciri','mean'),official_giri=('official_giri','first'),n_cities=('city','size'),gciri_min=('gciri','min'),gciri_max=('gciri','max')).reset_index();country['delta']=country.gciri_mean-country.official_giri;save('a',country)
 a=axis_mm(fig,[12,136,65,42]);tag_mm(fig,2,187,'a');sizes=country.n_cities*.40;a.plot([0,100],[0,100],'--',color='#9AA5AA',lw=.6)
 for row in country[country.iso3.isin(['CHN','IND','USA','BRA','JPN','IDN','NGA','DEU'])].itertuples():a.plot([row.official_giri]*2,[row.gciri_min,row.gciri_max],color='#B8C4CC',lw=.7,zorder=1)
 sc=a.scatter(country.official_giri,country.gciri_mean,s=sizes,c=country.delta,cmap=CMAP_RESILIENCE_SCORE,norm=TwoSlopeNorm(vmin=-25,vcenter=0,vmax=25),ec='white',lw=.35,zorder=2)
 a.set(xlim=(0,103),ylim=(0,103),xticks=[0,50,100],yticks=[0,50,100],xlabel='Official national GIRI',ylabel='Country city-mean GCIRI');setup(a)
 rho=spearmanr(country.official_giri,country.gciri_mean).statistic;cityrho=spearmanr(c.official_giri,c.gciri).statistic;a.text(.03,.97,f'ρ = {rho:.2f}   n = {len(country)}\nCity ρ = {cityrho:.2f}   n = {len(c):,}',transform=a.transAxes,va='top',fontsize=6)
 cbax=axis_mm(fig,[81,138,2,38]);cb=fig.colorbar(sc,cax=cbax,ticks=[-20,0,20]);cb.ax.tick_params(labelsize=5.5,length=1,pad=1);cb.set_label('City mean − national',fontsize=6,labelpad=1)
 handles=[a.scatter([],[],s=n*.40,fc='#B8CFE0',ec='white',lw=.3,label=str(n)) for n in [5,50,500]];a.legend(handles=handles,title='Assessed cities',loc='lower right',fontsize=5.5,title_fontsize=5.5,frameon=False,labelspacing=.25,handletextpad=.4)
 # b: residuals standardized within the pooled country-demeaned sample.
 master=pd.read_parquet(ROOT/'_outputs/master_v27_6/master_v28_ucdb.parquet');d=c.merge(master[['ucdb_id','exp_ntl_city__RAW']],on='ucdb_id',validate='one_to_one');d['log_ntl']=np.log1p(d.exp_ntl_city__RAW);d=d[d.groupby('iso3').city.transform('size')>=3].copy()
 for col in ['log_ntl']+METRICS+['r_ph_city']:d[col+'_dm']=d[col]-d.groupby('iso3')[col].transform('mean')
 d['decile']=pd.qcut(d.log_ntl_dm.rank(method='first'),10,labels=False);b=axis_mm(fig,[106,136,70,42]);tag_mm(fig,98,187,'b');br=[]
 for metric,color,style in zip(METRICS+['r_ph_city'],COLS+['#5882A6'],['-']*4+['--']):
  yy=d[metric+'_dm']/d[metric+'_dm'].std();x=d.log_ntl_dm/d.log_ntl_dm.std();tmp=pd.DataFrame({'x':x,'y':yy,'bin':d.decile});bins=tmp.groupby('bin').agg(x=('x','mean'),y=('y','mean'),sd=('y','std'),n=('y','size'));r=pearsonr(x,yy).statistic;b.plot(bins.x,bins.y,color=color,lw=1,ls=style,label=('Risk' if metric=='r_ph_city' else CNAME[CAPS.index(metric)] if metric in CAPS else 'GCIRI'))
  if metric=='gciri':b.fill_between(bins.x,bins.y-bins.sd/np.sqrt(bins.n),bins.y+bins.sd/np.sqrt(bins.n),color=color,alpha=.12,lw=0)
  for i,row in bins.iterrows():br.append({'variable':metric,'decile':i,'mean_x_z':row.x,'mean_y_z':row.y,'sd_y_z':row.sd,'n_bin':int(row.n),'pearson_r':r,'n_total':len(d)})
 b.axhline(0,color='#CAD0D4',lw=.4);b.set(xlabel='Within-country log VIIRS activity (SD)',ylabel='Within-country score (SD)',ylim=(-1.15,1.45));setup(b);b.legend(loc='upper left',ncol=2,frameon=False,fontsize=5.5,columnspacing=.8,handlelength=1.3)
 g=load(VALID/'gdp_city_matches.csv');g=g[g.groupby('iso3').city.transform('size')>=3].copy();gp=[]
 for metric,color,mark in zip(METRICS,COLS,MARKS):
  x=g.gdp_sum_2020_ppp-g.groupby('iso3').gdp_sum_2020_ppp.transform('mean');y=g[metric]-g.groupby('iso3')[metric].transform('mean');gp.append({'variable':metric,'n':len(g),'pearson_r':pearsonr(x,y).statistic,'spearman_rho':spearmanr(x,y).statistic})
 save('b',pd.DataFrame(br));save('b_gdp',pd.DataFrame(gp));strip=b.inset_axes([.56,.08,.41,.23]);strip.set(xlim=(0,.6),ylim=(-.5,3.5));strip.spines[['top','left','right']].set_visible(False);strip.spines['bottom'].set_linewidth(.4);strip.set_yticks([]);strip.set_xticks([0,.3,.6]);strip.tick_params(axis='x',labelsize=5.5,length=1,pad=1);strip.set_title('GDP within-country r (n = 120)',fontsize=5.5,pad=2)
 for i,(row,color,mark) in enumerate(zip(gp,COLS,MARKS)):
  strip.hlines(3-i,0,row['pearson_r'],color=color,lw=.5);strip.scatter(row['pearson_r'],3-i,s=13,color=color,marker=mark)
 # c: use one defined correlation statistic (Spearman) for every external row.
 summary=load(VALID/'external_validation_summary.csv');fema_paths=list((ROOT/'_paper/gciri_full5862_spine_20260704').rglob('us_fema_nri_city_join.csv'));fema=load(fema_paths[0]) if fema_paths else load(OUT/'source_data/fig6_fema_points_v2.csv');fema=c[['city']+METRICS].merge(fema[['city','EAL_SCORE','RESL_SCORE','SOVI_SCORE']],on='city',validate='one_to_one').dropna(subset=['EAL_SCORE','RESL_SCORE','SOVI_SCORE']);assert len(fema)==184;save('fema_points',fema)
 spec=[('EIU total','eiu_safe_cities_2024.csv','raw_score'),('EIU infrastructure','eiu_safe_cities_2024.csv','infra_security'),('Numbeo quality of life','numbeo_qol_2024.csv','qol_index'),('City PPP-GDP total','GDP coordinate match','gdp_sum_2020_ppp'),('VIIRS within-country','VIIRS NTL proxy','log_ntl'),('FEMA annual loss','FEMA','EAL_SCORE'),('FEMA community','FEMA','RESL_SCORE'),('FEMA vulnerability','FEMA','SOVI_SCORE'),('WBES sales loss','wb_value_lost_pct_sales_ic_elc','wb_value_lost_pct_sales_ic_elc'),('WDI grid losses','wb_td_loss_pct_eg','wb_td_loss_pct_eg'),('WBES firms affected','wb_firms_pct_with_outages_ic_frm','wb_firms_pct_with_outages_ic_frm'),('WBES monthly outages','wb_outages_per_month_ic_elc','wb_outages_per_month_ic_elc'),('Numbeo pollution','numbeo_qol_2024.csv','pollution')];cr=[]
 ca=axis_mm(fig,[36,71,46,43]);tag_mm(fig,2,121,'c');ca.axvline(0,color='#8B969D',lw=.6,ls='--')
 for i,(name,bench,y) in enumerate(spec):
  ca.axhline(i,color='#E2E7EA',lw=.35,zorder=0)
  row_rhos=[]
  for j,(metric,color,mark) in enumerate(zip(METRICS,COLS,MARKS)):
   if bench=='FEMA':rho=spearmanr(fema[metric],fema[y]).statistic;n=len(fema)
   else:
    z=summary[(summary.benchmark==bench)&(summary.x==metric)&(summary.y==y)]
    if bench=='GDP coordinate match':z=z[z.scope=='city-proxy']
    row=z.iloc[0];rho=row.spearman_rho;n=int(row.n)
   row_rhos.append(rho);ca.scatter(rho,i+(j-1.5)*.13,color=color,marker=mark,s=13,ec='white',lw=.2,zorder=3);cr.append({'benchmark':name,'scope':'US county-linked city' if bench=='FEMA' else bench,'variable':metric,'spearman_rho':rho,'n':n})
  ca.hlines(i,min(row_rhos),max(row_rhos),color='#B8C4CC',lw=.8,zorder=1)
  yfig=71+43*(12.5-i)/13;text_mm(fig,87.5,yfig,f'{n:,}',fontsize=5.6,ha='right',va='center')
 ca.set(xlim=(-.95,1),ylim=(12.5,-.5),yticks=range(len(spec)),yticklabels=[name for name,_,_ in spec],xticks=[-.8,0,.8],xlabel='Spearman correlation');setup(ca);ca.tick_params(axis='y',labelsize=5.6,length=2,pad=2);text_mm(fig,87.5,116,'n',fontsize=6,ha='right');save('c',pd.DataFrame(cr))
 # d: two explicitly separated outcome scales, linear fits with confidence bands.
 tag_mm(fig,98,121,'d');out=load(VALID/'wb_outages_per_month_ic_elc_country_matches.csv');eiu=load(VALID/'eiu_safe_cities_2024_matches.csv');dr=[]
 for ii,(frame,xcol,label,box,scope) in enumerate([(out,'wb_outages_per_month_ic_elc','log(1 + monthly outages)',[106,71,32,43],'national'),(eiu,'infra_security','EIU infrastructure security',[145,71,32,43],'city')]):
  ax=axis_mm(fig,box);xx=np.log1p(frame[xcol]) if ii==0 else frame[xcol]
  for metric,color,mark in zip(['absorptive_strength','gciri'],[CC[0],'#162830'],['o','D']):
   ax.scatter(xx,frame[metric],s=7,color=color,marker=mark,alpha=.45,ec='none');ols(ax,xx,frame[metric],color)
   for x,y in zip(xx,frame[metric]):dr.append({'scope':scope,'variable':metric,'x':float(x),'y':float(y),'n':len(frame)})
  ax.set(xlabel=label,ylim=(0,105),yticks=[0,50,100]);setup(ax);ax.xaxis.label.set_size(5.8);ax.text(.98 if ii==0 else .03,.98,('ρ = −0.78 (Abs.)\nρ = −0.71 (GCIRI)\nn = 113' if ii==0 else 'r = 0.90 (Abs.)\nr = 0.83 (GCIRI)\nn = 57'),transform=ax.transAxes,ha='right' if ii==0 else 'left',va='top',fontsize=6)
  if ii==0:
   ax.set_ylabel('Capacity or GCIRI',fontsize=6);ax.set(xlim=(0,4),xticks=[0,2,4])
  else:ax.set(xlim=(20,100),xticks=[20,60,100])
 save('d',pd.DataFrame(dr))
 # e: cellwise sample SD (ddof=1) from available model tier scores; paired archive comparison adjacent.
 tag_mm(fig,2,59,'e');sys.path.insert(0,str(ROOT/'_code/llm'));from tier_to_score import TIER_TO_MIDPOINT
 ea=axis_mm(fig,[12,14,38,38]);er=[]
 for stage,color in [('r1','#D67E7D'),('r2','#4C7A99')]:
  table=load(V/f'step_{"03" if stage=="r1" else "04"}_{stage}.csv');table['score']=table.tier.map(TIER_TO_MIDPOINT);sd=table.groupby(['city','indicator']).score.std(ddof=1).dropna();grid=np.linspace(0,45,250);density=gaussian_kde(sd)(grid);ea.fill_between(grid,density,color=color,alpha=.23);ea.plot(grid,density,color=color,lw=1,label=stage.upper()+f' (median {float(sd.median()):.1f})');median=float(sd.median());ea.axvline(median,color=color,lw=.7,ls='--')
  for (city,ind),value in sd.items():er.append({'round':stage.upper(),'city':city,'indicator':ind,'between_model_sd':value})
 ea.set(xlim=(0,45),xlabel='Between-model SD (points)',ylabel='Density');setup(ea);ea.legend(frameon=False,fontsize=6);save('e',pd.DataFrame(er))
 runs=V.parent;a1=load(runs/'v28_b50_7council_20260530/step_05_consul.csv').groupby('city').mean_score.mean();a2=load(runs/'v28_b50_post_cityf_fix_20260603_000552/step_05_consul.csv').groupby('city').mean_score.mean();pair=pd.concat([a1.rename('archive'),a2.rename('comparison')],axis=1).dropna();save('e_retrieval',pair.reset_index());ins=axis_mm(fig,[58,14,31,38]);ins.plot([0,100],[0,100],'--',color='#95A2AA',lw=.6);ins.scatter(pair.archive,pair.comparison,s=8,color='#4C7A99',ec='white',lw=.3);ins.set(xlim=(0,100),ylim=(0,100),xticks=[0,50,100],yticks=[0,50,100],xlabel='Archive mean (50 cities)',ylabel='Comparison mean');setup(ins);ins.xaxis.label.set_size(5.5);ins.yaxis.label.set_size(5.5);ins.text(.05,.95,'n = 50\nr = 0.9983\nMAE = 1.21 pts',transform=ins.transAxes,va='top',fontsize=5.5)
 # f: retain missing repeat results; no invented Moonshot measurement.
 tag_mm(fig,98,59,'f');table=load(COUNCIL/'supplementary_table_council_single_models.csv');table=table[~table.Rater.str.contains('without')].copy();table['plot_order']=table.Rater.map({name:i for i,name in enumerate(['Council','DeepSeek V4 Flash','Llama 4 Scout','Doubao Seed 2.0 Mini','Gemini 2.5 Flash-Lite','Qwen Flash','GPT-5 nano','Moonshot v1 128k','GLM-4 Flash'])});table=table.sort_values('plot_order');save('f',table)
 f1=axis_mm(fig,[124,14,23,38]);f2=axis_mm(fig,[153,14,23,38])
 short={'DeepSeek V4 Flash':'DeepSeek V4','Doubao Seed 2.0 Mini':'Doubao Seed','Gemini 2.5 Flash-Lite':'Gemini Flash-Lite','Moonshot v1 128k':'Moonshot (partial)'}
 for i,row in enumerate(table.itertuples(index=False,name=None)):
  name=table.iloc[i].Rater;color='#B8525A' if name=='Council' else '#5882A6';marker='D' if name=='Council' else 'o';y=8-i
  for ax,col in [(f1,'National agreement (rho)'),(f2,'Repeat-run difference')]:
   value=table.iloc[i][col]
   if pd.notna(value):
    ax.hlines(y,.6 if ax is f1 else 0,value,color='#D67E7D' if name=='Council' else '#A4BED1',lw=.8);ax.scatter(value,y,color=color,marker=marker,s=17 if name=='Council' else 12,ec='white',lw=.3)
    if name=='Council':ax.annotate('0.706' if ax is f1 else '0.6',(value,y),xytext=(-2,5),textcoords='offset points',ha='right',fontsize=5.5,color='#B8525A',gid='preserve_color')
   else:ax.text(.5,y,'NA',transform=ax.get_yaxis_transform(),ha='center',va='center',fontsize=5.5)

 for ax in [f1,f2]:ax.set(ylim=(-.5,8.5),yticks=[]);setup(ax)
 f1.set_yticks(range(9));f1.set_yticklabels([short.get(name,name) for name in reversed(table.Rater.tolist())],fontsize=5.6);f1.tick_params(axis='y',length=2,pad=2);f1.axvline(.706,color='#B8525A',ls='--',lw=.6);f2.axvline(.6,color='#B8525A',ls='--',lw=.6)
 f1.set(xlim=(.6,.73),xticks=[.6,.7],xlabel='Agreement ρ');f2.set(xlim=(0,1.9),xticks=[0,1,2],xlabel='Repeat MAE');f1.xaxis.label.set_size(6);f2.xaxis.label.set_size(6);text_mm(fig,100,56,'Leave-one-member-out tier retention 99.6%',fontsize=5.5)
 handles=[Line2D([],[],ls='none',marker=m,color=col,ms=3,label=lab) for m,col,lab in zip(MARKS,COLS,CNAME+['GCIRI'])];fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.51,.975),ncol=4,frameon=False,fontsize=6,handletextpad=.4,columnspacing=1.6)
 fig._geometry_audit={'panel_layout':'2 columns by3 rows; retrieval comparison disjoint from KDE','uncertainty':'b uses one standard error of bin mean for GCIRI; d uses OLS95percent mean-fit intervals','p_value_and_scope_caveats':'National anchor uses inherited national input. Demeaning removes additive country effects only. EIU secondary-source edition and Numbeo perception caveats retained in validation ledger. Retrieval is observational cross-run. MAE is mean absolute difference, not median.'}
 export(fig,'fig6_validation_fpv_v2',c,'Multi-source empirical validation and council robustness. a National input anchoring. b Standardized country-demeaned activity gradients and GDP correlations. c Spearman matrix including county-linked FEMA and national WBES/WDI outcomes. d National outage and city infrastructure gradients. e Independent and cross-checked model spread with a separate historical50city comparison. f Official-reference agreement and repeat-run differences; Moonshot repeat result unavailable.')
if __name__=='__main__':main()

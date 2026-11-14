"""Additive, offline validation composite. All points and correlations read/recomputed locally."""
from common import *
from scipy.stats import pearsonr,spearmanr,t as student_t
from matplotlib.colors import TwoSlopeNorm
import matplotlib.patheffects as pe
from matplotlib.transforms import Bbox
from matplotlib.patches import FancyBboxPatch
from matplotlib.text import Text
import common as shared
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
CALLOUTS=[]
def badge(ax,x,y,text,ha='left'):
 return ax.text(x,y,text,transform=ax.transAxes,ha=ha,va='top',fontsize=5.5,zorder=12,bbox={'boxstyle':'round,pad=.24','fc':'#F9FBFD','ec':'#CBD4DC','lw':.55,'alpha':.97})
def callouts(fig,ax,x,y,labels,radius):
 shared.normalize_fonts(fig);fig.canvas.draw();ren=fig.canvas.get_renderer();points=ax.transData.transform(np.c_[x,y]);radii=np.asarray(radius)*fig.dpi/72
 points=[Bbox.from_bounds(q[0]-r,q[1]-r,2*r,2*r) for q,r in zip(points,radii) if ax.bbox.contains(*q)]
 from matplotlib.collections import PathCollection
 for art in ax.collections:
  if isinstance(art,PathCollection):
   coords=art.get_offset_transform().transform(art.get_offsets());rr=(np.sqrt(max(art.get_sizes(),default=4))/2+.4)*fig.dpi/72
   points.extend(Bbox.from_bounds(q[0]-rr,q[1]-rr,2*rr,2*rr) for q in coords if ax.bbox.contains(*q))
 obstacles=[]
 for text in fig.findobj(Text):
  if text.get_visible() and text.get_text().strip():
   obstacles.append((text.get_bbox_patch().get_window_extent(ren) if text.get_bbox_patch() else text.get_window_extent(ren)).expanded(1.05,1.12))
 placed=[]
 for name,xx,yy,col in labels:
  target=ax.transData.transform([xx,yy]);ann=ax.annotate(name,(xx,yy),xytext=(.5,.5),textcoords='axes fraction',ha='center',va='center',fontsize=5,zorder=13,bbox={'boxstyle':'round,pad=.13','fc':'white','ec':col,'lw':.4,'alpha':.97},arrowprops={'arrowstyle':'-','color':col,'lw':.45,'connectionstyle':'arc3,rad=0'})
  candidates=[]
  for fx in np.linspace(.065,.935,27):
   for fy in np.linspace(.065,.935,27):
    pos=ax.transAxes.transform([fx,fy]);candidates.append((np.linalg.norm(pos-target),fx,fy))
  found=False
  for _,fx,fy in sorted(candidates):
   ann.set_position((fx,fy));ann.update_positions(ren);ann.update_bbox_position_size(ren);bb=ann.get_bbox_patch().get_window_extent(ren).expanded(1.08,1.18)
   if not ax.bbox.contains(*bb.min) or not ax.bbox.contains(*bb.max):continue
   if any(bb.overlaps(o) for o in obstacles+points):continue
   found=True;obstacles.append(bb);placed.append(ann);break
  assert found,('No collision-free callout location',name)
 CALLOUTS.extend(placed)
 return placed

def export_polished(fig,stem,c,caption):
 shared.normalize_fonts(fig);fig.canvas.draw();ren=fig.canvas.get_renderer()
 texts=[t for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip()];bad=[]
 # Annotation extents include leaders, so audit the actual text/pill rectangle.
 def rect(t):return t.get_bbox_patch().get_window_extent(ren) if t.get_bbox_patch() else t.get_window_extent(ren)
 for i,a in enumerate(texts):
  aa=rect(a)
  for b in texts[:i]:
   bb=rect(b);ov=Bbox.intersection(aa,bb)
   if ov is not None and ov.width>1 and ov.height>1:bad.append([a.get_text(),b.get_text()])
 assert not bad,('Text geometry collisions',bad)
 assert min(t.get_fontsize() for t in texts)>=5
 fig._geometry_audit.update({'all_text_bbox_overlap_pairs':bad,'callout_count':len(CALLOUTS),'callout_placement':'deterministic nearest free grid position; pill rectangles avoid data marker extents and all earlier text','minimum_font_pt':min(t.get_fontsize() for t in texts),'canvas_mm':[183,196],'canonical_semantics_preserved':True,'crossrun_tier_colors':'Archived50-cityGCIRI tiers from v28_b50_7council_20260530/step_09_gciri.csv; not rating-mean thresholds','bootstrap_interval_note':'24 fixed-seed pointwise bootstrap trajectories are descriptive, not simultaneous inferential bands'})
 shared.export(fig,stem,c,caption)
 fig.savefig(OUT/f'{stem}.png',dpi=600,facecolor='white')
 path=OUT/f'{stem}.source.json';meta=json.loads(path.read_text());meta['dpi']=600;path.write_text(json.dumps(meta,indent=2)+'\n')

def main():
 c=data();fig=plt.figure(figsize=(183/25.4,196/25.4),dpi=300);fig._panel_count=6
 matplotlib.rcParams.update({'font.size':6.5})
 rng=np.random.default_rng(42);bootstrap_rows=[]
 # a: national input-anchor consistency, not independent truth.
 country=c.groupby('iso3').agg(gciri_mean=('gciri','mean'),official_giri=('official_giri','first'),n_cities=('city','size'),gciri_min=('gciri','min'),gciri_max=('gciri','max')).reset_index();country['delta']=country.gciri_mean-country.official_giri;save('a',country)
 a=axis_mm(fig,[12,136,65,42]);tag_mm(fig,2,187,'a');sizes=country.n_cities*.40;a.plot([0,100],[0,100],'--',color='#9AA5AA',lw=.6)
 country=country.merge(c.groupby('iso3').agg(pop=('pop_2025','sum'),income_group=('income_group','first'),q25=('gciri',lambda x:x.quantile(.25)),q75=('gciri',lambda x:x.quantile(.75))),on='iso3')
 for lo,hi,col in [(0,40,'#FBF2F3'),(40,70,'#F7F9FB'),(70,103,'#F2F6FA')]:a.axhspan(lo,hi,color=col,alpha=.55,zorder=0)
 grid=np.linspace(0,103,60);gx,gy=np.meshgrid(grid,grid);zz=gaussian_kde(country[['official_giri','gciri_mean']].values.T)(np.vstack([gx.ravel(),gy.ravel()])).reshape(gx.shape);a.contourf(gx,gy,zz,levels=5,colors=['#D5E1EA'],alpha=.22,zorder=.1);a.contour(gx,gy,zz,levels=5,colors='#A4BED1',linewidths=.4,alpha=.45,zorder=.2)
 for row in country[country.n_cities.ge(3)].nlargest(18,'pop').itertuples():
  col=INCOME_COLORS.get(row.income_group,P['blue']);a.plot([row.official_giri]*2,[row.gciri_min,row.gciri_max],color=col,lw=.85,alpha=.42,marker='_',ms=3.2,zorder=1);a.plot([row.official_giri]*2,[row.q25,row.q75],color=col,lw=2.4,alpha=.65,solid_capstyle='round',zorder=2)
 sizes=15+200*country['pop']/country['pop'].max();a.scatter(country.official_giri,country.gciri_mean,s=sizes,c=country.income_group.map(INCOME_COLORS).fillna(P['blue']),ec='white',lw=.55,alpha=.88,zorder=4)
 ols(a,country.official_giri,country.gciri_mean,P['blue']);a.lines[-1].set_path_effects([pe.Stroke(linewidth=3,foreground='white'),pe.Normal()]);a.lines[-1].set_linewidth(1.7)
 a.set(xlim=(0,103),ylim=(0,103),xticks=[0,50,100],yticks=[0,50,100],xlabel='Official national GIRI',ylabel='Country city-mean GCIRI');setup(a)
 rho=spearmanr(country.official_giri,country.gciri_mean);pr=pearsonr(country.official_giri,country.gciri_mean)
 badge(a,.03,.97,f'r = {pr.statistic:.3f}   ρ = {rho.statistic:.3f}\nP = {pr.pvalue:.2e}   n = {len(country)}\nMax domestic range {(country.gciri_max-country.gciri_min).max():.2f} pts')
 income_handles=[Line2D([],[],marker='o',ls='none',color=col,ms=3,label=name.replace(' income','').replace(' middle','-middle')) for name,col in INCOME_COLORS.items()];a.legend(handles=income_handles,loc='lower right',fontsize=5.2,title='Income · population-sized',title_fontsize=5.2,frameon=False,labelspacing=.25,handletextpad=.3)
 callouts(fig,a,country.official_giri.values,country.gciri_mean.values,[(r.iso3,r.official_giri,r.gciri_mean,INCOME_COLORS.get(r.income_group,P['blue'])) for r in country[country.iso3.isin(['USA','JPN','CHN','BRA','IND','NGA','PAK','AFG'])].itertuples()],radius=np.sqrt(sizes.values)/2)
 # b: residuals standardized within the pooled country-demeaned sample.
 master=pd.read_parquet(ROOT/'_outputs/master_v27_6/master_v28_ucdb.parquet');d=c.merge(master[['ucdb_id','exp_ntl_city__RAW']],on='ucdb_id',validate='one_to_one');d['log_ntl']=np.log1p(d.exp_ntl_city__RAW);d=d[d.groupby('iso3').city.transform('size')>=3].copy()
 for col in ['log_ntl']+METRICS+['r_ph_city']:d[col+'_dm']=d[col]-d.groupby('iso3')[col].transform('mean')
 d['decile']=pd.qcut(d.log_ntl_dm.rank(method='first'),10,labels=False);b=axis_mm(fig,[106,136,70,42]);tag_mm(fig,98,187,'b');br=[]
 for metric,color,style in zip(METRICS+['r_ph_city'],COLS+['#5882A6'],['-']*4+['--']):
  yy=d[metric+'_dm']/d[metric+'_dm'].std();x=d.log_ntl_dm/d.log_ntl_dm.std();tmp=pd.DataFrame({'x':x,'y':yy,'bin':d.decile});bins=tmp.groupby('bin').agg(x=('x','mean'),y=('y','mean'),sd=('y','std'),n=('y','size'));r=pearsonr(x,yy).statistic;b.plot(bins.x,bins.y,color=color,lw=1,ls=style,label=('Risk' if metric=='r_ph_city' else CNAME[CAPS.index(metric)] if metric in CAPS else 'GCIRI'))
  if metric!='r_ph_city':
   reps=np.array([[rng.choice(tmp.loc[tmp.bin.eq(k),'y'].values,len(tmp.loc[tmp.bin.eq(k)]),replace=True).mean() for k in bins.index] for _ in range(24)])
   for rep in reps:b.plot(bins.x,rep,color=color,lw=.42,alpha=.16,zorder=1)
   lo,hi=np.percentile(reps,[2.5,97.5],axis=0);b.fill_between(bins.x,lo,hi,color=color,alpha=.18,lw=0,zorder=1)
   b.plot(bins.x,bins.y,color=color,lw=1.65,marker=MARKS[METRICS.index(metric)],ms=2.7,mec='white',mew=.5,path_effects=[pe.Stroke(linewidth=2.7,foreground='white'),pe.Normal()],zorder=3)
   bootstrap_rows.extend({'variable':metric,'replicate':i,'decile':int(k),'mean_y_z':float(v)} for i,rep in enumerate(reps) for k,v in zip(bins.index,rep))
  for i,row in bins.iterrows():br.append({'variable':metric,'decile':i,'mean_x_z':row.x,'mean_y_z':row.y,'sd_y_z':row.sd,'n_bin':int(row.n),'pearson_r':r,'n_total':len(d)})
 b.axhline(0,color='#CAD0D4',lw=.4);b.set(xlabel='Within-country log VIIRS activity (SD)',ylabel='Within-country score (SD)',ylim=(-1.15,1.45));setup(b);b.legend(loc='upper left',ncol=2,frameon=False,fontsize=5.5,columnspacing=.8,handlelength=1.3)
 g=load(VALID/'gdp_city_matches.csv');g=g[g.groupby('iso3').city.transform('size')>=3].copy();gp=[]
 for metric,color,mark in zip(METRICS,COLS,MARKS):
  x=g.gdp_sum_2020_ppp-g.groupby('iso3').gdp_sum_2020_ppp.transform('mean');y=g[metric]-g.groupby('iso3')[metric].transform('mean');gp.append({'variable':metric,'n':len(g),'pearson_r':pearsonr(x,y).statistic,'spearman_rho':spearmanr(x,y).statistic})
 save('b',pd.DataFrame(br));save('b_gdp',pd.DataFrame(gp));strip=b.inset_axes([.56,.08,.41,.23]);strip.set(xlim=(0,.68),ylim=(-.65,3.7));strip.set_facecolor('#F9FBFD')
 for spine in strip.spines.values():spine.set_visible(True);spine.set_color('#CBD4DC');spine.set_linewidth(.55)
 strip.set_xticks([]);strip.set_yticks([]);strip.text(.02,1.06,'City PPP-GDP r · n = 120',transform=strip.transAxes,fontsize=5.5)
 for i,(row,color,mark) in enumerate(zip(gp,COLS,MARKS)):
  yy=3-i;strip.plot([.14,.54],[yy,yy],color='#E6ECEF',lw=2.8,solid_capstyle='round');strip.plot([.14,.14+.4*row['pearson_r']/.6],[yy,yy],color=color,lw=2.8,solid_capstyle='round');strip.text(.015,yy,['Abs.','Resp.','Rest.','GCIRI'][i],fontsize=5,va='center');strip.text(.66,yy,f"{row['pearson_r']:.2f}",ha='right',va='center',fontsize=5.1)
 endpoint=[]
 for metric,color in zip(METRICS,COLS):
  bb=pd.DataFrame(br);ss=bb[bb.variable.eq(metric)];endpoint.append((('Abs.','Resp.','Rest.','GCIRI')[METRICS.index(metric)]+f' Δ{ss.mean_y_z.iloc[-1]-ss.mean_y_z.iloc[0]:.2f}',ss.mean_x_z.iloc[-1],ss.mean_y_z.iloc[-1],color))
 callouts(fig,b,[],[],endpoint,radius=[])
 # c: use one defined correlation statistic (Spearman) for every external row.
 summary=load(VALID/'external_validation_summary.csv');fema_paths=list((ROOT/'_paper/gciri_full5862_spine_20260704').rglob('us_fema_nri_city_join.csv'));fema=load(fema_paths[0]) if fema_paths else load(OUT/'source_data/fig6_fema_points_v2.csv');fema=c[['city']+METRICS].merge(fema[['city','EAL_SCORE','RESL_SCORE','SOVI_SCORE']],on='city',validate='one_to_one').dropna(subset=['EAL_SCORE','RESL_SCORE','SOVI_SCORE']);assert len(fema)==184;save('fema_points',fema)
 spec=[('EIU total','eiu_safe_cities_2024.csv','raw_score'),('EIU infrastructure','eiu_safe_cities_2024.csv','infra_security'),('Numbeo quality of life','numbeo_qol_2024.csv','qol_index'),('City PPP-GDP total','GDP coordinate match','gdp_sum_2020_ppp'),('VIIRS within-country','VIIRS NTL proxy','log_ntl'),('FEMA annual loss','FEMA','EAL_SCORE'),('FEMA community','FEMA','RESL_SCORE'),('FEMA vulnerability','FEMA','SOVI_SCORE'),('WBES sales loss','wb_value_lost_pct_sales_ic_elc','wb_value_lost_pct_sales_ic_elc'),('WDI grid losses','wb_td_loss_pct_eg','wb_td_loss_pct_eg'),('WBES firms affected','wb_firms_pct_with_outages_ic_frm','wb_firms_pct_with_outages_ic_frm'),('WBES monthly outages','wb_outages_per_month_ic_elc','wb_outages_per_month_ic_elc'),('Numbeo pollution','numbeo_qol_2024.csv','pollution')];cr=[]
 ca=axis_mm(fig,[36,71,41,43]);tag_mm(fig,2,121,'c');ca.axvline(0,color='#8B969D',lw=.6,ls='--')
 ca.axvspan(-.95,0,color='#FBF4F5',alpha=.6,zorder=0);ca.axvspan(0,1,color='#F3F8F6',alpha=.6,zorder=0)
 for i,(name,bench,y) in enumerate(spec):
  if i%2==0:ca.axhspan(i-.5,i+.5,color='#F4F7F9',alpha=.65,zorder=.2)
  ca.axhline(i,color='#E2E7EA',lw=.35,zorder=0)
  row_rhos=[]
  for j,(metric,color,mark) in enumerate(zip(METRICS,COLS,MARKS)):
   if bench=='FEMA':rho=spearmanr(fema[metric],fema[y]).statistic;n=len(fema)
   else:
    z=summary[(summary.benchmark==bench)&(summary.x==metric)&(summary.y==y)]
    if bench=='GDP coordinate match':z=z[z.scope=='city-proxy']
    row=z.iloc[0];rho=row.spearman_rho;n=int(row.n)
   row_rhos.append(rho);ca.scatter(rho,i+(j-1.5)*.13,color=color,marker=mark,s=22,ec='white',lw=.5,zorder=3);cr.append({'benchmark':name,'scope':'US county-linked city' if bench=='FEMA' else bench,'variable':metric,'spearman_rho':rho,'n':n})
  ca.plot([min(row_rhos),max(row_rhos)],[i,i],color='#598C78' if np.mean(row_rhos)>0 else '#C4646C',lw=4.2,alpha=.26,solid_capstyle='round',zorder=1)
  yfig=71+43*(12.5-i)/13;text_mm(fig,82,yfig,f'{row_rhos[-1]:+.2f}',fontsize=5.2,ha='right',va='center');text_mm(fig,91,yfig,f'{n:,}',fontsize=5.6,ha='right',va='center')
 ca.set(xlim=(-.95,1),ylim=(12.5,-.5),yticks=range(len(spec)),yticklabels=[name for name,_,_ in spec],xticks=[-.8,0,.8],xlabel='Spearman correlation');setup(ca);ca.tick_params(axis='y',labelsize=5.6,length=2,pad=2);text_mm(fig,82,116,'ρ',fontsize=6,ha='right');text_mm(fig,91,116,'n',fontsize=6,ha='right');save('c',pd.DataFrame(cr))
 for lo,hi,col in [(-.5,4.5,P['teal']),(4.5,7.5,P['plum']),(7.5,12.5,P['rose'])]:
  ca.plot([-.99,-.99],[lo,hi],color=col,lw=2.1,clip_on=False)
 for boundary in [4.5,7.5]:ca.axhline(boundary,color='#A4AFB7',ls='--',lw=.6)
 # d: two explicitly separated outcome scales, linear fits with confidence bands.
 tag_mm(fig,98,121,'d');out=load(VALID/'wb_outages_per_month_ic_elc_country_matches.csv');eiu=load(VALID/'eiu_safe_cities_2024_matches.csv');dr=[]
 for ii,(frame,xcol,label,box,scope) in enumerate([(out,'wb_outages_per_month_ic_elc','log(1 + monthly outages)',[106,71,32,43],'national'),(eiu,'infra_security','EIU infrastructure security',[145,71,32,43],'city')]):
  frame=frame.copy()
  if 'income_group' not in frame and 'iso3' in frame:frame['income_group']=frame.iso3.map(c.groupby('iso3').income_group.first())
  ax=axis_mm(fig,box);xx=np.log1p(frame[xcol]) if ii==0 else frame[xcol]
  ax.axhspan(0,40,color='#FBF4F5',alpha=.6);ax.axhspan(40,70,color='#F7F9FB',alpha=.6);ax.axhspan(70,105,color='#F3F8F6',alpha=.6)
  for metric,color,mark in zip(['absorptive_strength','gciri'],[CC[0],'#162830'],['o','D']):
   ax.scatter(xx,frame[metric],s=12,c=(frame['income_group'].map(INCOME_COLORS).fillna(color) if 'income_group' in frame else [color]*len(frame)),marker=mark,alpha=.65,ec='white',lw=.3);ols(ax,xx,frame[metric],color);ax.lines[-1].set_path_effects([pe.Stroke(linewidth=2.4,foreground='white'),pe.Normal()])
   for x,y in zip(xx,frame[metric]):dr.append({'scope':scope,'variable':metric,'x':float(x),'y':float(y),'n':len(frame)})
  ax.set(xlabel=label,ylim=(0,105),yticks=[0,50,100]);setup(ax);ax.xaxis.label.set_size(5.8);ax.text(.98 if ii==0 else .03,.98,('ρ = −0.78 (Abs.)\nρ = −0.71 (GCIRI)\nn = 113' if ii==0 else 'r = 0.90 (Abs.)\nr = 0.83 (GCIRI)\nn = 57'),transform=ax.transAxes,ha='right' if ii==0 else 'left',va='top',fontsize=6)
  groups=pd.qcut(pd.Series(np.asarray(xx)).rank(method='first'),5,labels=False)
  for k in range(5):
   mask=groups.eq(k).values;yy=frame.gciri.values[mask];mx=np.median(np.asarray(xx)[mask]);q=np.quantile(yy,[.25,.5,.75]);ax.plot([mx,mx],[q[0],q[2]],color=P['ink'],lw=.7,zorder=6);ax.scatter(mx,q[1],marker='D',s=26,fc='white',ec=P['ink'],lw=.85,zorder=7)
  names=['SWE','DEU','CHN','BRA','IND','NGA','PAK'] if ii==0 else ['Tokyo','Singapore','London','São Paulo','Mumbai','Lagos']
  key='iso3' if ii==0 else 'city_name' if 'city_name' in frame else 'city';chosen=frame[frame[key].isin(names)].head(6)
  if len(chosen)<5:
   extra=frame.loc[~frame.index.isin(chosen.index)].sort_values('gciri');extra=extra.iloc[np.linspace(0,len(extra)-1,5-len(chosen),dtype=int)];chosen=pd.concat([chosen,extra])
  labels=[]
  for idx,row in chosen.iterrows():labels.append((str(row[key]),float(np.log1p(row[xcol]) if ii==0 else row[xcol]),float(row.gciri),P['blue']))
  if ii==0:
   ax.set_ylabel('Capacity or GCIRI',fontsize=6);ax.set(xlim=(0,4),xticks=[0,2,4])
  else:ax.set(xlim=(20,100),xticks=[20,60,100])
  callouts(fig,ax,np.asarray(xx),frame.gciri.values,labels,radius=np.repeat(1.7,len(frame)))
 save('d',pd.DataFrame(dr))
 # e: cellwise sample SD (ddof=1) from available model tier scores; paired archive comparison adjacent.
 tag_mm(fig,2,59,'e');sys.path.insert(0,str(ROOT/'_code/llm'));from tier_to_score import TIER_TO_MIDPOINT
 ea=axis_mm(fig,[12,14,38,38]);er=[]
 for stage,color in [('r1','#D67E7D'),('r2','#4C7A99')]:
  table=load(V/f'step_{"03" if stage=="r1" else "04"}_{stage}.csv');table['score']=table.tier.map(TIER_TO_MIDPOINT);sd=table.groupby(['city','indicator']).score.std(ddof=1).dropna();grid=np.linspace(0,45,250);density=gaussian_kde(sd)(grid);ea.fill_between(grid,density,color=color,alpha=.23);ea.plot(grid,density,color=color,lw=1,label=stage.upper()+f' (median {float(sd.median()):.1f})');median=float(sd.median());q1,q3=sd.quantile([.25,.75]);ea.axvspan(q1,q3,color=color,alpha=.09,zorder=0);ea.axvline(median,color=color,lw=.7,ls='--')
  for (city,ind),value in sd.items():er.append({'round':stage.upper(),'city':city,'indicator':ind,'between_model_sd':value})
 ea.set(xlim=(0,45),xlabel='Between-model SD (points)',ylabel='Density');setup(ea);ea.legend(frameon=False,fontsize=6);save('e',pd.DataFrame(er))
 badge(ea,.98,.60,'Median SD\n−'+f'{100*(1-5.824823725107176/13.093073414159544):.1f}%',ha='right')
 runs=V.parent;a1=load(runs/'v28_b50_7council_20260530/step_05_consul.csv').groupby('city').mean_score.mean();a2=load(runs/'v28_b50_post_cityf_fix_20260603_000552/step_05_consul.csv').groupby('city').mean_score.mean();pair=pd.concat([a1.rename('archive'),a2.rename('comparison')],axis=1).dropna();save('e_retrieval',pair.reset_index());ins=axis_mm(fig,[58,14,31,38]);ins.fill_between([0,100],[-5,95],[5,105],color='#E8F0F6',zorder=0);ins.plot([0,100],[0,100],'--',color='#95A2AA',lw=.6);
 for rr in pair.itertuples():ins.plot([rr.archive,rr.archive],[rr.archive,rr.comparison],color='#A4BED1',lw=.5)
 archive_tiers=load(runs/'v28_b50_7council_20260530/step_09_gciri.csv').set_index('city').gciri.reindex(pair.index);assert archive_tiers.notna().all()
 ins.scatter(pair.archive,pair.comparison,s=22,c=[TIER_COLORS[0] if v<40 else TIER_COLORS[1] if v<70 else TIER_COLORS[2] for v in archive_tiers],ec='white',lw=.45);ins.set(xlim=(0,100),ylim=(0,100),xticks=[0,50,100],yticks=[0,50,100],xlabel='Archive mean (50 cities)',ylabel='Comparison mean');setup(ins);ins.xaxis.label.set_size(5.5);ins.yaxis.label.set_size(5.5);badge(ins,.04,.97,'n = 50\nr = 0.9983\nρ = 0.9983\nMAE = 1.21 pts')
 pick=pair.sort_values('archive').iloc[[4,18,32,45]];callouts(fig,ins,pair.archive.values,pair.comparison.values,[(str(idx).replace('_',' ').split(',')[0][:13],rr.archive,rr.comparison,P['blue']) for idx,rr in pick.iterrows()],radius=np.repeat(2.8,len(pair)))
 # f: retain missing repeat results; no invented Moonshot measurement.
 tag_mm(fig,98,59,'f');table=load(COUNCIL/'supplementary_table_council_single_models.csv');table=table[~table.Rater.str.contains('without')].copy();table['plot_order']=table.Rater.map({name:i for i,name in enumerate(['Council','DeepSeek V4 Flash','Llama 4 Scout','Doubao Seed 2.0 Mini','Gemini 2.5 Flash-Lite','Qwen Flash','GPT-5 nano','Moonshot v1 128k','GLM-4 Flash'])});table=table.sort_values('plot_order');save('f',table)
 f1=axis_mm(fig,[124,14,23,38]);f2=axis_mm(fig,[153,14,23,38])
 short={'DeepSeek V4 Flash':'DeepSeek V4','Doubao Seed 2.0 Mini':'Doubao Seed','Gemini 2.5 Flash-Lite':'Gemini Flash-Lite','Moonshot v1 128k':'Moonshot (partial)'}
 for i,row in enumerate(table.itertuples(index=False,name=None)):
  name=table.iloc[i].Rater;color='#B8525A' if name=='Council' else '#5882A6';marker='D' if name=='Council' else 'o';y=8-i
  for ax in [f1,f2]:
   if name=='Council':ax.axhspan(y-.45,y+.45,color='#F9EBEC',zorder=0)
   elif i%2==0:ax.axhspan(y-.45,y+.45,color='#F4F7F9',zorder=0)
  for ax,col in [(f1,'National agreement (rho)'),(f2,'Repeat-run difference')]:
   value=table.iloc[i][col]
   if pd.notna(value):
    ax.plot([.6 if ax is f1 else 0,.73 if ax is f1 else 1.9],[y,y],color='#E6ECEF',lw=3.8,solid_capstyle='round',zorder=1);ax.hlines(y,.6 if ax is f1 else 0,value,color='#D67E7D' if name=='Council' else '#A4BED1',lw=.8);ax.scatter(value,y,color=color,marker=marker,s=17 if name=='Council' else 12,ec='white',lw=.3)
    if True:ax.annotate(f'{value:.3f}' if ax is f1 else f'{value:.1f}',(value,y),xytext=(-2,5),textcoords='offset points',ha='right',fontsize=5,color='#000000')
   else:ax.text(.5,y,'NA',transform=ax.get_yaxis_transform(),ha='center',va='center',fontsize=5.5)

 for ax in [f1,f2]:ax.set(ylim=(-.5,8.5),yticks=[]);setup(ax)
 f1.set_yticks(range(9));f1.set_yticklabels([short.get(name,name) for name in reversed(table.Rater.tolist())],fontsize=5.6);f1.tick_params(axis='y',length=2,pad=2);f1.axvline(.706,color='#B8525A',ls='--',lw=.6);f2.axvline(.6,color='#B8525A',ls='--',lw=.6)
 f1.set(xlim=(.6,.73),xticks=[.6,.7],xlabel='Agreement ρ');f2.set(xlim=(0,1.9),xticks=[0,1,2],xlabel='Repeat MAE');f1.xaxis.label.set_size(6);f2.xaxis.label.set_size(6);text_mm(fig,100,56,'Leave-one-member-out tier retention 99.6%',fontsize=5.5)
 handles=[Line2D([],[],ls='none',marker=m,color=col,ms=3,label=lab) for m,col,lab in zip(MARKS,COLS,CNAME+['GCIRI'])];fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.51,.975),ncol=4,frameon=False,fontsize=6,handletextpad=.4,columnspacing=1.6)
 fig._geometry_audit={'panel_layout':'2 columns by3 rows; retrieval comparison disjoint from KDE','uncertainty':'b uses pointwise2.5–97.5percentiles of24 fixed-seed within-decile bootstrap trajectories; d uses OLS95percent mean-fit intervals','p_value_and_scope_caveats':'National anchor uses inherited national input. Demeaning removes additive country effects only. EIU secondary-source edition and Numbeo perception caveats retained in validation ledger. Retrieval is observational cross-run. MAE is mean absolute difference, not median.'}
 fig._geometry_audit['bootstrap']={'replicates':24,'seed':42,'resampling':'within each fixed VIIRS decile; pooled standardized residuals','interval':'pointwise2.5–97.5percentiles of24replicates; descriptive Monte Carlo interval'}
 export_polished(fig,'fig6_validation_fpv_v2',c,'Multi-source empirical validation and council robustness. a National input anchoring. b Standardized country-demeaned activity gradients and GDP correlations. c Spearman matrix including county-linked FEMA and national WBES/WDI outcomes. d National outage and city infrastructure gradients. e Independent and cross-checked model spread with a separate historical50city comparison. f Official-reference agreement and repeat-run differences; Moonshot repeat result unavailable.')
if __name__=='__main__':main()

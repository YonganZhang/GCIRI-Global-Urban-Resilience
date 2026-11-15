"""Additive, offline validation composite. All points and correlations read/recomputed locally."""
from common import *

# Epoch38 permits figure styling only; historical source CSVs are immutable.
def source(stem,frame):
 path=OUT/'source_data'/f'{stem}_v2.csv'
 assert path.is_file(),('Unapproved new source table',str(path))
 assert path.read_bytes()==frame.to_csv(index=False).encode('utf-8'),('Frozen source data differ',str(path))
 return path.name

from scipy.stats import pearsonr,spearmanr,t as student_t
from matplotlib.colors import TwoSlopeNorm,LinearSegmentedColormap,to_hex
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
LEADER_SEGMENTS=[]
LEADER_ROUTE_FALLBACKS=[]
def badge(ax,x,y,text,ha='left'):
 return ax.text(x,y,text,transform=ax.transAxes,ha=ha,va='top',fontsize=5.5,zorder=12,bbox={'boxstyle':'round,pad=.24','fc':'#F9FBFD','ec':'#CBD4DC','lw':.55,'alpha':.97})
def segment_hits_box(p0,p1,box):
 if max(p0[0],p1[0])<box.x0 or min(p0[0],p1[0])>box.x1 or max(p0[1],p1[1])<box.y0 or min(p0[1],p1[1])>box.y1:return False
 return bool(box.contains(*p0) or box.contains(*p1) or MPath([p0,p1]).intersects_bbox(box,filled=False))

def segments_cross(a,b,c,d):
 # Strict interior segment intersection; a shared endpoint is not an X crossing.
 def side(p,q,r):
  u=np.asarray(q)-p;v=np.asarray(r)-p;return float(u[0]*v[1]-u[1]*v[0])
 return side(a,b,c)*side(a,b,d)<-1e-7 and side(c,d,a)*side(c,d,b)<-1e-7

def _place_callouts(fig,ax,x,y,labels,radius,fontsize=5.3):
 from matplotlib.collections import PathCollection
 from matplotlib.patches import ConnectionPatch
 shared.normalize_fonts(fig);fig.canvas.draw();ren=fig.canvas.get_renderer();points=ax.transData.transform(np.c_[x,y]);radii=np.asarray(radius)*fig.dpi/72
 points=[Bbox.from_bounds(q[0]-r,q[1]-r,2*r,2*r) for q,r in zip(points,radii) if ax.bbox.contains(*q)]
 for art in ax.collections:
  if isinstance(art,PathCollection):
   coords=art.get_offset_transform().transform(art.get_offsets());rr=(np.sqrt(max(art.get_sizes(),default=4))/2+.4)*fig.dpi/72
   points.extend(Bbox.from_bounds(q[0]-rr,q[1]-rr,2*rr,2*rr) for q in coords if ax.bbox.contains(*q))
 obstacles=[]
 for txt in fig.findobj(Text):
  if txt.get_visible() and txt.get_text().strip():obstacles.append((txt.get_bbox_patch().get_window_extent(ren) if txt.get_bbox_patch() else txt.get_window_extent(ren)).expanded(1.05,1.12))
 placed=[]
 for name,xx,yy,col in labels:
  target=ax.transData.transform([xx,yy]);ann=ax.annotate(name,(xx,yy),xytext=(.5,.5),textcoords='axes fraction',ha='center',va='center',fontsize=fontsize,zorder=13,bbox={'boxstyle':'round,pad=.10' if getattr(ax,'_phase',False) else 'round,pad=.18','fc':'#090E16' if getattr(ax,'_offshore',False) else 'white','ec':'none','lw':0,'alpha':.60 if getattr(ax,'_offshore',False) else .88})
  if getattr(ax,'_offshore',False):ann.set_color('white');ann.set_gid('white_text')
  candidates=[]
  for fx in np.linspace(.045,.955,51) if getattr(ax,'_phase',False) else np.linspace(.065,.935,27):
   for fy in np.linspace(.045,.955,51) if getattr(ax,'_phase',False) else np.linspace(.065,.935,27):
    pos=ax.transAxes.transform([fx,fy])
    if getattr(ax,'_offshore',False):
     q=ax.transData.inverted().transform(pos);lon,lat=ccrs.PlateCarree().transform_point(*q,ax.projection)
     from shapely.geometry import Point
     if geography().geometry.contains(Point(lon,lat)).any():continue
    candidates.append((np.linalg.norm(pos-target),fx,fy))
  fallback=None;chosen=None
  for dist,fx,fy in sorted(candidates):
   ann.set_position((fx,fy));ann.update_positions(ren);ann.update_bbox_position_size(ren);bb=ann.get_bbox_patch().get_window_extent(ren).expanded(1.08,1.18)
   if not ax.bbox.contains(*bb.min) or not ax.bbox.contains(*bb.max):continue
   if getattr(ax,'_offshore',False):
    boundary=ax.patch.get_transform().transform_path(ax.patch.get_path());corners=np.array([[bb.x0,bb.y0],[bb.x0,bb.y1],[bb.x1,bb.y0],[bb.x1,bb.y1]])
    if not boundary.contains_points(corners).all():continue
   if any(bb.overlaps(o) for o in obstacles+points):continue
   pos=ax.transAxes.transform([fx,fy]);cross=sum(segment_hits_box(pos,target,o) for o in obstacles)+sum(segment_hits_box(p0,p1,bb) for p0,p1 in LEADER_SEGMENTS)
   if not getattr(ax,'_phase',False):cross+=sum(segments_cross(pos,target,p0,p1) for p0,p1 in LEADER_SEGMENTS)
   if fallback is None or cross<fallback[0]:fallback=(cross,dist,fx,fy)
   if cross==0:chosen=(fx,fy);break
  if chosen is None:
   assert fallback is not None,('No collision-free callout location',name)
   cross,_,fx,fy=fallback;chosen=(fx,fy);LEADER_ROUTE_FALLBACKS.append({'label':name,'hidden_intersections':int(cross)})
  fx,fy=chosen;ann.set_position(chosen);ann.update_positions(ren);ann.update_bbox_position_size(ren);bb=ann.get_bbox_patch().get_window_extent(ren).expanded(1.08,1.18);obstacles.append(bb)
  # Separate artists guarantee that every leader is below every opaque pill/text,
  # including later labels. ConnectionPatch recomputes transforms at PNG/PDF DPI.
  line=ConnectionPatch(xyA=chosen,coordsA=ax.transAxes,xyB=(xx,yy),coordsB=ax.transData,axesA=ax,axesB=ax,arrowstyle='-',color=col,lw=.60,shrinkB=2,zorder=8,clip_on=True)
  ax.add_artist(line);ann._leader_artist=line;LEADER_SEGMENTS.append((ax.transAxes.transform(chosen),target));placed.append(ann)
 CALLOUTS.extend(placed)
 return placed

def callouts(fig,ax,x,y,labels,radius,fontsize=5.3):
 if getattr(ax,'_phase',False):return _place_callouts(fig,ax,x,y,labels,radius,fontsize)
 initial=set(ax.get_children());counts=(len(CALLOUTS),len(LEADER_SEGMENTS),len(LEADER_ROUTE_FALLBACKS));labels=list(labels);rng=np.random.default_rng(37)
 orders=[labels]+[[labels[i] for i in rng.permutation(len(labels))] for _ in range(40)]
 for attempt,order in enumerate(orders):
  if any(v[0]=='IND' for v in order):order=sorted(order,key=lambda v:v[0]!='IND')
  try:
   placed=_place_callouts(fig,ax,x,y,order,radius,fontsize)
   accepted=len(LEADER_ROUTE_FALLBACKS)==counts[2]
  except AssertionError:accepted=False
  if accepted:
   print('Direct callouts accepted',','.join(str(v[0]) for v in order),attempt,flush=True);return placed
  for artist in set(ax.get_children())-initial:artist.remove()
  del CALLOUTS[counts[0]:];del LEADER_SEGMENTS[counts[1]:];del LEADER_ROUTE_FALLBACKS[counts[2]:]
 raise AssertionError('No all-direct arrangement for '+','.join(str(v[0]) for v in labels))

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
 targets_hidden=[]
 cards=[t for t in texts if t.get_bbox_patch() is not None]
 for ann in CALLOUTS:
  target=ann.axes.transData.transform(ann.xy)
  for card in cards:
   if card is not ann and rect(card).contains(*target):targets_hidden.append([ann.get_text(),card.get_text()])
 assert not targets_hidden,('Highlighted target hidden by badge',targets_hidden)
 fig._geometry_audit['highlighted_target_badge_occlusions']=targets_hidden
 if bad:fig.savefig(ROOT/'_tmp/epoch31_layout_preview.png',dpi=200)
 assert not bad,('Text geometry collisions',bad)
 assert min(t.get_fontsize() for t in texts)>=5
 fig._geometry_audit.update({'all_text_bbox_overlap_pairs':bad,'callout_positions':[{ 'label':t.get_text(),'target':list(t.xy),'position_axes':list(t.get_position())} for t in CALLOUTS],'callout_count':len(CALLOUTS),'leader_route_fallbacks':LEADER_ROUTE_FALLBACKS,'leader_artist_zorder':8,'pill_text_zorder':13,'leader_visible_text_overpaint':False,'callout_style':'Borderless soft backing; white text on dark map, black elsewhere.','callout_placement':'deterministic nearest free grid position; pill rectangles avoid data marker extents and all earlier text','minimum_font_pt':min(t.get_fontsize() for t in texts),'canvas_mm':list(fig.get_size_inches()*25.4),'canonical_semantics_preserved':True,'crossrun_tier_colors':'Archived50-cityGCIRI tiers from v28_b50_7council_20260530/step_09_gciri.csv; not rating-mean thresholds'})
 shared.export(fig,stem,c,caption)
 fig.savefig(OUT/f'{stem}.png',dpi=600,facecolor='white')
 path=OUT/f'{stem}.source.json';meta=json.loads(path.read_text());meta['dpi']=600;path.write_text(json.dumps(meta,indent=2)+'\n')

def density(ax,x,y,color='#9BB5C8',alpha=.35):
 xx=np.linspace(min(x),max(x),55);yy=np.linspace(min(y),max(y),55);gx,gy=np.meshgrid(xx,yy);z=gaussian_kde(np.vstack([x,y]))(np.vstack([gx.ravel(),gy.ravel()])).reshape(gx.shape)
 pos=z[z>0];levels=np.unique(np.quantile(pos,[.48,.65,.78,.89,.96,1]));ax.contourf(gx,gy,z,levels=levels,colors=[color],alpha=alpha,zorder=0);ax.contour(gx,gy,z,levels=levels,colors=color,linewidths=.45,alpha=.65,zorder=1)
def draw_phase_envelopes(fig,c,table):
 from matplotlib.patches import Ellipse,FancyArrowPatch
 ids=['council','single_deepseek-v4-flash','single_llama-4-scout-17b-16e-instruct','single_doubao-seed-2-0-mini-260215','single_gemini-2.5-flash-lite','single_qwen-flash','single_gpt-5-nano','single_moonshot-v1-128k','single_glm-4-flash']
 names=['Council','DS-V4','Llama-4','Doubao','Gem-FL','Qwen-FL','GPT-5n','Moonshot*','GLM-4F']
 colors=['#C4646C','#4C7A99','#598C78','#B57E48','#4C7A99','#4C7A99','#AD6354','#746296','#746296']
 baseline=load(COUNCIL/'variants/council/step_09_gciri.csv')[['city','gciri']].rename(columns={'gciri':'council_gciri'})
 base=c[['city','income_group']].merge(baseline,on='city',validate='one_to_one');assert len(base)==5862
 assert np.allclose(base.council_gciri.to_numpy(),c.set_index('city').gciri.reindex(base.city).to_numpy())
 loo=[];source_hashes={};source_paths={}
 for path in sorted((COUNCIL/'variants').glob('without_*/step_09_gciri.csv')):
  v=load(path)[['city','gciri']];q=base.merge(v,on='city',validate='one_to_one');assert len(q)==5862;q['delta']=q.gciri-q.council_gciri;q['variant']=path.parent.name;loo.append(q);rel=str(path.relative_to(ROOT));source_hashes[rel]=hashlib.sha256(path.read_bytes()).hexdigest()
 pooled=pd.concat(loo,ignore_index=True);assert len(loo)==8
 summaries=[];paired_counts={}
 for i,key in enumerate(ids):
  path=COUNCIL/'variants'/key/'step_09_gciri.csv';v=load(path)[['city','gciri']];q=base.merge(v,on='city',validate='one_to_one');q['gciri']=pd.to_numeric(q.gciri,errors='coerce');q=q[np.isfinite(q.gciri)].copy();q['delta']=q.gciri-q.council_gciri;paired_counts[names[i]]=len(q);rel=str(path.relative_to(ROOT));source_hashes[rel]=hashlib.sha256(path.read_bytes()).hexdigest();source_paths[key]=rel
  use=pooled if i==0 else q
  for group,mask in [('North',use.income_group.eq('High income')),('South',use.income_group.isin(INCOMES[1:]))]:
   z=use.loc[mask,'delta'];qs=z.quantile([.1,.25,.5,.75,.9]);row={'rater':table.iloc[i].Rater,'short_name':names[i],'variant':key,'cohort':group,'n_paired_cities':len(q),'n_cohort_cities':int(use.loc[mask,'city'].nunique()),'n_pooled_observations':len(z),'q10':qs.loc[.1] if len(z) else np.nan,'q25':qs.loc[.25] if len(z) else np.nan,'median':qs.loc[.5] if len(z) else np.nan,'q75':qs.loc[.75] if len(z) else np.nan,'q90':qs.loc[.9] if len(z) else np.nan,'repeat_mae':table.iloc[i]['Repeat-run difference'],'national_indicator_spearman':table.iloc[i]['National agreement (rho)'],'indicator_south_minus_north_tilt':table.iloc[i]['South tilt'],'summary_kind':'Pooled city differences across 8 leave-one-member-out variants' if i==0 else 'Single-model city differences','source':rel if i else rel+' | '+ ' | '.join(str(p.relative_to(ROOT)) for p in sorted((COUNCIL/'variants').glob('without_*/step_09_gciri.csv')))};summaries.append(row)
 summary=pd.DataFrame(summaries);save('f_city_divergence',summary)
 assert paired_counts['Moonshot*']==0
 phase=axis_mm(fig,[99,15,35,38]);phase._phase=True;env=axis_mm(fig,[148,13,23,40]);phase.set(xlim=(-5.5,12),ylim=(.618,.735),xticks=[-5,0,5,10],yticks=[.62,.66,.70],xlabel='Indicator South tilt vs council (pts)',ylabel='National agreement ρ');setup(phase);phase.tick_params(labelsize=5,pad=1);phase.xaxis.label.set_size(5.2);phase.yaxis.label.set_size(5.2)
 # Qualitative visual guides only, no invented performance metric or confidence region.
 for width,height,face in [(37,.19,'#F2F6FA'),(25,.13,'#E8F0F4'),(14,.075,'#E6F0EA'),(7,.035,'#DDECE5')]:phase.add_patch(Ellipse((0,.706),width,height,facecolor=face,edgecolor='#C9D8D5',lw=.4,zorder=0))
 phase.axvline(0,color='#8E9FA8',lw=.55,ls='--',zorder=1);phase.axhline(.706,color='#B76A75',lw=.55,ls='--',zorder=1)
 # Build the envelope axes and its text before placing phase labels so all become obstacles.
 env.set(xlim=(-12,15),ylim=(-.7,8.7),xticks=[-10,0,10],yticks=range(9),yticklabels=list(reversed(['Council LOO']+names[1:])),xlabel='Model GCIRI − council (pts)');setup(env);env.tick_params(labelsize=5,length=1,pad=1);env.xaxis.label.set_size(5.2);env.axvline(0,color='#8E9FA8',lw=.6,ls='--',zorder=1);env.spines['left'].set_visible(False)
 env.legend(handles=[Line2D([],[],color='#4C7A99',lw=2,label='North'),Line2D([],[],color='#C4646C',lw=2,label='South')],loc='lower left',bbox_to_anchor=(-.10,1.025),ncol=2,frameon=False,fontsize=5,columnspacing=.55,handlelength=.65,handletextpad=.25,borderaxespad=0)
 text_mm(fig,178,59.5,'Repeat\nMAE',fontsize=5,ha='right',va='top')
 for i,name in enumerate(names):
  yy=8-i
  if i==0:env.axhspan(yy-.44,yy+.44,color='#F7EAED',zorder=0)
  elif i%2==0:env.axhspan(yy-.44,yy+.44,color='#F5F8FA',zorder=0)
  med=[]
  for group,offset,col in [('North',.14,'#4C7A99'),('South',-.14,'#C4646C')]:
   row=summary[(summary.short_name==name)&(summary.cohort==group)].iloc[0]
   if np.isfinite(row['median']):
    assert -12<=row.q25<=row['median']<=row.q75<=15
    env.plot([row.q25,row.q75],[yy+offset]*2,color=col,lw=2.5,alpha=.65,solid_capstyle='round',zorder=3);env.plot([row.q25,row.q75],[yy+offset]*2,color=col,lw=.5,solid_capstyle='round',zorder=4);env.scatter(row['median'],yy+offset,s=12,marker='D' if i==0 else 'o',color=col,ec='white',lw=.4,zorder=5);med.append((row['median'],yy+offset))
  if len(med)==2:env.plot([m[0] for m in med],[m[1] for m in med],color='#8A979E',lw=.45,zorder=2)
  if not med:env.text(1.5,yy,'NA · partial',ha='center',va='center',fontsize=5)
  val=table.iloc[i]['Repeat-run difference'];env.text(1.28,yy,f'{val:.1f}' if np.isfinite(val) else 'NA',transform=env.get_yaxis_transform(),ha='right',va='center',fontsize=5,bbox={'boxstyle':'round,pad=.12','fc':'white','ec':'none','lw':0},zorder=8)
 labels=[]
 for i,row in table.iterrows():
  xx=float(row['South tilt']);yy=float(row['National agreement (rho)']);mae=row['Repeat-run difference'];col=colors[i]
  if i:phase.add_patch(FancyArrowPatch((xx,yy),(0,.706),arrowstyle='-|>',mutation_scale=4,lw=.5,color='#829DAE',alpha=.35,connectionstyle=f'arc3,rad={.10 if i%2 else -.12}',zorder=1))
  if np.isfinite(mae):phase.scatter(xx,yy,s=70*mae,color=col,alpha=.16,ec='none',zorder=2)
  else:phase.scatter(xx,yy,s=70,facecolors='none',edgecolors=col,linestyle='--',lw=.7,zorder=2)
  phase.scatter(xx,yy,s=24 if i==0 else 12,marker='D' if i==0 else 'o',color=col,ec='white',lw=.55,zorder=4)
  labels.append((names[i],xx,yy,col))
 # Symbol key in unoccupied lower-left reference space.
 # Deterministic bounded search over placement orders. Each trial is rolled back
 # completely; only an all-direct, zero-collision arrangement is accepted.
 initial_artists=set(phase.get_children());base_counts=(len(CALLOUTS),len(LEADER_SEGMENTS),len(LEADER_ROUTE_FALLBACKS))
 rng=np.random.default_rng(37)
 orders=[sorted(labels,key=lambda v:v[2],reverse=True),[labels[i] for i in [2,0,1,3,4,5,6,7,8]]]
 orders.extend([[labels[i] for i in rng.permutation(9)] for _ in range(30)])
 for attempt,ordered in enumerate(orders):
  try:
   callouts(fig,phase,table['South tilt'].to_numpy(),table['National agreement (rho)'].to_numpy(),ordered,radius=np.repeat(1.2,9),fontsize=5)
   accepted=len(LEADER_ROUTE_FALLBACKS)==base_counts[2]
  except AssertionError:
   accepted=False
  if accepted:break
  for artist in set(phase.get_children())-initial_artists:artist.remove()
  del CALLOUTS[base_counts[0]:];del LEADER_SEGMENTS[base_counts[1]:];del LEADER_ROUTE_FALLBACKS[base_counts[2]:]
 else:raise AssertionError('No all-direct phase callout arrangement in bounded search')
 print('Phase placement order accepted',attempt,flush=True)
 return phase,env,{'layout':'Agreement–tilt phase landscape with repeat-MAE halos and paired North/South city-deviation IQR capsules','phase_box_mm':[99,15,35,38],'envelope_box_mm':[148,13,23,40],'repeat_badges_right_mm':178,'canonical_numeric_metrics_in_prose_and_source':True,'halo_area_pt2_per_mae':70,'Moonshot':'0GCIRIrows; no invented city scores; diagnostic position uses verified indicator-level tilt/rho; repeat and city distributions NA.','paired_city_counts':paired_counts,'cohort_definition':'North=High income; South=other three classified income groups;44unclassified cities excluded from cohort summaries.','quantiles':'Equal-city medians and25th/75thpercentiles; no population weighting or uncertainty-inference interpretation.','council_envelope':'Pooled city-score differences over8leave-one-member-out variants; descriptive IQR, not a fabricated±0.30citywise range.','retention':'99.6percent indicator-tier retention documented in caption and manuscript, not a South-tilt uncertainty band.','proximity_zones':'Qualitative axis-scaled reference ellipses, not an invented scientific performance metric or confidence region.','arrows':'Conceptual links to council reference, not measured optimization trajectories or proof of accuracy.','source_sha256':source_hashes}

def main():
 H=193;c=data();d_profile_sides=[];e_pills=[];e_dividers=[];tile_audits=[];fig=plt.figure(figsize=(183/25.4,H/25.4),dpi=300);fig._panel_count=6;tag_mm(fig,47,190.5,'b');matplotlib.rcParams.update({'font.size':5.5});extra={}
 old=lambda name:load(OUT/'source_data'/f'fig6_{name}_v2.csv')
 country=old('a');country=country.merge(c.groupby('iso3').agg(pop=('pop_2025','sum'),income_group=('income_group','first'),q25=('gciri',lambda x:x.quantile(.25)),q75=('gciri',lambda x:x.quantile(.75)),weighted_mean=('gciri',lambda x:np.average(x,weights=c.loc[x.index,'pop_2025']))),on='iso3')
 # a: full-city density fan and separate country spread spine.
 a=axis_mm(fig,[14,145.7,30,32.8]);tag_mm(fig,2.5,190.5,'a');density(a,c.official_giri.values,c.gciri.values)
 from scipy.interpolate import PchipInterpolator
 bins=pd.cut(c.official_giri,np.linspace(0,100,11),include_lowest=True);fan=c.groupby(bins,observed=True).agg(x=('official_giri','mean'),q10=('gciri',lambda v:v.quantile(.1)),q25=('gciri',lambda v:v.quantile(.25)),median=('gciri','median'),q75=('gciri',lambda v:v.quantile(.75)),q90=('gciri',lambda v:v.quantile(.9))).dropna().sort_values('x');grid=np.linspace(fan.x.min(),fan.x.max(),150);curves={col:PchipInterpolator(fan.x,fan[col])(grid) for col in ['q10','q25','median','q75','q90']};a.fill_between(grid,curves['q10'],curves['q90'],color=P['blue'],alpha=.12,zorder=2);a.fill_between(grid,curves['q25'],curves['q75'],color=P['blue'],alpha=.20,zorder=2);a.plot(grid,curves['median'],color=P['blue'],lw=1.2,zorder=3)
 a.scatter(country.official_giri,country.weighted_mean,s=5+55*country['pop']/country['pop'].max(),c=country.income_group.map(INCOME_COLORS).fillna('#9BA8B0'),ec='white',lw=.35,zorder=4);a.set(xlim=(0,103),ylim=(0,103),xticks=[0,50,100],yticks=[0,50,100],xlabel='Official national GIRI',ylabel='City GCIRI');setup(a);a.tick_params(labelsize=5);a.xaxis.labelpad=1.0;a.xaxis.label.set_size(5.5);a.tick_params(axis='x',pad=.5,length=1.5)
 # The badge explicitly distinguishes unweighted country-mean statistics from weighted markers.
 a.legend(handles=[Line2D([],[],marker='o',color=P['blue'],ls='none',ms=2.5,label='City mean'),Line2D([],[],marker='D',color='#162830',mfc='white',ls='none',ms=2.5,label='Official GIRI')],loc='lower right',ncol=1,fontsize=5,frameon=False,handletextpad=.25,columnspacing=.8)
 callouts(fig,a,country.official_giri.values,country.weighted_mean.values,[(r.iso3,r.official_giri,r.weighted_mean,INCOME_COLORS.get(r.income_group,'#9BA8B0')) for r in country[country.iso3.isin(['USA','BRA','CHN','IND','NGA'])].sort_values('iso3',key=lambda v:v.ne('IND')).itertuples()],radius=np.repeat(1.5,len(country)))
 spine=axis_mm(fig,[14,121,30,18]);rank=country[country.n_cities.ge(3)].nlargest(10,'pop').sort_values('gciri_mean');
 for i,r in enumerate(rank.itertuples()):
  col=INCOME_COLORS.get(r.income_group,'#9BA8B0');spine.plot([r.gciri_min,r.gciri_max],[i,i],color=col,lw=.65);spine.plot([r.q25,r.q75],[i,i],color=col,lw=2.4,solid_capstyle='round');spine.plot([r.official_giri,r.gciri_mean],[i,i],color='#667984',lw=.65);spine.scatter(r.official_giri,i,marker='D',s=9,fc='white',ec='#162830',lw=.5,zorder=4);spine.scatter(r.gciri_mean,i,s=7,color=col,zorder=5)
 spine.set(xlim=(0,100),ylim=(-.6,9.6),yticks=range(10),yticklabels=rank.iso3,xticks=[0,50,100],xlabel='City GCIRI range & IQR');setup(spine);spine.tick_params(labelsize=5,length=1,pad=1);spine.xaxis.label.set_size(5);spine.xaxis.labelpad=1.5;save('a_country_spine',rank);save('a_quantile_fan',fan);save('a_city_density',c[['city','iso3','pop_2025','official_giri','gciri']])
 # b: standardized within-country residuals, geographic context, profile and matrix.
 master=pd.read_parquet(ROOT/'_outputs/master_v27_6/master_v28_ucdb.parquet');d=c.merge(master[['ucdb_id','exp_ntl_city__RAW']],on='ucdb_id',validate='one_to_one');d=d[d.groupby('iso3').city.transform('size').ge(3)].copy();d['log_ntl']=np.log1p(d.exp_ntl_city__RAW)
 for col in ['log_ntl']+METRICS+['r_ph_city']:
  dm=d[col]-d.groupby('iso3')[col].transform('mean');d[col+'_z']=dm/dm.std(ddof=1)
 x=d.log_ntl_z.to_numpy();y=d.restorative_strength_z.to_numpy();beta=float(x@y/(x@x));d['rest_ntl_residual']=y-beta*x;d['decile']=pd.qcut(pd.Series(x,index=d.index).rank(method='first'),10,labels=False);assert len(d)==5819 and d.iso3.nunique()==127;assert abs(d.rest_ntl_residual.mean())<1e-12 and abs(x@d.rest_ntl_residual)<1e-8
 save('b_city_residual',d[['city','city_name','iso3','ucdb_id','lon','lat','pop_2025','income_group','log_ntl_z','restorative_strength_z','rest_ntl_residual','decile']]);extra['residual']={'n':len(d),'countries':127,'beta':beta,'pearson_r':pearsonr(x,y).statistic,'mean_country_r':float(d.groupby('iso3').apply(lambda z:pearsonr(z.log_ntl_z,z.restorative_strength_z).statistic if z.log_ntl_z.std()>0 and z.restorative_strength_z.std()>0 else np.nan,include_groups=False).mean()),'percentiles':d.rest_ntl_residual.quantile([.01,.05,.25,.5,.75,.95,.99]).to_dict(),'interpretation':'Descriptive OLS residual, not truth error or causal institutional effect. North/South are income-group proxies.'}
 viirs_ntl_cmap=LinearSegmentedColormap.from_list('viirs_black_marble',['#1B2B48','#3B5978','#8C5E2A','#E09426','#FFE169','#FFFDF2'],N=1024);ntl_norm=TwoSlopeNorm(vcenter=0,vmin=-1.8,vmax=1.8);b=map_mm(fig,[53,124.5,125,54.5],c,False);b.set_facecolor('white');ocean=Rectangle((0,0),1,1,transform=b.transAxes,fc='#0B1320',ec='none',zorder=-10);b.add_patch(ocean);ocean.set_clip_path(b.patch);
 all_ntl=c.merge(master[['ucdb_id','exp_ntl_city__RAW']],on='ucdb_id',validate='one_to_one');all_ntl['log_ntl']=np.log1p(all_ntl.exp_ntl_city__RAW);country_ntl=all_ntl.groupby('iso3').log_ntl.mean();country_light=(country_ntl-country_ntl.min())/(country_ntl.max()-country_ntl.min());night_land=LinearSegmentedColormap.from_list('night_land',['#132033','#23354C']);geo=geography()
 for row in geo.itertuples():
  code=row.ISO_A3_EH if row.ISO_A3_EH in country_light else row.ADM0_A3;col=night_land(country_light[code]) if code in country_light else '#132033';b.add_geometries([row.geometry],ccrs.PlateCarree(),facecolor=col,edgecolor='#3A516B',linewidth=.32,zorder=2)
 from cartopy.mpl.gridliner import Gridliner
 for artist in b.get_children():
  if isinstance(artist,Gridliner):artist.collection_kwargs.update({'color':'#162336','linewidth':.3})
 for text in b.texts:
  if text.get_gid() in ['longitude_label','latitude_label']:text.set_fontsize(6)
  if text.get_gid()=='longitude_label':text.set_position((0,-4.5));text.set_verticalalignment('top');text.set_color('#000000');text.set_bbox(None)
 b.spines['geo'].set_edgecolor('#2C3E55');b.spines['geo'].set_linewidth(.6)
 d['norm_ntl']=(d.log_ntl-d.log_ntl.min())/(d.log_ntl.max()-d.log_ntl.min());d['glow_area']=1.8+7.2*d.norm_ntl**1.6;save('b_nightlight_glow',d[['city','ucdb_id','iso3','lon','lat','log_ntl','norm_ntl','glow_area','rest_ntl_residual']]);b.scatter(d.lon,d.lat,s=d.glow_area,c='#FFCC4D',alpha=.14,lw=0,transform=ccrs.PlateCarree(),zorder=3.5,rasterized=True);b.scatter(d.lon,d.lat,c=d.log_ntl_z,s=.55+3*np.sqrt(d.pop_2025/d.pop_2025.max()),alpha=.92,cmap=viirs_ntl_cmap,norm=TwoSlopeNorm(vcenter=0,vmin=-1.8,vmax=1.8),ec='none',lw=0,transform=ccrs.PlateCarree(),zorder=4,rasterized=True);b.apply_aspect();b._offshore=True
 coords=b.projection.transform_points(ccrs.PlateCarree(),d.lon.to_numpy(),d.lat.to_numpy())[:,:2];names=['Tokyo','Singapore','Shanghai','São Paulo','Mumbai','Lagos'];selected=c[c.city_name.isin(names)].drop_duplicates('city_name').head(6);labels=[]
 for r in selected.itertuples():q=b.projection.transform_point(r.lon,r.lat,ccrs.PlateCarree());labels.append((f'{r.city_name} ({r.iso3})',q[0],q[1],'#5882A6' if r.city_name not in set(d.loc[d.log_ntl_z<0,'city_name']) else '#C28B54'))
 assert len(selected)==6,selected.city_name.tolist()
 b.scatter(selected.lon,selected.lat,s=16,facecolors='none',edgecolors='#FFF3BC',lw=.65,transform=ccrs.PlateCarree(),zorder=4.5)
 map_pills=callouts(fig,b,coords[:,0],coords[:,1],labels,radius=np.repeat(.6,len(d)),fontsize=6.5)
 for pill in map_pills:pill._leader_artist.set_color('#E2ECF5');pill._leader_artist.set_linewidth(.6)
 boundary=b.patch.get_transform().transform_path(b.patch.get_path())
 for pill in map_pills:
  bb=pill.get_bbox_patch().get_window_extent(fig.canvas.get_renderer());assert boundary.contains_points([[bb.x0,bb.y0],[bb.x0,bb.y1],[bb.x1,bb.y0],[bb.x1,bb.y1]]).all()
 bpos=b.get_position();x_mid=.5*(bpos.x0+bpos.x1)*183
 cbax=axis_mm(fig,[x_mid-36,183.3,72,2]);cb=fig.colorbar(matplotlib.cm.ScalarMappable(norm=ntl_norm,cmap=viirs_ntl_cmap),cax=cbax,orientation='horizontal',ticks=[-1.8,0,1.8]);cb.ax.set_xticklabels(['−1.8 (Dim)','0.0 (Country mean)','+1.8 (Bright)']);cb.ax.tick_params(labelsize=5.5,length=1,pad=1);text_mm(fig,x_mid,187,'Country-demeaned VIIRS night-time light (SD)',fontsize=6,ha='center')
 profile_rows=[]
 def wquant(v,w,qs):order=np.argsort(v);return np.interp(qs,(np.cumsum(w[order])-.5*w[order])/w.sum(),v[order])
 for name,mask,col in [('All',np.ones(len(d),bool),'#162830'),('North',d.income_group.eq('High income').values,P['north']),('South',d.income_group.isin(INCOMES[1:]).values,P['south'])]:
  z=d.loc[mask];out=[]
  for lat in np.arange(-60,71,2):
   local=(z.lat-lat).abs().le(15);zz=z.loc[local];w=np.exp(-.5*((zz.lat.to_numpy()-lat)/5)**2);ne=w.sum()**2/(w@w) if len(w) else 0
   if ne>=10:mean=np.average(zz.rest_ntl_residual,weights=w);q1,q3=wquant(zz.rest_ntl_residual.to_numpy(),w,[.25,.75])
   else:mean=q1=q3=np.nan
   out.append((lat,mean,q1,q3));profile_rows.append({'group':name,'latitude':lat,'mean':mean,'q25':q1,'q75':q3,'n_eff':ne})
 save('b_latitude_profile',pd.DataFrame(profile_rows))
 # Retain all canonical decile/GDP source tables without rendering their axes.
 order=['restorative_strength','response_strength','absorptive_strength','gciri','r_ph_city'];mat=np.array([d.groupby('decile')[v+'_z'].mean().values for v in order]);nt=np.array(d.groupby('decile').log_ntl_z.mean());mr=[]
 for i,v in enumerate(order):
  rv=pearsonr(x,d[v+'_z']).statistic;delta=mat[i,-1]-mat[i,0]
  mr.extend({'variable':v,'decile':j+1,'mean_z':val,'pearson_r':rv,'D10_minus_D1':delta} for j,val in enumerate(mat[i]))
 night_source=pd.concat([pd.DataFrame({'variable':'log_ntl','decile':np.arange(1,11),'mean_z':nt,'pearson_r':1.,'D10_minus_D1':nt[-1]-nt[0]}),pd.DataFrame(mr)],ignore_index=True);save('b_nightlight_matrix',night_source);save('b_decile_matrix',pd.DataFrame(mr));gdp=old('b_gdp');assert len(gdp)==4
 # c: 13x4 corrgram with separate correlation-range and sample-size margins.
 cr=old('c');bench=cr.benchmark.drop_duplicates().tolist();ca=axis_mm(fig,[19,67,36,46]);tag_mm(fig,2.5,117,'c');values=np.array([[cr[(cr.benchmark.eq(n))&(cr.variable.eq(v))].spearman_rho.iloc[0] for v in METRICS] for n in bench])
 corrmap=LinearSegmentedColormap.from_list('rose_pearl_teal',[(0,'#9E3E48'),(.206,'#AD4E56'),(.31,'#EBCDD1'),(.5,'#FFFFFF'),(.69,'#D5E6DD'),(.794,'#386D58'),(1,'#20523F')]);
 for i in range(13):
  for j in range(4):
   value=values[i,j];tile=FancyBboxPatch((j-.46,i-.42),.92,.84,boxstyle='round,pad=0,rounding_size=.07',fc=corrmap((value+.85)/1.7),ec='white',lw=1,zorder=2);ca.add_patch(tile);txt=ca.text(j,i,f'{value:+.2f}',ha='center',va='center',fontsize=5,fontweight='bold',color='white' if abs(value)>=.5 else '#162830',gid='white_text' if abs(value)>=.5 else 'preserve_color',zorder=3);tile_audits.append((tile,txt))
 ca.set(xlim=(-.5,3.5),ylim=(12.5,-.5),yticks=range(13),yticklabels=['EIU-Tot','EIU-Inf','Num-QoL','City-GDP','VIIRS','FEMA-EAL','FEMA-Res','FEMA-SoV','WB-Sales','WDI-Grid','WB-Firms','WB-Out','Num-Pol'],xticks=range(4),xticklabels=['Abs.','Resp.','Rest.','GCIRI']);ca.xaxis.tick_top();ca.tick_params(labelsize=5,length=0,pad=1.5);[sp.set_visible(False) for sp in ca.spines.values()]
 for lo,hi,col in [(-.5,4.5,P['teal']),(4.5,7.5,P['plum']),(7.5,12.5,P['rose'])]:ca.plot([-.49,-.49],[lo,hi],color=col,lw=1.5,clip_on=False)
 for boundary in [4.5,7.5]:ca.axhline(boundary,color='#A4AFB7',ls='--',lw=.5)
 span=axis_mm(fig,[57,67,14,46]);sample=axis_mm(fig,[73,67,14,46]);
 for i,n in enumerate(bench):
  rr=cr[cr.benchmark.eq(n)];gg=rr[rr.variable.eq('gciri')].iloc[0];span.plot([rr.spearman_rho.min(),rr.spearman_rho.max()],[i,i],color=P['teal'] if gg.spearman_rho>0 else P['rose'],lw=3.3,alpha=.4,solid_capstyle='round');span.scatter(gg.spearman_rho,i,s=9,marker='D',color='#162830');span.text(1.25,i,f'{gg.spearman_rho:+.2f}',ha='left',va='center',fontsize=5);sample.barh(i,np.log10(gg.n),height=.53,color='#7B8D98',alpha=.45);sample.text(4,i,f'{int(gg.n):,}',ha='right',va='center',fontsize=5)
 for ax in [span,sample]:ax.set(ylim=(12.5,-.5),yticks=[],xticks=[]);[sp.set_visible(False) for sp in ax.spines.values()]
 span.set_xlim(-1,2.8);sample.set_xlim(0,4);text_mm(fig,64,115,'Range · GCIRI (diamond)',fontsize=5,ha='center');text_mm(fig,80,115,'Sample n',fontsize=5,ha='center')
 # d: joint-density main axes, marginal KDEs, three empirical regimes.
 tag_mm(fig,91,117,'d');reg=[]
 for ii,(frame,xcol,box,label) in enumerate([(load(VALID/'wb_outages_per_month_ic_elc_country_matches.csv'),'wb_outages_per_month_ic_elc',[101,69,30,40],'log(1 + outages)'),(load(VALID/'eiu_safe_cities_2024_matches.csv'),'infra_security',[144,69,30,40],'EIU infrastructure')]):
  ax=axis_mm(fig,box);xx=np.log1p(frame[xcol]).values if ii==0 else frame[xcol].values;yy=frame.gciri.values;density(ax,xx,yy,alpha=.25);income=frame.iso3.map(c.groupby('iso3').income_group.first());colors=income.map(INCOME_COLORS).fillna(P['blue']);
  for v,col,m in [('absorptive_strength',CC[0],'o'),('gciri','#162830','D')]:ax.scatter(xx,frame[v],s=8,c=colors,marker=m,alpha=.55,ec='white',lw=.25,zorder=3);ols(ax,xx,frame[v],col)
  bins=pd.qcut(pd.Series(xx).rank(method='first'),3,labels=False);cent=[]
  for k in range(3):
   mask=bins.eq(k).values;qs=np.quantile(yy[mask],[.1,.25,.5,.75,.9]);mx=np.median(xx[mask]);ax.plot([mx,mx],[qs[0],qs[4]],color=P['blue'],lw=.7,zorder=5);ax.plot([mx,mx],[qs[1],qs[3]],color=P['blue'],lw=3.2,alpha=.5,solid_capstyle='round',zorder=5);ax.scatter(mx,qs[2],s=22,marker='D',fc='white',ec='#162830',lw=.7,zorder=6);cent.append((mx,qs[2]));reg.append({'dataset':ii,'regime':k,'x_median':mx,'q10':qs[0],'q25':qs[1],'median':qs[2],'q75':qs[3],'q90':qs[4],'n':int(mask.sum())})
  arr=np.array(cent);ax.step(arr[:,0],arr[:,1],where='mid',color=P['blue'],lw=1.1,alpha=.65,zorder=4);ax.set(ylim=(0,105),yticks=[0,50,100],xlabel=label,xlim=(0,4) if ii==0 else (20,100),xticks=[0,2,4] if ii==0 else [20,60,100]);setup(ax);ax.tick_params(labelsize=5);ax.xaxis.label.set_size(5.2)
  if ii==0:ax.set_ylabel('Capacity or GCIRI',fontsize=5.5)
  top=axis_mm(fig,[box[0],110,box[2],3]);side=axis_mm(fig,[box[0]+box[2]+1,69,3,40]);grid=np.linspace(xx.min(),xx.max(),100);top.fill_between(grid,gaussian_kde(xx)(grid),color=P['blue'],alpha=.35);top.set_xlim(ax.get_xlim());top.axis('off');yg=np.linspace(0,105,100)
  yg=np.linspace(0,105,220);max_den=0
  for v,col in [('absorptive_strength',CC[0]),('gciri','#162830')]:
   den=gaussian_kde(frame[v])(yg);max_den=max(max_den,float(den.max()));side.fill_betweenx(yg,0,den,color=col,alpha=.22,lw=0);side.plot(den,yg,color=col,lw=.95)
  side.set_xlim(0,max_den*1.2)
  side.set_ylim(0,105);side.axis('off');d_profile_sides.append(side);key='iso3' if ii==0 else 'city_name' if 'city_name' in frame else 'city';names=['CHN','NGA','IND','CAF','AFG'] if ii==0 else ['Singapore','London','São Paulo','Tokyo','Mumbai','Lagos'];chosen=frame[frame[key].isin(names)].drop_duplicates(key);callouts(fig,ax,xx,yy,[(r[key],np.log1p(r[xcol]) if ii==0 else r[xcol],r.gciri,P['blue']) for _,r in chosen.iterrows()],radius=np.repeat(1,len(frame)))
 save('d_regimes',pd.DataFrame(reg))
 # e: paired split violins and Bland–Altman-style archive difference stems.
 tag_mm(fig,2.5,60,'e');ea=axis_mm(fig,[14,13,36,40]);spread=old('e');sys.path.insert(0,str(ROOT/'_pipelines/01_baseline_gciri'));from step_08_compute_capacities import ABS_6,RESP_6,REC_6
 groups=[('All',None),('Abs.',ABS_6),('Resp.',RESP_6),('Rest.',REC_6)];vr=[]
 for i,(name,inds) in enumerate(groups):
  med=[]
  for stage,sgn,col in [('R1',-1,'#D67E7D'),('R2',1,'#4C7A99')]:
   vals=spread.loc[spread['round'].eq(stage)&(spread.indicator.isin(inds) if inds else True),'between_model_sd'].values;grid=np.linspace(0,45,160);den=gaussian_kde(vals)(grid);width=.40*den/den.max();body=ea.fill_betweenx(grid,i,i+sgn*width,color=col,alpha=.6,lw=0,edgecolor='none');q=np.quantile(vals,[.25,.5,.75]);ea.plot([i+sgn*.1]*2,[q[0],q[2]],color=col,lw=1.8);ea.scatter(i+sgn*.1,q[1],s=7,color='white',ec=col,lw=.5,zorder=4);med.append(q[1]);vr.append({'group':name,'round':stage,'n':len(vals),'q25':q[0],'median':q[1],'q75':q[2]})
  ea.plot([i-.1,i+.1],med,color='#637984',lw=.8,zorder=3);e_dividers.append(ea.vlines(i,0,38,color='#8C969E',lw=.6));e_pills.append(ea.text(i,41.5,f'−{100*(1-med[1]/med[0]):.1f}%',ha='center',va='center',fontsize=5,bbox={'boxstyle':'round,pad=.14','fc':'#F7F9FB','ec':'none','lw':0}))
 ea.set(xlim=(-.55,3.55),ylim=(0,46),xticks=range(4),xticklabels=[n for n,_ in groups],yticks=[0,15,30,45],ylabel='Between-model SD (points)');setup(ea);ea.tick_params(labelsize=5,pad=1);ea.legend(handles=[Rectangle((0,0),1,1,fc='#D67E7D',label='R1 (initial)'),Rectangle((0,0),1,1,fc='#4C7A99',label='R2 (deliberated)')],loc='lower left',bbox_to_anchor=(-.08,1.015),frameon=False,fontsize=5,ncol=1,handlelength=1,handletextpad=.35,labelspacing=.2);vv=pd.DataFrame(vr);pv=vv.pivot(index='group',columns='round',values='median');vv['median_reduction_pct']=vv.group.map(100*(1-pv.R2/pv.R1));save('e_violin_stats',vv)
 pair=old('e_retrieval');pair['mean_score']=(pair.archive+pair.comparison)/2;pair['difference']=pair.comparison-pair.archive;bias=pair.difference.mean();sd=pair.difference.std(ddof=1);save('e_bland_altman',pair);ins=axis_mm(fig,[55,13,29,40]);ins.axhspan(-5,5,color='#EFF4F8');ins.axhspan(bias-1.96*sd,bias+1.96*sd,color='#D9E6F0',alpha=.65);ins.axhline(0,color='#899CA9',lw=.6,ls='--');ins.axhline(bias,color=P['blue'],lw=.7);tiers=load(V.parent/'v28_b50_7council_20260530/step_09_gciri.csv').set_index('city').gciri.reindex(pair.city);cols=[TIER_COLORS[0] if v<40 else TIER_COLORS[1] if v<70 else TIER_COLORS[2] for v in tiers];ins.vlines(pair.archive,0,pair.difference,color=cols,lw=.55,alpha=.65);ins.scatter(pair.archive,pair.difference,s=12,c=cols,ec='white',lw=.35,zorder=4);ins.set(xlim=(0,100),ylim=(-5.7,5.7),xticks=[0,50,100],yticks=[-5,0,5],xlabel='Archive mean score',ylabel='Comparison − archive (pts)');setup(ins);ins.tick_params(labelsize=5);ins.xaxis.label.set_size(5.2);ins.yaxis.label.set_size(5.2);chosen=pair[pair.city.isin(['Shanghai','Sydney','Johannesburg','Dhaka'])];callouts(fig,ins,pair.archive.values,pair.difference.values,[(r.city,r.archive,r.difference,P['blue']) for r in chosen.itertuples()],radius=np.repeat(2,len(pair)));side=axis_mm(fig,[84.5,13,2.5,40]);grid=np.linspace(-5.7,5.7,100);side.fill_betweenx(grid,0,gaussian_kde(pair.difference)(grid),color=P['blue'],alpha=.4);side.set_ylim(-5.7,5.7);side.axis('off');extra['bland_altman']={'bias':bias,'sample_sd':sd,'LoA_low':bias-1.96*sd,'LoA_high':bias+1.96*sd,'x_axis':'Archive mean, as requested; not pair mean.','five_point_zone':'Descriptive±5point comparison corridor, not a validated statistical equivalence margin.'}
 # f: phase landscape and source-verified city divergence envelopes.
 tag_mm(fig,91,60,'f');table=old('f');save('f_scorecard',table);phase,env,f_meta=draw_phase_envelopes(fig,c,table)
 fig._geometry_audit={'panel_layout':'Six distinct archetypes; full-city density/spine,global observed nightlight map,corrgram,joint-density regime grids,splitviolins/BlandAltman,agreement–tilt phase landscape and North–South city deviation envelopes','statistical_boundaries':extra,'latitude_profile_exported_not_drawn':True,'map_callout_names':selected.city_name.tolist(),'Singapore_callout':'Geographic locator only; SGP is excluded from the5819-city within-country sample.','country_stats':'Unweighted country-citymean correlations; plotted national centroids are population-weighted and explicitly labeled.','source_data':'Additive CSV tables retain prior canonical tables untouched.'}
 shared.normalize_fonts(fig);fig.canvas.draw();ren=fig.canvas.get_renderer()
 e_clear=[]
 for divider,pill in zip(e_dividers,e_pills):
  tip=ea.transData.transform([0,38])[1];bottom=pill.get_bbox_patch().get_window_extent(ren).y0;e_clear.append(float(bottom-tip));assert bottom>tip
 white_contrasts=[]
 for tile,txt in tile_audits:
  tb=tile.get_window_extent(ren);bb=txt.get_window_extent(ren);assert tb.contains(*bb.min) and tb.contains(*bb.max),(txt.get_text(),tb,bb)
  if np.allclose(to_rgb(txt.get_color()),1):
   rgb=np.array(tile.get_facecolor()[:3]);linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);lum=linear@np.array([.2126,.7152,.0722]);white_contrasts.append(1.05/(lum+.05))
 assert min(white_contrasts)>=4.5,white_contrasts
 fig._geometry_audit['c_min_white_text_contrast_ratio']=float(min(white_contrasts))
 fig._geometry_audit.update({'e_split_line_to_pill_clearance_px':e_clear,'c_all52labels_inside_tiles':True,'heatmap_text_exception':'Leader explicitly requests contrast-white numeric heatmap labels including the VIIRS NTL row, with bold labels in corrgram tiles. Axis and body text remain black regular Times New Roman.','density_fill':'Positive-density48th–100thpercentile cores only','map_land_wash':'Dark country tones encode mean observed log1p VIIRS intensity across161 assessed countries; glow halos use actual observed city intensity; cores encode standardized country-demeaned logged VIIRS intensity. This is a city-aggregate visualization, not a NASA Black Marble raster.'})
 tags={k:[t for t in fig.texts if t.get_text()==k] for k in 'abcdef'}
 assert all(len(v)==1 and v[0].get_fontweight()=='bold' for v in tags.values()),tags
 tag_boxes=[v[0].get_window_extent(ren) for v in tags.values()];assert not any(bb.overlaps(other) for i,bb in enumerate(tag_boxes) for other in tag_boxes[:i])
 from cartopy.mpl.gridliner import Gridliner
 latlabels=[t for t in b.texts if t.get_gid()=='latitude_label' and t.get_visible()]
 for gl in b.get_children():
  if isinstance(gl,Gridliner):latlabels.extend(t for t in gl.ylabel_artists if t.get_visible() and t.get_text().strip())
 assert latlabels
 left_obstacles=[a.get_window_extent(ren),spine.get_window_extent(ren)]+[t.get_window_extent(ren) for ax in [a,spine] for t in ax.get_xticklabels()+ax.get_yticklabels() if t.get_visible() and t.get_text().strip()]
 clearances=[]
 for label in latlabels:
  bb=label.get_window_extent(ren)
  for ob in left_obstacles:
   dx=max(bb.x0-ob.x1,ob.x0-bb.x1,0);dy=max(bb.y0-ob.y1,ob.y0-bb.y1,0);clearances.append(float(np.hypot(dx,dy)*25.4/fig.dpi))
 assert min(clearances)>=4.5,clearances
 longitude_labels=[t for t in b.texts if t.get_gid()=='longitude_label']
 longitude_clear=[]
 d_tag=tags['d'][0].get_window_extent(ren)
 for t in longitude_labels:
  bb=t.get_window_extent(ren);assert bb.y1<b.bbox.y0,('Longitude inside map',t.get_text())
  assert t.get_bbox_patch() is None and to_hex(t.get_color())=='#000000'
  gap=(bb.y0-d_tag.y1)*25.4/fig.dpi;assert gap>=2.5,(t.get_text(),gap)
  assert bb.y0*25.4/fig.dpi-113>=2.5
  longitude_clear.append(float(gap))
 print('Leader fallbacks',LEADER_ROUTE_FALLBACKS,flush=True)
 if LEADER_ROUTE_FALLBACKS:fig.savefig(ROOT/'_tmp/epoch37_route_preview.png',dpi=200)
 assert len(longitude_labels)==5 and not LEADER_ROUTE_FALLBACKS,LEADER_ROUTE_FALLBACKS
 fig._geometry_audit.update({'longitude_labels_exterior':True,'longitude_label_black_no_bbox':True,'longitude_to_d_tag_min_clearance_mm':min(longitude_clear),'leader_route_fallbacks':LEADER_ROUTE_FALLBACKS})
 fig._geometry_audit.update({'all6_panel_tags_present_unique_bold':True,'panel_tag_bbox_overlap_pairs':[],'a_to_map_latitude_labels_min_clearance_mm':min(clearances),'map_latitude_label_count':len(latlabels),'decile_matrix_exported_not_drawn':True,'gdp_card_retained_not_drawn':True,'panel_a_width_mm':a.get_position().width*183,'panel_b_map_width_mm':b.get_position().width*183,'panel_b_map_height_mm':b.get_position().height*H,'density_panel_right_mm':a.get_position().x1*183})
 align={'left_tags_mm':[next(t for t in fig.texts if t.get_text()==k).get_position()[0]*183 for k in ['a','c','e']],'right_lower_tags_mm':[next(t for t in fig.texts if t.get_text()==k).get_position()[0]*183 for k in ['d','f']],'left_main_x_mm':[a.get_position().x0*183,ea.get_position().x0*183],'left_middle_right_mm':sample.get_position().x1*183,'left_bottom_right_mm':side.get_position().x1*183,'right_diagnostic_right_mm':178.,'map_right_mm':b.get_position().x1*183,'d_marginal_right_mm':d_profile_sides[-1].get_position().x1*183}
 assert np.allclose(align['left_tags_mm'],2.5) and np.allclose(align['right_lower_tags_mm'],91);assert np.allclose(align['left_main_x_mm'],14) and np.isclose(align['left_middle_right_mm'],87) and np.isclose(align['left_bottom_right_mm'],87)
 assert all(np.isclose(align[k],178) for k in ['right_diagnostic_right_mm','map_right_mm','d_marginal_right_mm'])
 assert np.isclose(a.get_position().width,spine.get_position().width) and 30-1e-8<=a.get_position().width*183<=32.00001
 assert np.isclose(b.get_aspect(),1) and b.get_position().width*183>=122-1e-8
 assert d.sort_values('log_ntl').glow_area.is_monotonic_increasing
 upper_label=a.xaxis.label.get_window_extent(ren);lower_patch=spine.get_window_extent(ren);assert not upper_label.overlaps(lower_patch)
 accent_left=ca.transData.transform([-.49,0])[0]-.75*fig.dpi/72;tick_clearance=min(accent_left-t.get_window_extent(ren).x1 for t in ca.get_yticklabels());assert tick_clearance>0
 fig._geometry_audit.update({'upper_xlabel_vs_lower_axes_occlusion':False,'corrgram_accent_to_tick_label_min_clearance_px':float(tick_clearance)})
 fig._geometry_audit.update({'f_diagnostics':f_meta,'map_callout_labels':[t.get_text() for t in map_pills],'map_callout_boxes_inside_projection':True,'map_callout_font_pt':6.5,'canvas_height_mm':H,'map_actual_bottom_mm':b.get_position().y0*H,'map_actual_top_mm':b.get_position().y1*H,'colorbar_bottom_mm':cbax.get_position().y0*H,'colorbar_title_y_mm':187,'colorbar_to_map_gap_mm':cbax.get_position().y0*H-b.get_position().y1*H,'column_alignment':align,'nightlight_identity':{'observed_intensity_halo_range':[float(d.glow_area.min()),float(d.glow_area.max())],'intensity_core_palette':['#1B2B48','#3B5978','#8C5E2A','#E09426','#FFE169','#FFFDF2'],'matrix_rows_exported_not_drawn':6,'NTL_row':'Mean standardized country-demeaned log1p VIIRS within each fixed decile.','interpretation':'Style only; no satellite raster added. Zero intensity means the country mean after logging and standardization; this is not a satellite raster.'}})
 export_polished(fig,'fig6_validation_fpv_v2',c,'Canonical six-archetype validation. Density fans and domestic spreads; country-demeaned observed VIIRS intensity map; Spearman corrgram; joint-density regimes; split-violin convergence and50city archive differences; national-reference agreement andrelativeSouthern tilt withrepeat-size halos,pairedNorth–South citydeviation IQRs andLOO summaries. Residuals andcorridor are descriptive,not citytruth or causality.')
if __name__=='__main__':main()

"""Three source-backed spatial-profile and regional-distribution encodings."""
from common import *
import matplotlib.patheffects as pe

def profiles(ax,c,coord,variant,vertical=False):
 grid=np.linspace(-55,68,180) if vertical else np.linspace(-130,155,240);sigma=4.5 if vertical else 6.5;rows=[];bundles=[];curves={}
 for name,mask,col in ns_masks(c):
  for bw in np.linspace(2.5,7.5,16):
   m,_,_=gaussian_profile(c,coord,grid,bw,mask);bundles.extend({'coordinate':q,'group':name,'bandwidth_degrees':bw,'mean':v} for q,v in zip(grid,m))
  m,se,neff=gaussian_profile(c,coord,grid,sigma,mask);curves[name]=(m,se,neff,col)
  rows.extend({'coordinate':q,'group':name,'mean':v,'se':s,'effective_n':n,'sigma_degrees':sigma} for q,v,s,n in zip(grid,m,se,neff))
 ax._bundle_export=pd.DataFrame(bundles)
 def line(values,**kw):return ax.plot(values,grid,**kw) if vertical else ax.plot(grid,values,**kw)
 def fill(lo,hi,**kw):return ax.fill_betweenx(grid,lo,hi,**kw) if vertical else ax.fill_between(grid,lo,hi,**kw)
 def background():
  if vertical:ax.axvspan(0,40,color='#FDF2F4',zorder=0);ax.axvspan(70,100,color='#F2F7FB',zorder=0)
  else:ax.axhspan(0,40,color='#FDF2F4',zorder=0);ax.axhspan(70,100,color='#F2F7FB',zorder=0)
 if variant=='A':
  background();north=curves['North'];south=curves['South'];valid=(north[2]>=10)&(south[2]>=10);fill(np.where(valid,north[0],np.nan),np.where(valid,south[0],np.nan),color=P['plum'],alpha=.20,lw=0,zorder=1)
  bins=[];step=6 if vertical else 12
  for name in ['North','South']:
   m,se,neff,col=curves[name];valid=neff>=10;fill(np.where(valid,m-se,np.nan),np.where(valid,m+se,np.nan),color=col,alpha=.16,lw=0,zorder=2);line(np.where(valid,m,np.nan),color=col,lw=1.5,label=name,zorder=3)
   mask=dict((n,k) for n,k,_ in ns_masks(c))[name]
   for centre in np.arange(np.ceil(grid.min()/step)*step,grid.max(),step):
    g=c[mask & c[coord].between(centre-step/2,centre+step/2,inclusive='left')]
    if len(g)<10:continue
    v=g.gciri.mean();bins.append({'coordinate':centre,'group':name,'n':len(g),'city_mean_gciri':v,'bin_width_degrees':step})
    ax.scatter(v if vertical else centre,centre if vertical else v,s=6,fc=col,ec='white',lw=.35,zorder=4)
  source(f'fig2_candidate_A_{coord}_binned_markers',pd.DataFrame(bins))
 elif variant=='B':
  step=5 if vertical else 10;edges=np.arange(np.floor(grid.min()/step)*step,np.ceil(grid.max()/step)*step+step,step);binrows=[]
  for lo,hi in zip(edges[:-1],edges[1:]):
   g=c[c[coord].between(lo,hi,inclusive='left')];centre=(lo+hi)/2
   if not len(g):
    if vertical:ax.barh(centre,100,height=step*.94,color=P['land'],lw=0)
    else:ax.bar(centre,100,width=step*.94,color=P['land'],lw=0)
    continue
   vals=100*np.array([g.gciri.lt(40).mean(),g.gciri.between(40,70,inclusive='left').mean(),g.gciri.ge(70).mean()]);base=0
   for v,col in zip(vals,[P['rose'],'#9A78C4',P['north']]):
    if vertical:ax.barh(centre,v,left=base,height=step*.94,color=col,lw=0,alpha=.92)
    else:ax.bar(centre,v,bottom=base,width=step*.94,color=col,lw=0,alpha=.92)
    base+=v
   binrows.append({'coordinate':centre,'bin_width_degrees':step,'n':len(g),'low_pct':vals[0],'mid_pct':vals[1],'high_pct':vals[2],'population_weighted_gciri':weighted_mean(g)})
  df=pd.DataFrame(binrows);order=np.argsort(df.coordinate);xx=df.coordinate.to_numpy()[order];yy=df.population_weighted_gciri.to_numpy()[order]
  # Secondary score axis disambiguates score from the primary city-share axis.
  sec=ax.twiny() if vertical else ax.twinx();sec.set_facecolor('white');curve=sec.plot(yy,xx,color=P['ink'],lw=1.3,zorder=8)[0] if vertical else sec.plot(xx,yy,color=P['ink'],lw=1.3,zorder=8)[0];curve.set_path_effects([pe.Stroke(linewidth=2.4,foreground='white'),pe.Normal()])
  if vertical:sec.set(xlim=(0,100),xticks=[0,100],xlabel='GCIRI');sec.tick_params(axis='x',labelsize=5,pad=1,length=1.5);sec.xaxis.label.set_fontsize(5.5)
  else:sec.set(ylim=(0,100),yticks=[0,100],ylabel='GCIRI');sec.tick_params(axis='y',labelsize=5,pad=1,length=1.5);sec.yaxis.label.set_fontsize(5.5)
  for spine in sec.spines.values():spine.set_visible(False)
  source(f'fig2_candidate_B_{coord}_tier_bins',df)
 else:
  m,se,neff,col=curves['All'];valid=neff>=10
  for k in range(len(grid)-1):
   if valid[k] and valid[k+1]:
    color=CMAP_RESILIENCE_SCORE(NORM(m[k]));q=grid[k:k+2];v=m[k:k+2]
    if vertical:ax.fill_betweenx(q,0,v,color=color,alpha=.80,lw=0,zorder=1)
    else:ax.fill_between(q,0,v,color=color,alpha=.80,lw=0,zorder=1)
  # Gaussian-kernel weighted score quantiles, not uncertainty intervals.
  d=c.sort_values('gciri');vals=d.gciri.to_numpy();weights=np.exp(-.5*((grid[:,None]-d[coord].to_numpy()[None,:])/sigma)**2);cs=np.cumsum(weights,axis=1);cs/=cs[:,-1,None];lo=vals[(cs>=.25).argmax(1)];hi=vals[(cs>=.75).argmax(1)]
  fill(np.where(valid,lo,np.nan),np.where(valid,hi,np.nan),color=P['slate'],alpha=.20,lw=0,zorder=2);line(np.where(valid,m,np.nan),color=P['ink'],lw=1.0,label='All',zorder=3)
  for name in ['North','South']:
   m,se,neff,col=curves[name];line(np.where(neff>=10,m,np.nan),color=col,lw=1.3,label=name,zorder=4)
  source(f'fig2_candidate_C_{coord}_iqr',pd.DataFrame({'coordinate':grid,'q25':lo,'q75':hi,'effective_n':curves['All'][2]}))
 if vertical:
  for v in [40,70]:ax.axvline(v,color=P['slate'],lw=.4,ls='--',zorder=2)
  ax.set(xlim=(0,100),ylim=(grid.min(),grid.max()),xticks=[0,50,100],yticks=[-30,0,30,60],xlabel='City share (%)' if variant=='B' else 'GCIRI');ax.yaxis.tick_right();ax.set_yticklabels(['30°S','0°','30°N','60°N']);clean_ax(ax,left=False);ax.spines['right'].set_visible(True);ax.xaxis.label.set_fontsize(6)
 else:
  for v in [40,70]:ax.axhline(v,color=P['slate'],lw=.4,ls='--',zorder=2)
  ax.set(xlim=(grid.min(),grid.max()),ylim=(0,100),xticks=[-120,-60,0,60,120],yticks=[0,50,100],ylabel='City share (%)' if variant=='B' else 'GCIRI');ax.set_xticklabels(['120°W','60°W','0°','60°E','120°E']);clean_ax(ax);ax.yaxis.label.set_fontsize(6)
 ax.tick_params(labelsize=5.8)
 return pd.DataFrame(rows)

def region_panel(fig,c,variant):
 order=sorted(REGIONS,key=lambda r:weighted_mean(c[c.region_group.eq(r)]),reverse=True);d=axis_mm(fig,[18,11,74,55]);rows=[];grid=np.linspace(0,100,350);rng=np.random.default_rng(20261119);jitterrows=[]
 for i,r in enumerate(order):
  g=c[c.region_group.eq(r)];color=REGION_COLORS[r];q=g.gciri.quantile([.05,.1,.2,.25,.3,.4,.5,.6,.7,.75,.8,.9,.95]);mean=weighted_mean(g);low=100*g.gciri.lt(40).mean();rows.append({'region':r,'n':len(g),'population_weighted_mean':mean,'low_city_pct':low,**{f'q{int(k*100):02d}':v for k,v in q.items()}})
  if variant=='A':
   den=gaussian_kde(g.gciri)(grid);den=den/den.max()*.34;d.fill_between(grid,i-.04,i-.04-den,color=color,alpha=.68,lw=1,edgecolor=color,zorder=2);jy=i+.16+rng.uniform(0,.24,len(g));d.scatter(g.gciri,jy,c=g.gciri,cmap=CMAP_RESILIENCE_SCORE,norm=NORM,s=1.8,alpha=.50,lw=0,rasterized=True,zorder=2)
   jitterrows.extend({'city':v.city,'gciri':v.gciri,'region':r,'display_y':float(y)} for v,y in zip(g.itertuples(),jy));baseline=i+.08
   d.hlines(baseline,q.loc[.1],q.loc[.9],color=color,lw=.8,zorder=3);ln=d.plot([q.loc[.25],q.loc[.75]],[baseline]*2,color=color,lw=2.8,solid_capstyle='round',zorder=4)[0]
  elif variant=='B':
   for lo,hi,lw,alpha in [(.05,.95,6,.22),(.1,.9,4,.50),(.25,.75,2.8,1)]:d.plot([q.loc[lo],q.loc[hi]],[i,i],color=color,lw=lw,alpha=alpha,solid_capstyle='round')
   baseline=i
  else:
   den=gaussian_kde(g.gciri)(grid);den=den/den.max()*.34;d.fill_between(grid,i-den,i+den,color=color,alpha=.72,lw=.85,edgecolor=color);d.add_patch(Rectangle((q.loc[.25],i-.10),q.loc[.75]-q.loc[.25],.20,fc='white',ec=color,lw=.65,zorder=4));d.vlines(q.loc[.5],i-.1,i+.1,color=color,lw=.8,zorder=5);baseline=i
  d.scatter(q.loc[.5],baseline,marker='D',s=12,fc='white',ec=color,lw=.7,zorder=5);d.scatter(mean,baseline,marker='o',s=17,fc='none',ec=P['ink'],lw=.8,zorder=6)
  if variant!='B':d.text(108,i,f'{mean:.1f}',fontsize=5.9,ha='center',va='center',clip_on=False)
 if variant=='B':
  d.set_position([18/183,11/168,53/183,55/168]);mini=axis_mm(fig,[77,11,22,55]);mini.set(xlim=(0,100),ylim=(5.6,-.6));mini.axis('off');mini.text(50,-.70,'Tiers (%)',ha='center',fontsize=5.4,clip_on=False)
  for i,r in enumerate(order):
   g=c[c.region_group.eq(r)];left=0
   for v,col in zip([100*g.gciri.lt(40).mean(),100*g.gciri.between(40,70,inclusive='left').mean(),100*g.gciri.ge(70).mean()],[P['rose'],'#9A78C4',P['north']]):mini.barh(i,v,left=left,height=.28,color=col,ec='white',lw=.25);left+=v
 else:d.text(108,-.70,'Mean',fontsize=5.4,ha='center',clip_on=False)
 for v in [40,70]:d.axvline(v,color=P['slate'],ls='--',lw=.4,zorder=0)
 d.set(xlim=(0,100),ylim=(5.6,-.6),yticks=range(6),yticklabels=[RLABEL[REGIONS.index(r)] for r in order],xticks=[0,40,70,100],xlabel='GCIRI');clean_ax(d);d.tick_params(labelsize=5.9)
 if jitterrows:source('fig2_candidate_A_city_jitter',pd.DataFrame(jitterrows))
 return pd.DataFrame(rows)

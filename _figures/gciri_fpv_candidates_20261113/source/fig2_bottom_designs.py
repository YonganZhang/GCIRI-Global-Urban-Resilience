"""Epoch22 alternatives; all statistics derive from the frozen assessed-city table."""
from common import *

def shares(g):return 100*np.array([g.gciri.lt(40).mean(),g.gciri.between(40,70,inclusive='left').mean(),g.gciri.ge(70).mean()])
def tiers(ax,y,g,height=.28,labels=False,min_pct=15,fontsize=4.9,one_dec=False):
 left=0
 for v,col,edge in zip(shares(g),TIER_COLORS,TIER_EDGES):
  ax.barh(y,v,left=left,height=height,color=col,ec='white',lw=.3)
  if labels and v>=min_pct:
   lbl=f'{v:.1f}%' if one_dec else f'{int(v+0.5)}%'
   ax.text(left+v/2,y,lbl,ha='center',va='center',fontsize=fontsize,fontweight='bold',color='#FFFFFF',gid='white_text')
  left+=v
 ax.add_patch(Rectangle((0,y-height/2),100,height,fc='none',ec='#AAB5BA',lw=.35))
def tierlegend(fig,x,y,w):
 labels=['Low <40','Transition','High ≥70']
 xs=[x,x+w*.31,x+w*.69]
 for xx,label,col in zip(xs,labels,TIER_COLORS):
  text_mm(fig,xx,y,'■',color=col,fontsize=5.4,va='center');text_mm(fig,xx+1.8,y,label,fontsize=4.6,va='center')
def capsule(ax,q,mean,y,col,weight=2.4):
 ax.plot([q.loc[.25],q.loc[.75]],[y,y],color=col,lw=weight,solid_capstyle='round',alpha=.82,zorder=4)
 ax.scatter(q.loc[.5],y,marker='D',s=11,fc='white',ec='#000000',lw=.65,zorder=6)
 ax.scatter(mean,y,marker='o',s=14,fc='#000000',ec='white',lw=.55,zorder=7)
def region_panel(fig,c,design):
 order=sorted(REGIONS,key=lambda r:weighted_mean(c[c.region_group.eq(r)]),reverse=True)
 d=axis_mm(fig,[19,10.5,53,48.5]);d._bottom_panel='d';grid=np.linspace(0,100,350)
 rows=pd.read_csv(OUT/'source_data/fig2_region_quantiles_v2.csv');jitter=pd.read_csv(OUT/'source_data/fig2_candidate_A_city_jitter_v2.csv')
 strip=axis_mm(fig,[74,10.5,27,48.5]);strip._bottom_panel='d';strip.set(xlim=(0,100),ylim=(5.6,-.6));strip.axis('off')
 if design!='C':
  d.legend([Line2D([],[],color='#5882A6',lw=2.4),Line2D([],[],marker='D',ls='none',mfc='white',mec='#000000',ms=3.3),Line2D([],[],marker='o',ls='none',mfc='#000000',mec='white',ms=3.6)],['IQR (25th–75th)','City median','Pop. mean'],loc='lower left',bbox_to_anchor=(-.02,1.04),ncol=3,frameon=False,fontsize=4.8,columnspacing=.65,handlelength=1.0,handletextpad=.3)
  tierlegend(fig,73.5,63.8,28)
  strip.text(50,-.75,'City tier share (%)',ha='center',fontsize=5.1)
 else:
  for j,label in enumerate(['Low <40','40–70','High ≥70']):strip.text((j+.5)/3*100,-.72,label,ha='center',fontsize=4.9)
 for i,r in enumerate(order):
  g=c[c.region_group.eq(r)];col=REGION_COLORS[r];edge=tuple(np.array(to_rgb(col))*.77);q=g.gciri.quantile([.05,.1,.25,.5,.75,.9,.95]);mean=weighted_mean(g)
  if i%2==0:d.axhspan(i-.5,i+.5,color='#F5F8FA',zorder=0)
  if design=='A':
   den=gaussian_kde(g.gciri)(grid);den=den/den.max()*.34;d.fill_between(grid,i-.06,i-.06-den,color=col,alpha=.65,lw=.85,edgecolor=edge)
   j=jitter[jitter.region.eq(r)];d.scatter(j.gciri,j.display_y,color=col,s=1.2,alpha=.35,lw=0,rasterized=True)
   baseline=i+.04;d.hlines(baseline,q.loc[.1],q.loc[.9],color=edge,lw=.75);capsule(d,q,mean,baseline,col,2.8)
  elif design=='B':
   for lo,hi,lw,alpha in [(.05,.95,6,.25),(.1,.9,4.5,.55),(.25,.75,3.2,1)]:d.plot([q.loc[lo],q.loc[hi]],[i,i],color=col,lw=lw,alpha=alpha,solid_capstyle='round')
   d.scatter(q.loc[.5],i,marker='D',s=13,fc='white',ec=edge,lw=.6,zorder=5);d.scatter(mean,i,s=17,fc=col,ec='black',lw=.5,zorder=6)
  else:
   d.barh(i,mean,height=.24,color=col,edgecolor=edge,lw=.4);d.hlines(i,q.loc[.25],q.loc[.75],color='black',lw=.7);d.vlines([q.loc[.25],q.loc[.75]],i-.12,i+.12,color='black',lw=.5);d.text(mean+2,i-.22,f'{mean:.1f}',fontsize=5.7,va='bottom')
  if design!='C':
   tiers(strip,i,g,height=.38,labels=True,min_pct=15,fontsize=4.6)
  else:
   for j,(v,col2) in enumerate(zip(shares(g),TIER_COLORS)):
    strip.scatter((j+.5)/3*100,i,s=max(v*1.05,1),color=col2,ec='white',lw=.35);strip.text((j+.5)/3*100,i+.34,f'{v:.0f}%',ha='center',fontsize=4.9)
 d.set(xlim=(0,104 if design=='C' else 100),ylim=(5.6,-.6),yticks=range(6),yticklabels=[RLABEL[REGIONS.index(r)] for r in order],xticks=[0,50,100],xlabel='GCIRI');clean_ax(d);d.tick_params(labelsize=5.9)
 return rows

def regime_strip(fig,c,y=7.0,h=8.5):
 a=axis_mm(fig,[112,y,66,h]);a._bottom_panel='e';a.set(xlim=(0,100),ylim=(2.5,-.5),yticks=range(3),yticklabels=['North','South','All'],xticks=[]);a.tick_params(labelsize=5.2,length=0,pad=2)
 for i,(_,mask,_) in enumerate([ns_masks(c)[1],ns_masks(c)[2],ns_masks(c)[0]]):tiers(a,i,c.loc[mask],.65,True,min_pct=12,fontsize=4.7,one_dec=(i==2))
 for spine in a.spines.values():spine.set_visible(False)
 tierlegend(fig,120,y+h+1.6,55)

def density_panel(fig,c,design):
 groups=[ns_masks(c)[1],ns_masks(c)[2],ns_masks(c)[0]];x=np.linspace(0,100,350);dens=[]
 for name,mask,col in groups:
  g=c.loc[mask];den=gaussian_kde(g.gciri)(x);dens.append(pd.DataFrame({'gciri':x,'density':den,'group':name}))
 if design=='A':
  for k,((name,mask,col),frame) in enumerate(zip(groups,dens)):
   if name=='All':col=P['teal']
   g=c.loc[mask];den=frame.density.to_numpy();a=axis_mm(fig,[112,[48.5,35.8,23.2][k],66,10.2]);a._bottom_panel='e';a.fill_between(x,den,color=col,alpha=.30,lw=0);a.plot(x,den,color=col,lw=1.4)
   a.scatter(float(g.gciri.median()),0,marker='D',s=13,fc='white',ec='#000000',lw=.75,zorder=6)
   a.text(.01,.80,name,transform=a.transAxes,fontsize=5.8,color=col)
   a.set(xlim=(0,100),ylim=(-den.max()*.10,den.max()*1.65),yticks=[],xticks=[0,50,100] if k==2 else []);clean_ax(a,left=False);a.tick_params(labelsize=5.2,pad=1,length=2)
   if k==0:a.legend([Line2D([],[],marker='D',ls='none',mfc='white',mec='#000000',ms=3.3)],['City median'],loc='lower right',bbox_to_anchor=(1.0,1.02),frameon=False,fontsize=4.9,handlelength=.8,handletextpad=.25)
  regime_strip(fig,c)
 elif design=='B':
  a=axis_mm(fig,[109,30,69,35]);a._bottom_panel='e';xx=np.linspace(0,100,501);ys=[]
  for name,mask,col in groups:
   if name=='All':col=P['teal']
   vals=np.sort(c.loc[mask,'gciri']);yy=100*(1-np.searchsorted(vals,xx,side='left')/len(vals));ys.append(yy);a.plot(xx,yy,color=col,lw=1.5 if name!='All' else 1.3,label=name)
   at={'North':78,'South':26,'All':49}[name];j=np.argmin(abs(xx-at));a.text(xx[j]+1,yy[j]+3,name,color=col,fontsize=5.6)
  a.fill_between(xx,ys[0],ys[1],color='#E8EEF3',zorder=0);a.set(xlim=(0,100),ylim=(0,108),xticks=[0,50,100],yticks=[0,50,100],xlabel='GCIRI threshold',ylabel='Cities ≥ threshold (%)');clean_ax(a);a.tick_params(labelsize=5.6);a.xaxis.label.set_fontsize(6);a.yaxis.label.set_fontsize(6)
  regime_strip(fig,c,11,10)
 else:
  a=axis_mm(fig,[109,32,69,33]);a._bottom_panel='e'
  for (name,mask,col),frame in zip(groups,dens):
   if name=='All':col=P['teal']
   a.fill_between(x,frame.density,color=col,alpha=.16,lw=0);a.plot(x,frame.density,color=col,lw=1.3,label=name)
  a.set(xlim=(0,100),yticks=[],xticks=[]);clean_ax(a,left=False);a.legend(loc='upper left',frameon=False,fontsize=5.8)
  b=axis_mm(fig,[109,11,69,16]);b._bottom_panel='e'
  for i,(name,mask,col) in enumerate(groups):
   if name=='All':col=P['teal']
   g=c.loc[mask];q=g.gciri.quantile([.1,.25,.5,.75,.9]);b.hlines(i,q.loc[.1],q.loc[.9],color=col,lw=.65);capsule(b,q,weighted_mean(g),i,col)
  b.set(xlim=(0,100),ylim=(2.5,-.5),yticks=range(3),yticklabels=['North','South','All'],xticks=[0,50,100],xlabel='GCIRI');clean_ax(b);b.tick_params(labelsize=5.7)
 return pd.concat(dens)

def assert_no_vertical_dashed(fig):
 axes=[a for a in fig.axes if hasattr(a,'_bottom_panel')];count=0
 for ax in axes:
  for line in ax.lines:
   xx=np.asarray(line.get_xdata());yy=np.asarray(line.get_ydata())
   if len(xx)>1 and np.ptp(xx)==0 and np.ptp(yy)>0 and line.get_linestyle() not in ['-','None','none','']:count+=1
 assert count==0,count
 return {'bottom_panel_axes':len(axes),'vertical_dashed_lines':count}

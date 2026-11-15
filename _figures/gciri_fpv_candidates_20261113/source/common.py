"""Offline FPV candidates; shared palette, truth loader and export contracts."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
import cartopy.crs as ccrs
import geopandas as gpd
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from _code.plotting_v28_full5862 import development_mode_analysis as D
from _code.plotting_v28_full5862._shared import apply_style,normalize_fonts,FULL_GCIRI_REL
import fpv_style_reference as fpv
apply_style(matplotlib)
P={'blue':'#5882A6','teal':'#598C78','rose':'#C4646C','blush':'#E3B4B6','ice':'#A4BED1','plum':'#746296','ink':'#000000','slate':'#000000','land':'#F2F5F8','ocean':'#FFFFFF','north':'#4C7A99','south':'#C4646C'}
CAPS=['absorptive_strength','response_strength','restorative_strength']
CNAME=['Absorption','Response','Restoration']
CC=['#C4646C','#598C78','#746296']
CC_EDGE=['#9E3B45','#3B735F','#5A4878']
TIER_COLORS=['#C4646C','#598C78','#4C7A99']
TIER_EDGES=['#9E4750','#3B735F','#355973']
CC_SOFT=['#F0D6D8','#D3E5DD','#DFD9EA']
MC=['#4C7A99','#6A90B0','#598C78','#7C6896','#B57E48','#C4646C']
MC_EDGE=['#355973','#4C708C','#3B735F','#5A4878','#8A5B2C','#9E4750']
REGIONS=['Europe','Oceania','Americas','East & Southeast Asia','Africa','South, Central & West Asia']
RLABEL=['Europe','Oceania','Americas','E & SE Asia','Africa','S, C & W Asia']
INCOMES=['High income','Upper middle income','Lower middle income','Low income']
IC=['#4C7A99','#598C78','#746296','#C4646C']
INCOME_COLORS=dict(zip(INCOMES,IC))
REGION_COLORS=dict(zip(REGIONS,['#4C7A99','#6A90B0','#598C78','#746296','#B57E48','#C4646C']))
import os
RAMPS={'yellow':['#C83E4B','#E26A58','#F4AE5C','#FAD975','#F7F5EE','#A9D0EA','#4684B8','#1D5486'],'purple':['#C83E58','#DF6588','#C67CB8','#8F6BBF','#6B88CC','#3E78B0','#1D5486']}
ORANGE_SCORE=['#C2364E','#DD5048','#EA7232','#F4963C','#F7EFE7','#7CB4DC','#3A78B0','#1B4F82']
ROSE_SLATE_SCORE=['#C4646C','#D88A88','#EBC2B8','#F5F2EC','#B8D4C8','#689B88','#5882A6','#4C7A99']
HEAT_DEFICIT=['#46718E','#417578','#477A65','#67794B','#966D3F','#AA6051','#B15B61']
RAMPS['orange']=ORANGE_SCORE
RAMPS['rose_slate']=ROSE_SLATE_SCORE
RAMP_NAME=os.environ.get('FPV_RAMP','rose_slate');ANCHORS_SCORE=RAMPS[RAMP_NAME];ANCHORS_DEFICIT=ANCHORS_SCORE[::-1]
SCORE_ANCHORS=ANCHORS_SCORE
ANCHORS=ANCHORS_DEFICIT
from matplotlib.colors import LinearSegmentedColormap,Normalize
NORM=Normalize(0,100)
CMAP_RESILIENCE_SCORE=LinearSegmentedColormap.from_list('score_rose_pearl_slate',ANCHORS_SCORE,N=1024)
CMAP_DEFICIT_SHARE=LinearSegmentedColormap.from_list('deficit_slate_pearl_rose',ANCHORS_DEFICIT,N=1024)
CMAP_DEFICIT_HEAT=LinearSegmentedColormap.from_list('deficit_slate_plum_rose',HEAT_DEFICIT,N=1024)
CMAP=CMAP_RESILIENCE_SCORE
matplotlib.rcParams.update({'figure.facecolor':'#FFFFFF','axes.facecolor':'#FFFFFF','text.color':P['ink'],'axes.labelcolor':P['ink'],'xtick.color':P['slate'],'ytick.color':P['slate'],'axes.edgecolor':P['slate'],'grid.color':'#D2D8DC','axes.linewidth':.6})
def data():
 c=D.load_mode_city_data();assert len(c)==5862 and c.city.nunique()==5862
 assert c.gciri.between(0,100).all();assert np.allclose(c.absorptive_strength,100*c.f_city)
 return c

def light(color,amount=.75):return np.array(to_rgb(color))*(1-amount)+amount

def normalize_fonts(fig):
 from matplotlib.text import Text
 for t in fig.findobj(Text):
  t.set_fontfamily('Times New Roman');t.set_alpha(1)
  rgb=np.array(to_rgb(t.get_color()));preserve=t.get_gid() in ('preserve_color','white_text','mode_code') or np.allclose(rgb,1) or np.ptp(rgb)>.05
  if not preserve and np.ptp(rgb)<.05 and rgb.max()<.85:t.set_color('#000000')
 for ax in fig.axes:
  ax.xaxis.label.set_fontweight('normal');ax.yaxis.label.set_fontweight('normal')
  ax.tick_params(colors='#000000')
  for spine in ax.spines.values():
   if spine.get_visible() and spine.get_linestyle()=='solid':spine.set_edgecolor('#000000')

def axis_mm(fig, box_mm, fig_size_mm=None):
 w,h=fig_size_mm or fig.get_size_inches()*25.4
 x,y,ww,hh=box_mm
 return fig.add_axes([x/w,y/h,ww/w,hh/h])

def text_mm(fig,x,y,s,fig_size_mm=None,**kw):
 w,h=fig_size_mm or fig.get_size_inches()*25.4
 return fig.text(x/w,y/h,s,**kw)

def tag_mm(fig,x,y,s,fig_size_mm=None):
 return text_mm(fig,x,y,s,fig_size_mm,fontsize=10,fontweight='bold',va='top',color=P['ink'])

def label(ax,letter):
 pos=ax.get_position();w,h=ax.figure.get_size_inches()*25.4
 tag_mm(ax.figure,max(2,pos.x0*w-4),min(h-2,pos.y1*h+4),letter,(w,h))

def clean_ax(ax,grid=None,left=True,bottom=True):
 for side in ['top','right']:ax.spines[side].set_visible(False)
 ax.spines['left'].set_visible(left);ax.spines['bottom'].set_visible(bottom)
 ax.tick_params(length=2.5,width=.5,pad=2)
 if grid:ax.grid(axis=grid,lw=.35,alpha=.7)
 ax.set_axisbelow(True)

def clean(ax):clean_ax(ax,grid='x')

def map_mm(fig,box_mm,c,wash=False,wash_alpha=.90):
 size=tuple(fig.get_size_inches()*25.4)
 ax=fpv.add_map(fig,box_mm,fig_size_mm=size,fontsize=7.2,draw_features=False)
 ax.set_facecolor(P['ocean']);ax._wash_alpha=wash_alpha;world(ax,c,wash);return ax

def world(ax,c,wash=False):
 path=ROOT/'_data/natural_earth/ne_10m_admin_0_countries.shp'
 geo=gpd.read_file(path);iso=geo['ISO_A3_EH'].where(geo['ISO_A3_EH'].isin(c.iso3),geo['ADM0_A3']);geo['display']=geo.geometry.simplify(.10,preserve_topology=True)
 country=c.groupby('iso3').apply(lambda g:np.average(g.gciri,weights=g.pop_2025),include_groups=False)
 for code,shape in zip(iso,geo.display):
  color=light(CMAP_RESILIENCE_SCORE(NORM(country[code])),.22) if wash and code in country else P['land']
  ax.add_geometries([shape],ccrs.PlateCarree(),facecolor=color,edgecolor='#A8B2B8',linewidth=.20,alpha=getattr(ax,'_wash_alpha',1),zorder=0)
 coast=unary_union(list(geo.display)).boundary
 ax.add_geometries([coast],ccrs.PlateCarree(),facecolor='none',edgecolor='#3E4850',linewidth=.35,zorder=1)

def source(stem,frame):
 frame.to_csv(OUT/'source_data'/f'{stem}_v2.csv',index=False)

def assert_no_caption_text(fig):
 assert fig._suptitle is None
 assert not any(ax.get_title() or ax.get_title(loc='left') or ax.get_title(loc='right') for ax in fig.axes)

def export(fig,stem,c,caption):
 # The installed standards module does not yet expose assert_no_caption_text;
 # enforce its title prohibition locally, then inspect every actual PNG.
 assert_no_caption_text(fig)
 assert np.allclose(fig.get_facecolor()[:3],[1,1,1])
 assert all(np.allclose(ax.get_facecolor()[:3],[1,1,1]) or np.allclose(ax.get_facecolor()[:3],to_rgb('#F9FBFD')) for ax in fig.axes),[(ax.get_facecolor()) for ax in fig.axes]
 normalize_fonts(fig);fig.canvas.draw()
 from matplotlib.text import Text
 renderer=fig.canvas.get_renderer();clipped=[]
 for txt in fig.findobj(Text):
  if txt.get_visible() and txt.get_text().strip():
   bb=txt.get_window_extent(renderer)
   if bb.x0 < -1 or bb.y0 < -1 or bb.x1 > fig.bbox.x1+1 or bb.y1 > fig.bbox.y1+1:clipped.append(txt.get_text())
 assert not clipped,('Text outside canvas',clipped)
 fig.savefig(OUT/f'{stem}.png',dpi=300,facecolor='white')
 fig.savefig(OUT/f'{stem}.pdf',facecolor='white')
 manifest={'candidate_id':stem,'revision':4,'status':'candidate_not_promoted','rows':len(c),'truth_source':str(FULL_GCIRI_REL),'truth_sha256':hashlib.sha256((ROOT/FULL_GCIRI_REL).read_bytes()).hexdigest(),'script':'source/render_'+stem.split('_')[0]+'.py','dpi':300,'palette':P,'palette_interpolation':'Linear RGB with neutral pearl midpoint','caption':caption,'formal_assets_modified':False,'map_audits':[ax._unified_map_audit for ax in fig.axes if hasattr(ax,'_unified_map_audit')],'geometry_audit':getattr(fig,'_geometry_audit',{}),'layout_units':'millimetres','panel_count':getattr(fig,'_panel_count',None),'inset_reports':getattr(fig,'_inset_reports',[]),'ramp':RAMP_NAME,'semantic_colormaps':{'score_0_to_100':SCORE_ANCHORS,'deficit_share_0_to_100':ANCHORS}}
 (OUT/f'{stem}.source.json').write_text(json.dumps(manifest,indent=2)+'\n');plt.close(fig)

from functools import lru_cache
from scipy.stats import gaussian_kde
from matplotlib.patches import PathPatch,Polygon,Rectangle
from matplotlib.path import Path as MPath
import insets_v16 as iv

@lru_cache(None)
def geography():
 g=gpd.read_file(ROOT/'_data/natural_earth/ne_10m_admin_0_countries.shp');g.geometry=g.geometry.simplify(.08,preserve_topology=True);return g

INSET_REGIONS=[('ena','Eastern North America',(-90,-70,35,46),'#3E4C59'),('eur','Western Europe',(-2,17,44,54),'#4C7A99'),('ind','Indo-Gangetic Plain',(72,89,18,30),'#B8525A'),('chn','Yangtze & East China',(113,123,22,35),'#746296'),('jpn','Japan',(130,142,31,40),'#598C78'),('lap','La Plata Basin',(-65,-45,-38,-22),'#9E3B45')]
def inset_specs():return [iv.InsetSpec(k,name,box,col,max_mag=2.7) for k,name,box,col in INSET_REGIONS]

def draw_six_insets(fig,ax_map,specs,draw_fn,fig_mm):
 original=iv.Placer
 pacific=getattr(ax_map,'_pacific_keys',{'ena','lap'})
 class PacificPlacer(original):
  def candidates(self,s,keep=1500):
   rows=super().candidates(s,keep)
   if getattr(self.f.ax,'_freeze_fig4_geometry',False):
    old=json.loads((OUT/'archive-v2-epoch15/fig4_fpv_v2.source.json').read_text())['inset_reports'][0]['insets']
    target=next(r for r in old if r['region']==s.label)['inset_mm_x_y_w_h']
    row=min(rows,key=lambda r:sum((v-t)**2 for v,t in zip([r[4],r[5],r[2],r[3]],target)))
    x,y,w,h=target;return [(row[0],row[1],w,h,x,y,row[6])] 
   if s.key not in pacific:return rows
   accepted=[]
   for row in rows:
    _,_,w,h,x,y,_=row
    screen=self.f.mm_to_disp([[x+w/2,y+h/2]])
    point=self.f.ax.transData.inverted().transform(screen)[0]
    lon,lat=ccrs.PlateCarree().transform_point(*point,self.f.ax.projection)
    if -175 < lon < -110 and ((15<lat<40) if s.key=='ena' else (-50<lat<-15)):accepted.append(row)
   return accepted
 oldnear=iv.NEAR_FRAC
 try:
  iv.Placer=PacificPlacer;iv.NEAR_FRAC=.24
  report=iv.place_and_draw(fig,ax_map,specs,ax_map._city_artists,draw_fn,fig_mm)
 finally:iv.Placer=original;iv.NEAR_FRAC=oldnear
 report['placement_policy']='Americas zoom centres constrained to eastern Pacific(-175..-100longitude);near search allowance0.24mapwidth. Non-Americas retain near-distance objective.'
 if not hasattr(fig,'_inset_reports'):fig._inset_reports=[]
 fig._inset_reports.append(report)
 print('INSET_REPORT',json.dumps({'placed':len(report['insets']),'dropped':report['dropped']}),flush=True)
 return report

def local_inset_base(ax):
 ax.set_facecolor(P['ocean'])
 # Local cached geometries keep rendering offline and preserve source module.
 for geom in geography().geometry:ax.add_geometries([geom],ccrs.PlateCarree(),facecolor=P['land'],edgecolor='#D0D8E0',lw=.18,zorder=0)

def size_area(pop):return np.choose(np.digitize(pop,[5e5,1e6,5e6,1e7]),[1.5,2.8,5,9,15])

def cities_map(ax,c,kind='score',inset=False,mag=1):
 d=c.sort_values('pop_2025');sz=size_area(d.pop_2025.to_numpy())*min(mag,2.3)
 if kind=='score':cols=d.gciri;cmap=CMAP_RESILIENCE_SCORE
 elif kind=='weak':cols=d.weakest_dimension.map(dict(zip(['absorptive','response','restorative'],CC)));cmap=None
 elif kind=='mode':cols=d.mode_code.map({f'M{i+1}':v for i,v in enumerate(MC)});cmap=None
 else:cols=np.where(d.gciri.lt(40),TIER_COLORS[0],np.where(d.gciri.lt(70),TIER_COLORS[1],TIER_COLORS[2]));cmap=None
 kw={'cmap':cmap,'norm':NORM} if cmap else {}
 sc=ax.scatter(d.lon,d.lat,c=cols,s=sz,edgecolor='white',lw=.12 if not inset else .18,alpha=getattr(ax,'_city_alpha',.92),transform=ccrs.PlateCarree(),zorder=3,rasterized=True,**kw)
 if not inset:ax._city_artists=[sc]
 return sc

def add_zoom_system(fig,ax,c,kind):
 ax._freeze_fig4_geometry=(kind=='weak')
 def draw(ia,spec,mag):
  local_inset_base(ia);lo,hi,la,ha=spec.box;q=c[c.lon.between(lo-1,hi+1)&c.lat.between(la-1,ha+1)];cities_map(ia,q,kind,True,mag)
  if kind in ['score','mode']:
   ia.set_facecolor('white');labels={'ena':'E. N. America','eur':'W. Europe','ind':'Indo-Gangetic','chn':'East China','jpn':'Japan','lap':'La Plata'};ia.text(.5 if spec.key=='chn' else .03,.97,labels[spec.key],transform=ia.transAxes,ha='center' if spec.key=='chn' else 'left',va='top',fontsize=5.0 if spec.key=='chn' else 5.5,fontweight='bold',bbox={'fc':'white','ec':'none','alpha':.9,'pad':.5},zorder=8)
 ax._pacific_keys={'ena','lap'}
 return draw_six_insets(fig,ax,inset_specs(),draw,tuple(fig.get_size_inches()*25.4))

def categorical_country(ax,c,mapping,colors,mixed=()):
 for row in geography().itertuples():
  code=row.ISO_A3_EH if row.ISO_A3_EH in mapping or row.ISO_A3_EH in mixed else row.ADM0_A3
  if code in mapping:ax.add_geometries([row.geometry],ccrs.PlateCarree(),facecolor=light(colors[mapping[code]],.20),edgecolor='#D0D8E0',lw=.16,zorder=1)
  elif code in mixed:ax.add_geometries([row.geometry],ccrs.PlateCarree(),facecolor='#F2F5F8',edgecolor='#D0D8E0',lw=.16,hatch='////',zorder=1)

def ns_masks(c):
 n=c.income_group.eq(INCOMES[0]);return [('All',np.ones(len(c),bool),P['ink']),('North',n,P['north']),('South',c.income_group.notna()&~n,P['south'])]

def weighted_mean(d,col='gciri'):return np.average(d[col],weights=d.pop_2025)

def gaussian_profile(c,coord,grid,sigma,mask):
 d=c.loc[mask];w=np.exp(-.5*((grid[:,None]-d[coord].to_numpy()[None,:])/sigma)**2);den=w.sum(1);m=(w@d.gciri.to_numpy())/den
 neff=den**2/(w*w).sum(1);var=(w*(d.gciri.to_numpy()[None,:]-m[:,None])**2).sum(1)/den;se=np.sqrt(var/np.maximum(neff,1))
 return m,se,neff

def draw_continuous_profile(ax,c,coord,vertical=False):
 grid=np.linspace(-55,68,180) if vertical else np.linspace(-130,155,240);sig=4.5 if vertical else 6.5;rows=[];bundles=[]
 for name,mask,col in ns_masks(c):
  for bw in np.linspace(2.5,7.5,16):
   curve,_,_=gaussian_profile(c,coord,grid,bw,mask);bundles.extend({'coordinate':v,'group':name,'bandwidth_degrees':bw,'mean':m} for v,m in zip(grid,curve))
   if vertical:ax.plot(curve,grid,color=col,lw=.45,alpha=.18)
   else:ax.plot(grid,curve,color=col,lw=.45,alpha=.18)
  m,se,neff=gaussian_profile(c,coord,grid,sig,mask)
  if vertical:ax.plot(m,grid,color=col,lw=1.6,label=name)
  else:ax.plot(grid,m,color=col,lw=1.6,label=name)
  rows.extend({'coordinate':q,'group':name,'mean':v,'se':s,'effective_n':n,'sigma_degrees':sig} for q,v,s,n in zip(grid,m,se,neff))
 if vertical:
  for v in [40,70]:ax.axvline(v,color=P['slate'],lw=.4,ls='--')
  ax.set(xlim=(0,100),ylim=(-55,68),xticks=[0,50,100],yticks=[-30,0,30,60],xlabel='GCIRI');ax.yaxis.tick_right();ax.set_yticklabels(['30°S','0°','30°N','60°N']);clean_ax(ax,left=False);ax.spines['right'].set_visible(True)
 else:
  for v in [40,70]:ax.axhline(v,color=P['slate'],lw=.4,ls='--')
  ax.set(xlim=(-130,155),ylim=(0,100),xticks=[-120,-60,0,60,120],yticks=[0,50,100],ylabel='GCIRI');ax.set_xticklabels(['120°W','60°W','0°','60°E','120°E']);clean_ax(ax)
 ax.tick_params(labelsize=6)
 ax._bundle_export=pd.DataFrame(bundles)
 return pd.DataFrame(rows)

def quantile_track(ax,d,y,col,scale=.15,weighted=True):
 q=d.gciri.quantile([.05,.25,.5,.75,.95]);ax.hlines(y,q.iloc[0],q.iloc[-1],color=col,lw=.65);ax.hlines(y,q.loc[.25],q.loc[.75],color=col,lw=3)
 ax.scatter(q.loc[.5],y,marker='D',s=10,facecolor='white',edgecolor=col,lw=.6,zorder=4)
 if weighted:ax.scatter(weighted_mean(d),y,s=17,facecolor='none',edgecolor=P['ink'],lw=.7,zorder=5)

def bezier_band(ax,x0,l0,h0,x1,l1,h1,color,alpha=.22):
 xm=(x0+x1)/2;v=[(x0,l0),(xm,l0),(xm,l1),(x1,l1),(x1,h1),(xm,h1),(xm,h0),(x0,h0),(x0,l0)];codes=[MPath.MOVETO]+[MPath.CURVE4]*3+[MPath.LINETO]+[MPath.CURVE4]*3+[MPath.CLOSEPOLY]
 ax.add_patch(PathPatch(MPath(v,codes),fc=color,ec='none',alpha=alpha,zorder=1))

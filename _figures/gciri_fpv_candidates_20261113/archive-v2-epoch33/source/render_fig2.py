import os,sys
os.environ['FPV_RAMP']=sys.argv[1] if len(sys.argv)>1 else 'rose_slate'
from common import *
from _code.plotting_v28_full5862.fig2_redesign_candidates import _north_south_profile
from fig2_variants import profiles
from fig2_bottom_designs import region_panel,density_panel,assert_no_vertical_dashed
import shutil

def render(design='A'):
 variant='C'
 c=data();W,H=183,172;fig=plt.figure(figsize=(W/25.4,H/25.4));fig._panel_count=5
 a=map_mm(fig,[12.5,91.5,146.5,64.5],c,True,wash_alpha=.90);a.set_aspect('equal');a.apply_aspect();pos=a.get_position();a._city_alpha=.92;cities_map(a,c)
 bottom,top=pos.y0*H,pos.y1*H;tag_mm(fig,3,top+8,'a')
 b=axis_mm(fig,[161.5,bottom,11,top-bottom]);tag_mm(fig,156,top+8,'b');lat_display=profiles(b,c,'lat',variant,True)
 cb=axis_mm(fig,[48,top+2.3,72,2.5]);fpv.smooth_colorbar(fig,cb,CMAP_RESILIENCE_SCORE,NORM,[20,40,60,80],label=None,fontsize=6);cb.xaxis.tick_top();cb.tick_params(pad=1);text_mm(fig,84,top+10.4,'GCIRI',fontsize=6,va='center',ha='center')
 cax=axis_mm(fig,[pos.x0*W,bottom-18, pos.width*W,10.5]);tag_mm(fig,3,bottom-2,'c');lon_display=profiles(cax,c,'lon',variant)
 if variant!='B':cax.legend(loc='lower left',ncol=3,fontsize=5.5,frameon=False,handlelength=1.3,columnspacing=.8)
 leg=axis_mm(fig,[.4,141,9,16]);leg.axis('off')
 for i,(name,sz) in enumerate(zip(['0.1–0.5M','0.5–1M','1–5M','≥5M'],[1.5,2.8,5,11])):leg.scatter(.10,.85-i*.23,s=sz,fc='white',ec=P['slate'],lw=.5);leg.text(.24,.85-i*.23,name,fontsize=4.8,va='center')
 leg.set(xlim=(0,1),ylim=(0,1));tag_mm(fig,3,71,'d');regional=region_panel(fig,c,design)
 tag_mm(fig,103,71,'e');dens=density_panel(fig,c,design)
 regime=[]
 for i,(name,mask) in enumerate([('Low',c.gciri.lt(40)),('Mid',c.gciri.between(40,70,inclusive='left')),('High',c.gciri.ge(70))]):
  n=100*mask.mean();pop=100*c.loc[mask,'pop_2025'].sum()/c.pop_2025.sum();regime.append({'regime':name,'city_pct':n,'population_pct':pop})
 for plotax in fig.axes:plotax.xaxis.labelpad=1;plotax.yaxis.labelpad=1
 source('fig2_longitude_profile',_north_south_profile(c,'lon',np.arange(-180,181),bandwidth=6));source('fig2_latitude_profile',_north_south_profile(c,'lat',np.arange(-60,91),bandwidth=4))
 source('fig2_longitude_bundles',cax._bundle_export);source('fig2_latitude_bundles',b._bundle_export);source('fig2_display_longitude_profile',lon_display);source('fig2_display_latitude_profile',lat_display);source('fig2_region_quantiles',regional);source('fig2_city_map',c[['city','iso3','lon','lat','gciri','pop_2025']]);source('fig2_density',dens);source('fig2_regime_shares',pd.DataFrame(regime))
 add_zoom_system(fig,a,c,'score')
 normalize_fonts(fig);fig.canvas.draw();renderer=fig.canvas.get_renderer();mm=25.4/fig.dpi
 from shapely.geometry import box as bbox_shape,Polygon as GeoPolygon
 def rectgap(a,b):return np.hypot(max(a.x0-b.x1,b.x0-a.x1,0),max(a.y0-b.y1,b.y0-a.y1,0))*mm
 legbb=leg.get_window_extent(renderer);ticks=[v for v in a.texts if v.get_gid()=='latitude_label'];gaps=[rectgap(legbb,v.get_window_extent(renderer)) for v in ticks]
 spine=a.spines['geo'];verts=spine.get_transform().transform(spine.get_path().vertices);spinegap=GeoPolygon(verts).distance(bbox_shape(*legbb.extents))*mm
 assert len(gaps)==6 and min(gaps)>=3,(gaps,spinegap);assert spinegap>=3,spinegap
 colourgap=(cb.get_position().y0-a.get_position().y1)*H;assert 2<=colourgap<=2.5,colourgap
 assert 5.5<=bottom-cax.get_position().y1*H<=9
 assert np.isclose(b.get_position().height,a.get_position().height) and np.isclose(cax.get_position().width,a.get_position().width)
 fig._geometry_audit={'bubble_legend_to_latitude_labels_mm':gaps,'bubble_legend_to_map_spine_mm':spinegap,'colourbar_to_map_mm':colourgap,'map_aspect':float(a.get_aspect()),'map_box_mm':[pos.x0*W,pos.y0*H,pos.width*W,pos.height*H],'longitude_profile_height_mm':10.5,'latitude_matches_map_height':True,'longitude_matches_map_width':True,'candidate':variant,'bottom_design':design,'bottom_panel_audit':assert_no_vertical_dashed(fig),'latitude_profile_width_mm':11,'map_to_lon_profile_gap_mm':bottom-cax.get_position().y1*H}
 stem=f'fig2_design_{design}'
 export(fig,stem,c,'Global assessed-city geography; invariant natural Robinson map and kernel-weighted global/North/South profiles. Lower panels compare regional distributions and hemisphere distributions. Design '+design+'. Quantiles describe observed city-score distributions; mean dots are population weighted, tier shares are city weighted. No vertical dashed reference lines in lower panels. Source tables retain all5862cities and unchanged statistics.')
 if design=='A':
  for alias in ['fig2_fpv_v2','fig2_rose_slate']:
   for ext in ['png','pdf','source.json']:shutil.copy2(OUT/f'{stem}.{ext}',OUT/f'{alias}.{ext}')
if __name__=='__main__':
 for design in ['A','B','C']:render(design)

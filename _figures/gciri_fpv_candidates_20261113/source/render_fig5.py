from common import *

# Epoch38 permits figure styling only; historical source CSVs are immutable.
def source(stem,frame):
 path=OUT/'source_data'/f'{stem}_v2.csv'
 assert path.is_file(),('Unapproved new source table',str(path))
 assert path.read_bytes()==frame.to_csv(index=False).encode('utf-8'),('Frozen source data differ',str(path))
 return path.name


def xy(v):
 p=np.asarray(v,float);p=p/p.sum(axis=-1,keepdims=True);return np.column_stack([p[:,1]+.5*p[:,2],np.sqrt(3)/2*p[:,2]])

def render():
 c=data();fig=plt.figure(figsize=(183/25.4,192/25.4));fig._panel_count=4;ports=D.compute_country_mode_portfolios(c);p=ports[ports.n_cities.ge(3)].copy();arr=np.sort(p[[f'share_m{i}' for i in range(1,7)]].values,axis=1);p['dominant_confirmed']=arr[:,-1]-arr[:,-2]>=10;assert p.dominant_confirmed.sum()==118
 dom=p[p.dominant_confirmed].set_index('iso3').dominant_mode_code.to_dict();mixed=p.loc[~p.dominant_confirmed,'iso3'].tolist()
 a=map_mm(fig,[11,115,165,70],c);tag_mm(fig,3,189,'a');categorical_country(a,c,dom,{f'M{i+1}':col for i,col in enumerate(MC)},mixed);a._city_alpha=.88;cities_map(a,c,'mode')
 a.legend([Line2D([],[],marker='o',ls='none',color=col,ms=3.5) for col in MC]+[Rectangle((0,0),1,1,fc='#F2F5F8',ec=P['slate'],lw=.3,hatch='////')],[f'P{i}' for i in range(1,7)]+['Mixed'],ncol=7,loc='lower center',bbox_to_anchor=(.5,-.15),frameon=False,fontsize=6.1,handlelength=1,columnspacing=.9)
 values=c[CAPS].values;points=xy(values);codes=[f'M{i}' for i in range(1,7)];profiles=c.groupby('mode_code')[['gciri']+CAPS].mean().reindex(codes);centres=xy(profiles[CAPS].values)
 # The triangle is an affine barycentric sub-simplex, preserving all three grid families.
 b=axis_mm(fig,[6,-2,74,88]);tag_mm(fig,3,100,'b');base=np.array([.19,.19,.16]);span=1-base.sum();vertices=xy(np.array([base+[span,0,0],base+[0,span,0],base+[0,0,span]]));tri=Polygon(vertices,closed=True,fc='#FFFFFF',ec='#000000',lw=.75);b.add_patch(tri)
 for i in range(3):
  for frac in [.25,.5,.75]:
   q1=base.copy();q2=base.copy();q1[i]+=span*frac;q2[i]+=span*frac;q1[(i+1)%3]+=span*(1-frac);q2[(i+2)%3]+=span*(1-frac);line=xy([q1,q2]);b.plot(line[:,0],line[:,1],color='#D6E0E4',lw=.4,zorder=1)
 colors=[MC[int(code[1])-1] for code in c.mode_code];sc=b.scatter(points[:,0],points[:,1],s=3.2,c=colors,alpha=.52,lw=0,rasterized=True,zorder=2);sc.set_clip_path(tri)
 x=np.linspace(vertices[:,0].min(),vertices[:,0].max(),140);y=np.linspace(vertices[:,1].min(),vertices[:,1].max(),140);xx,yy=np.meshgrid(x,y);z=gaussian_kde(points.T)(np.vstack([xx.ravel(),yy.ravel()])).reshape(xx.shape);bT=yy/(np.sqrt(3)/2);bR=xx-.5*bT;bA=1-bR-bT;inside_grid=(bA>=base[0])&(bR>=base[1])&(bT>=base[2]);z=np.where(inside_grid,z,np.nan);lev=np.unique(np.nanquantile(z,[.4,.6,.75,.85,.93,.98]));contours=b.contour(xx,yy,z,levels=lev,colors='#5A6B78',linewidths=.45,alpha=.8,zorder=3);contours.set_clip_path(tri);core=b.contourf(xx,yy,z,levels=lev[-3:],colors=['#C5D6E2','#A4BED1'],alpha=.28,zorder=1);core.set_clip_path(tri)
 # Explicitly staggered leaders keep all six labels apart outside the centre cluster.
 for i,(code,row) in enumerate(profiles.iterrows()):
  q=centres[i];b.scatter(*q,marker='D',s=18,fc=MC[i],ec='white',lw=.65,zorder=12)
 vectors=[]
 for start,end in [('M5','M3'),('M2','M1')]:
  i=int(start[1])-1;j=int(end[1])-1;q=centres[i];r=centres[j];vectors.append({'from':start,'to':end,'x0':q[0],'y0':q[1],'x1':r[0],'y1':r[1],'meaning':'Hypothetical centroid link, not observed/predicted/optimal or a one-capacity intervention'})
 # Interior side ticks omit all corner values; use outward geometric normals.
 left_ticks=[];right_ticks=[]
 for t in [.2,.4,.6,.8]:
  q=vertices[0]*(1-t)+vertices[1]*t;b.text(q[0],q[1]-.027,f'{100*(base[1]+span*t):.0f}',ha='center',va='top',fontsize=6.8)
  q=vertices[1]*(1-t)+vertices[2]*t;right_ticks.append(b.text(q[0]+.027,q[1]+.012,f'{100*(base[2]+span*t):.0f}',ha='center',va='center',fontsize=6.8,rotation=-60))
  q=vertices[2]*(1-t)+vertices[0]*t;left_ticks.append(b.text(q[0]-.027,q[1]+.012,f'{100*(base[0]+span*t):.0f}',ha='center',va='center',fontsize=6.8,rotation=60))
 b.text(.50,vertices[0,1]-.075,'Response share (%)',ha='center',fontsize=7)
 b.text(.31,.33,'Absorptive share (%)',ha='center',fontsize=7,rotation=60,rotation_mode='anchor')
 b.text(.69,.33,'Restorative share (%)',ha='center',fontsize=7,rotation=-60,rotation_mode='anchor')
 b.set(xlim=(.24,.76),ylim=(.06,.56),aspect='equal');b.axis('off')
 # Six true centroids are close by construction: enlarge their actual coordinate region.
 detail=axis_mm(fig,[4,70.5,29,25]);detail.set_facecolor('#F9FBFD');low=np.array([.484,.242]);high=np.array([.508,.289]);assert ((centres>=low)&(centres<=high)).all()
 from matplotlib.patches import Ellipse
 import matplotlib.patheffects as pe
 gx=np.linspace(low[0],high[0],80);gy=np.linspace(low[1],high[1],80);gxx,gyy=np.meshgrid(gx,gy);gz=gaussian_kde(points.T)(np.vstack([gxx.ravel(),gyy.ravel()])).reshape(gxx.shape);detail.contour(gxx,gyy,gz,levels=5,colors='#AABBC6',linewidths=.35,alpha=.65)
 # Descriptive covariance ellipses show within-pattern city spread,not centroid confidence.
 local_c=((points>=low)&(points<=high)).all(axis=1);detail.scatter(points[local_c,0],points[local_c,1],s=2,c=np.asarray(colors)[local_c],alpha=.16,lw=0,rasterized=True,zorder=1)
 ellipse_rows=[];ellipses=[];detail_pills=[]
 for i,code in enumerate(codes):
  v=points[c.mode_code.eq(code)];cov=np.cov(v.T);eig,vec=np.linalg.eigh(cov);angle=np.degrees(np.arctan2(vec[1,1],vec[0,1]));ell=Ellipse(centres[i],.2*np.sqrt(eig[1]),.2*np.sqrt(eig[0]),angle=angle,fc=light(MC[i],.83),ec=MC[i],alpha=.24,lw=.55,zorder=2);detail.add_patch(ell);ellipses.append(ell);ellipse_rows.append({'mode_code':code,'cov_xx':cov[0,0],'cov_xy':cov[0,1],'cov_yy':cov[1,1],'meaning':'0.1-standard-deviation descriptive city-composition spread,not confidence ellipse'})
  detail.scatter(*centres[i],marker='D',s=52,fc=MC[i],ec='white',lw=1,zorder=6)
  # Vertical order follows the actual centroid order; all pills occupy the clear left margin.
  target=[(.83,.945),(.83,.695),(.17,.645),(.17,.20),(.83,.545),(.83,.345)][i];pill=detail.annotate(f'P{i+1} {profiles.iloc[i].gciri:.1f}',centres[i],xytext=target,textcoords='axes fraction',ha='center',va='center',fontsize=5.8,color=MC_EDGE[i],bbox={'boxstyle':'round,pad=.15','fc':'white','ec':'none','lw':0,'alpha':.97},arrowprops={'arrowstyle':'-','color':MC[i],'lw':.75},zorder=8);detail_pills.append(pill)
 for start,end,col in [('M5','M3',P['teal']),('M2','M1',P['north'])]:
  i=int(start[1])-1;j=int(end[1])-1;ar=detail.annotate('',centres[j],centres[i],arrowprops={'arrowstyle':'-|>','lw':1.5,'ls':'--','color':col,'connectionstyle':'arc3,rad=.4'},zorder=7);ar.arrow_patch.set_path_effects([pe.Stroke(linewidth=3,foreground='white'),pe.Normal()])
 # Barycentric-grid families in the Cartesian projection.
 for t in np.linspace(low[0],high[0],6):detail.axvline(t,color='#DCE3E8',lw=.35,zorder=0)
 for t in np.linspace(low[1],high[1],6):
  for sign in [-1,1]:detail.plot(gx,t+sign*np.sqrt(3)*(gx-gx.mean()),color='#DCE3E8',lw=.35,zorder=0)
 detail.set(xlim=(low[0],high[0]),ylim=(low[1],high[1]),xticks=[],yticks=[])
 detail.text(.5,1.05,'Centroid & pathway zoom',transform=detail.transAxes,fontsize=5.8,fontweight='bold',ha='center',va='bottom');detail.text(.03,.03,'0.1 SD spread',transform=detail.transAxes,fontsize=4.8,color=P['slate'])
 for spine in detail.spines.values():spine.set_visible(True);spine.set_color(P['rose']);spine.set_linewidth(.9);spine.set_linestyle('--')
 source('fig5_compositional_covariance',pd.DataFrame(ellipse_rows))
 box=Rectangle(low,*(high-low),fc='none',ec=P['rose'],lw=.85,ls='--',zorder=14);b.add_patch(box)
 from matplotlib.patches import ConnectionPatch
 for q,corner in [(np.array([high[0],high[1]]),(1,1)),(np.array([high[0],low[1]]),(1,0))]:
  line=ConnectionPatch(xyA=q,coordsA=b.transData,xyB=corner,coordsB=detail.transAxes,color=P['rose'],lw=.55,ls='--',zorder=4);fig.add_artist(line)
 # All35megacities are included, including any outside the main affine crop.
 mega=c[c.pop_2025.ge(1e7)].copy();mp=xy(mega[CAPS].values);assert len(mega)==35 and mega.weakest_dimension.eq('absorptive').sum()==33
 ml=np.array([.509,.292]);mh=np.array([.576,.358]);megaax=axis_mm(fig,[53,70.5,29,25]);megaax.set_facecolor('#F9FBFD')
 mx=np.linspace(ml[0],mh[0],100);my=np.linspace(ml[1],mh[1],100);mxx,myy=np.meshgrid(mx,my);mz=gaussian_kde(points.T)(np.vstack([mxx.ravel(),myy.ravel()])).reshape(mxx.shape)
 # Exact full-simplex clipping; the source window can extend beyond the main display crop.
 fulltri=Polygon(xy(np.eye(3)),closed=True,transform=megaax.transData)
 local=(points[:,0]>=ml[0])&(points[:,0]<=mh[0])&(points[:,1]>=ml[1])&(points[:,1]<=mh[1]);localpts=megaax.scatter(points[local,0],points[local,1],s=2,c=np.asarray(colors)[local],alpha=.17,lw=0,rasterized=True,zorder=1);localpts.set_clip_path(fulltri)
 mcont=megaax.contour(mxx,myy,mz,levels=5,colors='#9CACB9',linewidths=.6,alpha=.38,zorder=2);mcont.set_clip_path(fulltri)
 # A<=R and A<=T define the closed-share absorptive-minimum region; no fitted cutoff.
 minmask=(mxx>=.5)&(myy>=(1-mxx)/np.sqrt(3));shade=megaax.contourf(mxx,myy,minmask.astype(float),levels=[.5,1.5],colors=['#F0D6D8'],alpha=.30,zorder=0);shade.set_clip_path(fulltri)
 megaax.plot(mx,(1-mx)/np.sqrt(3),color=P['north'],lw=.65,ls='--',zorder=3)
 msizes=18+24*(mega.pop_2025.to_numpy()-1e7)/(mega.pop_2025.max()-1e7)
 megaax.scatter(mp[:,0],mp[:,1],s=msizes+12,facecolors='none',edgecolors='white',lw=.8,zorder=4.8)
 megaax.scatter(mp[:,0],mp[:,1],s=msizes,c=[MC[int(k[1])-1] for k in mega.mode_code],ec=P['ink'],lw=.7,zorder=5)
 megaax.set(xlim=(ml[0],mh[0]),ylim=(ml[1],mh[1]),xticks=[],yticks=[])
 megaax.text(.5,1.05,'Megacity bottleneck zoom',transform=megaax.transAxes,fontsize=5.8,fontweight='bold',ha='center',va='bottom');megaax.text(.98,.02,'≥10M bottleneck tail',transform=megaax.transAxes,ha='right',fontsize=4.6,color=P['slate'],bbox={'fc':'white','ec':'none','alpha':.9,'pad':.2})
 for spine in megaax.spines.values():spine.set_visible(True);spine.set_color(P['north']);spine.set_linewidth(.9);spine.set_linestyle('--')
 mbox=Rectangle(ml,*(mh-ml),fc='none',ec=P['north'],lw=.75,ls='--',zorder=13);b.add_patch(mbox)
 for q,corner in [(np.array([ml[0],mh[1]]),(0,1)),(np.array([ml[0],ml[1]]),(0,0))]:fig.add_artist(ConnectionPatch(xyA=q,coordsA=b.transData,xyB=corner,coordsB=megaax.transAxes,color=P['north'],lw=.55,ls='--',zorder=3))
 tail=((mp>=ml)&(mp<=mh)).all(axis=1)
 corners=np.vstack([np.array([[lo[0],lo[1]],[lo[0],hi[1]],[hi[0],lo[1]],[hi[0],hi[1]]]) for lo,hi in [(low,high),(ml,mh)]])
 assert high[0]<ml[0] and high[1]<ml[1]
 assert MPath(vertices).contains_points(corners).all()
 for t in np.linspace(ml[0],mh[0],6):megaax.axvline(t,color='#DCE3E8',lw=.35,zorder=0)
 for t in np.linspace(ml[1],mh[1],6):
  for sign in [-1,1]:megaax.plot(mx,t+sign*np.sqrt(3)*(mx-mx.mean()),color='#DCE3E8',lw=.35,zorder=0)
 # Selected real city labels use fixed separated pill positions inside this source window.
 mega_pills=[]
 for name,target in [('Manila',(.425,.60)),('São Paulo',(.525,.725)),('New Delhi',(.325,.85)),('Jakarta',(.80,.125))]:
  selected=mega.city_name.eq(name);q=mp[selected][0];value=c.loc[c.city.eq(mega.loc[selected,'city'].iloc[0]),'gciri'].iloc[0];assert ((q>=ml)&(q<=mh)).all()
  pill=megaax.annotate(f'{name} ({value:.1f})',q,xytext=target,textcoords='axes fraction',ha='center',va='center',fontsize=5.2,color=MC_EDGE[int(mega.loc[selected,'mode_code'].iloc[0][1])-1],bbox={'boxstyle':'round,pad=.12','fc':'white','ec':'none','lw':0,'alpha':.97},arrowprops={'arrowstyle':'-','color':P['slate'],'lw':.55},zorder=8);mega_pills.append(pill)
 source('fig5_megacity_zoom',mega[['city','city_name','mode_code','pop_2025','weakest_dimension']+CAPS].assign(x=mp[:,0],y=mp[:,1],inside_main_crop=MPath(vertices).contains_points(mp),inside_tail_window=tail,share_abs=mega.absorptive_strength/mega[CAPS].sum(axis=1),share_resp=mega.response_strength/mega[CAPS].sum(axis=1),share_rest=mega.restorative_strength/mega[CAPS].sum(axis=1)))
 # Nine rows show global, income proxies and macro-regions without merging their denominators.
 groups=[('Global',c)]+[(name,c.loc[mask]) for name,mask,col in ns_masks(c)[1:]]+[(name,c[c.region_group.eq(r)]) for r,name in zip(REGIONS,RLABEL)]
 compax=axis_mm(fig,[105,19,16,76]);tag_mm(fig,86,100,'c');left=np.zeros(len(groups));comp=[]
 for j,code in enumerate(codes):
  vals=np.array([100*d.mode_code.eq(code).mean() for _,d in groups]);compax.barh(range(9),vals,left=left,height=.67,color=MC[j],ec='white',lw=.3)
  for i,v in enumerate(vals):
   if v>=18:compax.text(left[i]+v/2,i,f'{v:.0f}',ha='center',va='center',fontsize=6.8,color=fpv.contrast_text(MC[j]))
  left+=vals
  for i,(name,d) in enumerate(groups):comp.append({'group':name,'mode_code':code,'share_pct':vals[i],'n':len(d)})
 for i,(_,d) in enumerate(groups):compax.text(125,i,f'{100*d.mode_code.isin(["M5","M6"]).mean():.1f}',ha='center',va='center',fontsize=6.8,clip_on=False)
 compax.text(112.5,-.85,'P5+P6\n(%)',fontsize=6.8,ha='center',clip_on=False);compax.axhline(2.5,color=P['slate'],lw=.45,ls='--');compax.set(xlim=(0,100),ylim=(8.6,-.6),yticks=range(9),yticklabels=[name.replace('E & SE Asia','E & SE\nAsia').replace('S, C & W Asia','S, C & W\nAsia') for name,_ in groups],xticks=[0,50,100],xlabel='Cities (%)');clean_ax(compax);compax.tick_params(labelsize=6.8,length=1.5)
 d=axis_mm(fig,[128,16,52,79]);tag_mm(fig,129,100,'d');d.axis('off');d.set(xlim=(0,1),ylim=(6.3,-.25));names=['Balanced high','Constrained high','Mixed transition','Bottleneck transition','Compound low','Single-deficit low'];policies=['Maintain strengths','Repair weaknesses','Coordinate capacities','Target bottleneck','Build foundations','Repair severe deficit'];rows=[]
 d.legend([Line2D([],[],color=col,lw=2.5) for col in CC],['Abs.','Resp.','Rest.'],loc='upper left',bbox_to_anchor=(0,1.04),ncol=3,frameon=False,fontsize=5.4,columnspacing=.7,handlelength=1)
 d.text(.95,-.23,'GCIRI',ha='right',fontsize=6)
 for i,(code,row) in enumerate(profiles.iterrows()):
  part=c[c.mode_code.eq(code)];pop=100*part.pop_2025.sum()/c.pop_2025.sum();d.add_patch(Rectangle((0,i),.025,.87,fc=MC[i],ec='none'));d.hlines(i+.94,0,1,color='#8C969E',lw=.5)
  d.text(.05,i+.02,f'P{i+1}',fontsize=6.4,fontweight='bold',color=MC_EDGE[i],va='top',gid='mode_code');d.text(.15,i+.02,names[i],fontsize=6.4,color='#000000',va='top');d.text(.95,i+.47,f'{row.gciri:.1f}',ha='right',va='center',fontsize=6.8)
  for j,(col,color) in enumerate(zip(CAPS,CC)):
   y=i+.34+j*.18;d.hlines(y,.07,.73,color='#E6ECEF',lw=2.8);d.hlines(y,.07,.07+.66*row[col]/100,color=color,lw=2.8)
  rows.append({'mode_code':code,'city_count':len(part),'population_share_pct':pop,**row.to_dict(),'priority':policies[i]})
 for v in [0,50,100]:d.text(.07+.66*v/100,6.11,str(v),ha='center',fontsize=5.6)
 d.text(.40,6.31,'Pure strength',ha='center',fontsize=6)
 normalize_fonts(fig);fig.canvas.draw();renderer=fig.canvas.get_renderer();mm=25.4/fig.dpi
 from matplotlib.transforms import Bbox
 def gap(a,b):return float(np.hypot(max(a.x0-b.x1,b.x0-a.x1,0),max(a.y0-b.y1,b.y0-a.y1,0))*mm)
 from shapely.geometry import LineString,box as shapelybox,Point
 def pill_audit(ax,pills,coords,ell=[]):
  boxes=[v.get_bbox_patch().get_window_extent(renderer) for v in pills]
  collisions=[(i,j) for i in range(len(boxes)) for j in range(i) if boxes[i].overlaps(boxes[j])]
  pointboxes=[Bbox.from_bounds(*(ax.transData.transform(q)-2.7*fig.dpi/72),5.4*fig.dpi/72,5.4*fig.dpi/72) for q in coords]
  covered=[(i,j) for i,bb in enumerate(boxes) for j,pb in enumerate(pointboxes) if bb.overlaps(pb)]
  clipped=[i for i,e in enumerate(ell) if not ax.get_window_extent(renderer).contains(*e.get_window_extent(renderer).min) or not ax.get_window_extent(renderer).contains(*e.get_window_extent(renderer).max)]
  return {'pill_overlap_pairs':collisions,'pill_centroid_overlap_pairs':covered,'clipped_ellipses':clipped}
 label_audit=pill_audit(detail,detail_pills,centres,ellipses)
 def leader_audit(ax,pills,coords,radii,inside):
  boxes=[shapelybox(*v.get_bbox_patch().get_window_extent(renderer).extents) for v in pills]
  dots=[(j,Point(q).buffer(radii[j])) for j,q in enumerate(ax.transData.transform(coords)) if inside[j]]
  lines=[LineString(v.arrow_patch.get_transform().transform_path(v.arrow_patch.get_path()).vertices) for v in pills]
  return {'pill_overlap_pairs':[(i,j) for i,x in enumerate(boxes) for j,y in enumerate(boxes[:i]) if x.intersects(y)],'pill_dot_overlap_pairs':[(i,j) for i,x in enumerate(boxes) for j,y in dots if x.intersects(y)],'leader_crossing_pairs':[(i,j) for i,x in enumerate(lines) for j,y in enumerate(lines[:i]) if x.crosses(y)],'leader_other_pill_intersections':[(i,j) for i,x in enumerate(lines) for j,y in enumerate(boxes) if i!=j and x.intersects(y)]}
 right_label_audit=leader_audit(megaax,mega_pills,mp,(np.sqrt(msizes)/2+.8)*fig.dpi/72,tail)
 label_audit['pill_ellipse_overlap_pairs']=[(i,j) for i,v in enumerate(detail_pills) for j,ell in enumerate(ellipses) if v.get_bbox_patch().get_window_extent(renderer).overlaps(ell.get_window_extent(renderer))]
 left_leaders=[LineString(v.arrow_patch.get_transform().transform_path(v.arrow_patch.get_path()).vertices) for v in detail_pills]
 label_audit['leader_crossing_pairs']=[(i,j) for i,x in enumerate(left_leaders) for j,y in enumerate(left_leaders[:i]) if x.crosses(y)]
 assert not any(right_label_audit.values()),right_label_audit
 # Measure actual connector paths against every rotated ternary tick bounding box.
 connector_hits=[]
 for art in fig.artists:
  if isinstance(art,ConnectionPatch):
   path=art.get_transform().transform_path(art.get_path());line=LineString(path.vertices)
   for tick in left_ticks+right_ticks:
    if line.intersects(shapelybox(*tick.get_window_extent(renderer).extents)):connector_hits.append(tick.get_text())
 assert not connector_hits,connector_hits
 assert not any(label_audit.values()),label_audit
 apex=b.transData.transform(vertices[2]);apexbox=Bbox.from_bounds(*apex,0,0);obstacles=[v.get_window_extent(renderer) for v in left_ticks+right_ticks]+[apexbox]
 # Panel c includes its y-labels and tag, not only the narrow bar axis.
 cbox=compax.get_tightbbox(renderer);obstacles.append(cbox)
 zoomgaps={name:[gap(zax.get_window_extent(renderer),o) for o in obstacles] for name,zax in [('centroid',detail),('megacity',megaax)]}
 assert min(sum(zoomgaps.values(),[]))>=3.5,zoomgaps
 assert np.isclose(b.transData.transform(vertices[2])[0]*mm,43)
 fig._geometry_audit={'megacity_label_audit':right_label_audit,'centroid_label_audit':label_audit,'connector_tick_intersections':connector_hits,'left_source_window':[low.tolist(),high.tolist()],'left_window_aspect':float((high-low)[0]/(high-low)[1]),'spread_sd':.1,'connector_destination_corners':{'centroid':[[1,1],[1,0]],'megacity':[[0,1],[0,0]]},'zoom_clearances_mm':zoomgaps,'min_required_mm':3.5,'megacity_count':35,'absorptive_weakest_megacities':33,'megacity_window':[ml.tolist(),mh.tolist()],'megacities_inside_main_crop':int(MPath(vertices).contains_points(mp).sum()),'tail_megacity_count':int(tail.sum()),'non_overlapping_zoom_boxes':True,'both_boxes_inside_triangle':True,'all_centroids_inside_left':True,'triangle_apex_mm':float(b.transData.transform(vertices[2])[0]*mm),'triangle_axis_midpoint_mm':float(b.transData.transform([.5,.3])[0]*mm),'zoom_boxes_mm':[[4,70.5,29,25],[53,70.5,29,25]]}
 source('fig5_country_portfolios',p);source('fig5_profiles',pd.DataFrame(rows));source('fig5_group_compositions',pd.DataFrame(comp));source('fig5_centroid_links',pd.DataFrame(vectors));source('fig5_city_composition',c[['city','mode_code']+CAPS].assign(x=points[:,0],y=points[:,1]));inside=MPath(vertices).contains_points(points);source('fig5_ternary_zoom_audit',pd.DataFrame({'city':c.city,'inside_zoom':inside}))
 add_zoom_system(fig,a,c,'mode')
 for ax in fig.axes:
  for txt in ax.texts:
   if txt.get_text()=='Japan':
    txt.set_position((.32,1.10));txt.set_ha('center');txt.set_va('bottom');txt.set_fontsize(5);txt.set_clip_on(False)
 from matplotlib.collections import PathCollection
 jp=[(ax,t)for ax in fig.axes for t in ax.texts if t.get_text()=='Japan'];assert len(jp)==1
 jp_ax,jp_text=jp[0];marker_obstacles=[]
 for jp_marker_ax in [jp_ax,a]:
  for artist in jp_marker_ax.collections:
   if not isinstance(artist,PathCollection):continue
   offsets=artist.get_offset_transform().transform(artist.get_offsets());sizes=np.asarray(artist.get_sizes());sizes=np.repeat(sizes,len(offsets))if len(sizes)==1 else sizes
   for point,size in zip(offsets,sizes):
    if not jp_marker_ax.bbox.contains(*point):continue
    if jp_marker_ax is a and jp_ax.bbox.contains(*point):continue # hidden beneath opaque inset
    marker_obstacles.append((point,(np.sqrt(float(size))/2+.3)*fig.dpi/72))
 candidates=[(.32,1.10)]+sorted([(float(x),float(y))for x in np.linspace(.1,.9,9)for y in np.linspace(.65,1.4,16)],key=lambda q:(q[0]-.32)**2+(q[1]-1.10)**2)
 for jp_position in candidates:
  jp_text.set_position(jp_position);fig.canvas.draw();jp_box=jp_text.get_bbox_patch().get_window_extent(fig.canvas.get_renderer());jp_dist=[]
  if not fig.bbox.contains(*jp_box.min)or not fig.bbox.contains(*jp_box.max):continue
  for point,radius in marker_obstacles:
   dx=max(jp_box.x0-point[0]-radius,point[0]-radius-jp_box.x1,0);dy=max(jp_box.y0-point[1]-radius,point[1]-radius-jp_box.y1,0);jp_dist.append(float(np.hypot(dx,dy)*25.4/fig.dpi))
  if jp_dist and min(jp_dist)>=1:break
 else:raise AssertionError('No collision-free Japan title position')
 jp_gap=(jp_box.y0-jp_ax.bbox.y1)*25.4/fig.dpi
 fig._geometry_audit.update({'Japan_title_outside_inset':bool(jp_gap>=0),'Japan_title_to_inset_top_clearance_mm':float(jp_gap),'Japan_title_to_marker_min_clearance_mm':min(jp_dist),'Japan_title_position_axes':list(jp_position)})
 export(fig,'fig5_fpv_v2',c,'Rule-defined resilience patterns and differentiated priorities. Map cities use unchanged P1–P6 definitions; country colours require>=3 cities and a>=10-percentage-point dominant lead(118 of127 eligible countries); nine mixed countries are hatched. Six zooms resolve city/country differences. Ternary shares close three unmixed indicators; the equilateral sub-simplex starts at(A,R,T)=(.19,.19,.16),and the linked centroid detail shows its dense central region with0.1-standard-deviation descriptive covariance ellipses,not confidence ellipses. Points/contours outside the zoom triangle are clipped,with inclusion recorded in source data. Contours show density height,not credible regions. Diamonds close group-mean capacities; dashed P5→P3/P2→P1 centroid links are hypothetical planning illustrations,not observed,predicted,causal,optimal or absorption-only interventions. City-label retention91.54% across81 thresholds is separate from country dominance. A second disjoint inset resolves the upper-right megacity bottleneck tail within the main sub-simplex, with dark rings,local city density and exact A≤R,T boundaries. All35megacities remain mapped and exported;33areabsorptive-weakest under unchanged rules. Both source rectangles lie strictly inside the main triangle; subset inclusion is exported. These closed shares are relative capacities,not absolute deficits. Profile mini-bars show pure strengths,not additive GCIRI components.')
if __name__=='__main__':render()

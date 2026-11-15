import os,sys,shutil
os.environ['FPV_RAMP']=sys.argv[1] if len(sys.argv)>1 else 'rose_slate'
from common import *

def render():
 c=data();fig=plt.figure(figsize=(183/25.4,180/25.4));fig._panel_count=4
 a=map_mm(fig,[10,114,130,65],c,True,wash_alpha=.90);tag_mm(fig,3,178,'a');a.set_aspect('equal');a._city_alpha=.92;cities_map(a,c,'tier')
 grouped=[]
 for iso,g in c.groupby('iso3'):
  if len(g)>=3:grouped.append({'iso3':iso,'n':len(g),'pop':g.pop_2025.sum(),'gciri':weighted_mean(g),'lon':np.average(g.lon,weights=g.pop_2025),'lat':np.average(g.lat,weights=g.pop_2025),'low':g.gciri.lt(40).mean()*100,'mid':g.gciri.between(40,70,inclusive='left').mean()*100,'high':g.gciri.ge(70).mean()*100,'country':g.country_name.iloc[0]})
 rank=pd.DataFrame(grouped).nlargest(18,'pop').sort_values('gciri',ascending=False).reset_index(drop=True);rank['rank']=range(1,19)
 # Relax map-number badges in projected coordinates; fine leaders retain origins.
 a.apply_aspect();pc=ccrs.PlateCarree();orig=a.projection.transform_points(pc,rank.lon.values,rank.lat.values)[:,:2];xy=a.transData.transform(orig);offset=xy.copy()
 offshore={'TUR':(20,42),'EGY':(28,20),'IRN':(58,29),'PAK':(62,17),'IND':(76,5),'BGD':(92,9),'CHN':(127,39),'KOR':(140,50),'JPN':(154,38),'VNM':(117,10),'PHL':(137,14),'IDN':(125,-16)}
 for i,row in rank.iterrows():
  if row.iso3 in offshore:offset[i]=a.transData.transform(a.projection.transform_point(*offshore[row.iso3],pc))
 for _ in range(90):
  for i in range(18):
   for j in range(i):
    v=offset[i]-offset[j];dist=np.linalg.norm(v)
    if dist<18:
     u=v/(dist or 1);u=np.array([.7,.7]) if dist==0 else u;delta=u*(18-dist)*.52;offset[i]+=delta;offset[j]-=delta
 points=a.transData.inverted().transform(offset)
 for i,(x,y) in enumerate(points):
  import matplotlib.patheffects as pe
  leader,=a.plot([orig[i,0],x],[orig[i,1],y],color=P['ink'],lw=.6,zorder=5);leader.set_path_effects([pe.Stroke(linewidth=1.5,foreground='white'),pe.Normal()]);a.scatter(orig[i,0],orig[i,1],s=3,color=P['ink'],zorder=5);a.text(x,y,str(i+1),fontsize=5.5,ha='center',va='center',color='white',bbox={'boxstyle':'circle,pad=.13','fc':P['ink'],'ec':'white','lw':.2},zorder=6)
 a.legend([Line2D([],[],marker='o',ls='none',color=v,ms=3) for v in TIER_COLORS],['<40','40–70','≥70'],ncol=3,fontsize=5.8,loc='lower center',bbox_to_anchor=(.5,.015),frameon=False,columnspacing=.8)
 a.apply_aspect();mpos=a.get_position();table=axis_mm(fig,[143,mpos.y0*180,35,mpos.height*180]);table.axis('off');table.set(xlim=(0,1),ylim=(18.8,-1.2));table.hlines([-.55,18.25],0,1,color=P['slate'],lw=.55)
 for x,label in [(.00,'# ISO3'),(.68,'City tiers (%)')]:table.text(x,-.85,label,fontsize=5.9,ha='left' if x==0 else 'center')
 for i,row in rank.iterrows():
  table.axhspan(i-.45,i+.45,color='#F8FAFB' if i%2==0 else 'white',zorder=0);table.text(.0,i,f'{i+1} {row.iso3}',fontsize=5.9,va='center');left=.37
  for v,col,edge in zip([row.low,row.mid,row.high],TIER_COLORS,TIER_EDGES):table.barh(i,v*.0062,left=left,height=.62,color=col,ec=edge,lw=.25);left+=v*.0062
  table.add_patch(Rectangle((.37,i-.31),.62,.62,fc='none',ec='#AAB5BA',lw=.35))
 table.text(.37,18.7,'0',fontsize=5.1);table.text(.99,18.7,'100',ha='right',fontsize=5.1)
 b=axis_mm(fig,[12,65,56,42]);tag_mm(fig,3,112,'b');means=c.groupby('income_group').gciri.mean().reindex(INCOMES);inc=[]
 for j,(gname,v) in enumerate(means.items()):
  g=c[c.income_group.eq(gname)];grid=np.linspace(0,100,250);density=gaussian_kde(g.gciri)(grid);density=density/density.max()*.34;b.fill_betweenx(grid,j-.28,j-.28+density,color=IC[j],alpha=.68,lw=.4)
  q=g.gciri.quantile([.1,.25,.5,.75,.9]);b.vlines(j+.15,q.loc[.1],q.loc[.9],color=IC[j],lw=.7);b.vlines(j+.15,q.loc[.25],q.loc[.75],color=IC[j],lw=5,alpha=.85);b.scatter(j+.15,q.loc[.5],marker='D',s=13,fc='white',ec=IC[j],lw=.6,zorder=5);b.scatter(j+.15,v,s=20,fc=IC[j],ec='white',lw=.8,zorder=6)
  b.text(j,4,f'{v:.1f}',ha='center',fontsize=6.4);b.text(j,108,f'n={len(g):,}\npop. {100*g.pop_2025.sum()/c.pop_2025.sum():.1f}%',ha='center',fontsize=5.3,va='top')
  if j:
   old=means.iloc[j-1];b.plot([j-1+.15,j-.2,j+.15],[old,old,v],color=P['rose'] if j==2 else P['slate'],lw=1,drawstyle='steps-post');b.fill_between([j-.2,j+.15],[v,v],[old,old],color=P['rose'],alpha=.10);b.text(j-.05,(old+v)/2,f'−{old-v:.1f}'+(' cliff' if j==2 else ''),ha='center',fontsize=5.8,color=P['rose'] if j==2 else P['slate'],fontweight='bold' if j==2 else 'normal',bbox={'fc':'white','ec':'none','alpha':.85,'pad':.3})
  inc.append({'income_group':gname,'n':len(g),'population_pct':100*g.pop_2025.sum()/c.pop_2025.sum(),'gciri':v,**g[CAPS].mean().to_dict()})
 b.set(ylim=(0,112),xticks=range(4),xticklabels=['High','Upper-\nmiddle','Lower-\nmiddle','Low'],yticks=[0,40,70,100],ylabel='Mean city GCIRI');clean_ax(b);b.tick_params(labelsize=6)
 n=c.income_group.eq(INCOMES[0]);s=c.income_group.notna()&~n
 # Each capacity has its own distribution interval and aligned numerical column.
 d=axis_mm(fig,[12,14,42,40]);tag_mm(fig,3,59,'c');frames=[c[c.income_group.eq(g)] for g in INCOMES]+[c[n],c[s]];labels=['High','UM','LM','Low','North','South'];rows=[];tabletexts=[]
 columns=[58.5,64,69.5,76]
 for x,label,color in zip(columns,['Abs.','Resp.','Rest.','Mean'],CC+['black']):tabletexts.append(text_mm(fig,x,59,label,ha='right',fontsize=5.3,color=color))
 for i,g in enumerate(frames):
  if i%2==0:d.axhspan(i-.5,i+.5,color='#F4F7F9',zorder=0)
  vals=g[CAPS].mean().values
  for j,(col,color,mark) in enumerate(zip(CAPS,CC,['o','^','s'])):
   v=vals[j];q=g[col].quantile([.25,.75]);y=i+[-.24,0,.24][j];d.plot(q.values,[y,y],color=color,alpha=.35,lw=2,solid_capstyle='round');d.scatter(v,y,marker=mark,s=24,fc=color,ec='white',lw=.6,zorder=5);rows.append({'group':labels[i],'capacity':col,'mean':v,'n':len(g),'q25':q.iloc[0],'q75':q.iloc[1]})
  ymm=14+(5.6-i)/6.2*40
  for x,value in zip(columns,[*[f'{v:.0f}' for v in vals],f'{g.gciri.mean():.1f}']):tabletexts.append(text_mm(fig,x,ymm,value,ha='right',va='center',fontsize=5.6))
 d.axhline(3.5,color=P['slate'],lw=.5,ls='--');d.set(xlim=(0,100),ylim=(5.6,-.6),yticks=range(6),yticklabels=labels,xticks=[0,50,100],xlabel='Pure indicator strength');clean_ax(d);d.tick_params(labelsize=5.8)
 d.legend([Line2D([],[],marker=m,ls='none',color=v,ms=3.5) for v,m in zip(CC,['o','^','s'])],['Abs.','Resp.','Rest.'],loc='upper center',bbox_to_anchor=(.5,-.22),ncol=3,frameon=False,fontsize=5.1,columnspacing=.6,handlelength=.8)
 e=axis_mm(fig,[97,14,59,70]);tag_mm(fig,82,112,'d');matrix=np.full((6,4),np.nan);counts=np.zeros((6,4),int);reglow=[];inclow=[]
 for i,r in enumerate(REGIONS):
  allreg=c[c.region_group.eq(r)&c.income_group.notna()];reglow.append(100*np.average(allreg.gciri.lt(40),weights=allreg.pop_2025))
  for j,gname in enumerate(INCOMES):
   g=c[c.region_group.eq(r)&c.income_group.eq(gname)];counts[i,j]=len(g)
   if len(g):matrix[i,j]=100*g.gciri.lt(40).mean()
   v=matrix[i,j]
   if len(g):e.add_patch(Rectangle((j-.5,i-.5),1,1,fc=CMAP_DEFICIT_HEAT(NORM(v)),ec='white',lw=1.2))
   else:
    matplotlib.rcParams['hatch.color']='#8C9BA8';matplotlib.rcParams['hatch.linewidth']=.75
    tile=Rectangle((j-.5,i-.5),1,1,fc='#EEF2F6',ec='white',hatch='///',lw=1.2);tile._hatch_color=to_rgb('#8C9BA8')+(1,);e.add_patch(tile)
    e.add_patch(Rectangle((j-.48,i-.48),.96,.96,fc='none',ec='#CBD4DC',lw=.55))
   
   if len(g):
    e.text(j,i,f'{v:.1f}%',ha='center',va='center',fontsize=8.2,fontweight='bold',color='#FFFFFF',gid='white_text')

 for gname in INCOMES:
  g=c[c.income_group.eq(gname)];inclow.append(100*np.average(g.gciri.lt(40),weights=g.pop_2025))
 e.set(xlim=(-.5,3.5),ylim=(5.5,-.5),xticks=range(4),xticklabels=['High','UM','LM','Low'],yticks=range(6),yticklabels=["Europe","Oceania","Americas","E & SE\nAsia","Africa","S, C & W\nAsia"]);e.tick_params(labelsize=6.5,length=0,pad=2)
 top=axis_mm(fig,[97,86,59,21]);top.bar(range(4),[100]*4,color='#F1F4F7',edgecolor='#DCE3E8',linewidth=.35,width=.46,zorder=1);top.bar(range(4),inclow,color=[CMAP_DEFICIT_HEAT(NORM(v)) for v in inclow],edgecolor=[tuple(np.array(CMAP_DEFICIT_HEAT(NORM(v))[:3])*.8) for v in inclow],linewidth=.35,width=.46,zorder=2);top.set(xlim=(-.5,3.5),ylim=(0,115),xticks=[],yticks=[]);clean_ax(top,left=False)
 for v in [0,50,100]:top.axhline(v,color='#E8EDF0',lw=.35,zorder=0)
 for j,v in enumerate(inclow):top.text(j,max(v+3,5),f'{v:.0f}%',ha='center',fontsize=6,color='black',zorder=3)
 side=axis_mm(fig,[157,14,20,70]);side.barh(range(6),[100]*6,color='#F1F4F7',edgecolor='#DCE3E8',linewidth=.35,height=.46,zorder=1);side.barh(range(6),reglow,color=[CMAP_DEFICIT_HEAT(NORM(v)) for v in reglow],edgecolor=[tuple(np.array(CMAP_DEFICIT_HEAT(NORM(v))[:3])*.8) for v in reglow],linewidth=.35,height=.46,zorder=2);side.set(ylim=(5.5,-.5),xlim=(0,112),xticks=[],yticks=[]);clean_ax(side,left=False)
 for v in [0,50,100]:side.axvline(v,color='#E8EDF0',lw=.35,zorder=0)
 for i,v in enumerate(reglow):side.text(v+2,i,f'{v:.0f}%',va='center',fontsize=6,color='black',zorder=3)
 card=axis_mm(fig,[157,86,20,21]);card.set(xlim=(0,1),ylim=(0,1),xticks=[],yticks=[]);card.set_facecolor('#FFFFFF')
 for spine in card.spines.values():spine.set_color('#C7CED4');spine.set_linewidth(.5)
 card.text(.5,.88,'Low <40 (%)',ha='center',fontsize=5.4)
 cardcb=axis_mm(fig,[159,98,16,2]);fpv.smooth_colorbar(fig,cardcb,CMAP_DEFICIT_HEAT,NORM,[0,50,100],label=None,fontsize=4.7)
 card.text(.5,.35,f'Global {100*c.gciri.lt(40).mean():.1f}%',ha='center',fontsize=5.6);card.text(.5,.12,f'n = {c.gciri.lt(40).sum():,}',ha='center',fontsize=5.4)
 source('fig3_cell_population_shares',pd.DataFrame([{'region':r,'income':gname,'population':c.loc[c.region_group.eq(r)&c.income_group.eq(gname),'pop_2025'].sum(),'global_assessed_population_pct':100*c.loc[c.region_group.eq(r)&c.income_group.eq(gname),'pop_2025'].sum()/c.pop_2025.sum()} for r in REGIONS for gname in INCOMES]));source('fig3_country_rank',rank);source('fig3_income_summary',pd.DataFrame(inc));source('fig3_capacity_groups',pd.DataFrame(rows));source('fig3_low_score_matrix',pd.DataFrame(matrix,index=REGIONS,columns=INCOMES).reset_index(names='region'));source('fig3_low_score_cell_counts',pd.DataFrame(counts,index=REGIONS,columns=INCOMES).reset_index(names='region'));source('fig3_low_score_margins',pd.DataFrame({'region':REGIONS,'population_weighted_low_pct':reglow}));source('fig3_income_population_margin',pd.DataFrame({'income':INCOMES,'population_weighted_low_pct':inclow}))
 normalize_fonts(fig);fig.canvas.draw();renderer=fig.canvas.get_renderer();mm=25.4/fig.dpi
 means=[v for v in fig.texts if v.get_text() and abs(v.get_position()[0]*183-76)<.01];regions=e.get_yticklabels()
 gap=(min(v.get_window_extent(renderer).x0 for v in regions)-max(v.get_window_extent(renderer).x1 for v in means))*mm
 assert gap>=7,gap
 heat_audit={'empty_hatched_cells':sum(r.get_hatch()=='///' for r in e.patches),'populated_white_labels':sum(v.get_gid()=='white_text' for v in e.texts),'empty_cells_have_no_text':all(not any(v.get_position()==(j,i) for v in e.texts) for i,j in zip(*np.where(counts==0)))}
 white_contrasts=[]
 for tile in e.patches:
  if tile.get_hatch() or tile.get_facecolor()[3]==0:continue
  rgb=np.asarray(tile.get_facecolor()[:3]);lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);white_contrasts.append(float(1.05/(lin@np.array([.2126,.7152,.0722])+.05)))
 assert len(white_contrasts)==19 and min(white_contrasts)>=4.5,white_contrasts
 heat_audit['min_white_contrast']=min(white_contrasts)
 assert all(heat_audit[k]==v for k,v in {'empty_hatched_cells':5,'populated_white_labels':19,'empty_cells_have_no_text':True}.items()),heat_audit
 fig._geometry_audit={'heatmap':heat_audit,'mean_column_to_region_labels_mm':gap,'mean_column_right_mm':76,'capacity_numeric_columns_mm':columns,'map_aspect':float(a.get_aspect()),'map_table_top_bottom_aligned':True}
 export(fig,f'fig3_{RAMP_NAME}',c,'Income and geographic differences in assessed resilience. Country fills are population-weighted sampled-city GCIRI. Number badges/table rank the18 most populous multi-city countries by population-weighted GCIRI; mini-bars give equally weighted domestic city-tier shares. Income half-violin rainclouds show means,medians,IQRs and10–90%whiskers;step bridges are descriptive mean differences,including27.7points. Pure-capacity triads show independent unmixed indicator means,with independent capacity IQRs. Vertical glyph offsets are for legibility only. Heatmap cells give city-weighted low-score percent only; counts and population shares remain in source tables; top/right margins are population-weighted low-score shares. No causal development threshold is identified.')
 if RAMP_NAME=='rose_slate':
  for ext in ['png','pdf','source.json']:shutil.copy2(OUT/f'fig3_{RAMP_NAME}.{ext}',OUT/f'fig3_fpv_v2.{ext}')
if __name__=='__main__':render()

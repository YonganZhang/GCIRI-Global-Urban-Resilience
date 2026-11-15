from common import *

def render():
 c=data();fig=plt.figure(figsize=(183/25.4,195/25.4));fig._panel_count=5
 a=map_mm(fig,[11,122,165,67],c);tag_mm(fig,3,192,'a');modal=c.groupby('iso3').weakest_dimension.agg(lambda v:v.value_counts().index[0]).to_dict();categorical_country(a,c,modal,dict(zip(['absorptive','response','restorative'],CC)));cities_map(a,c,'weak')
 mega=c[c.pop_2025.ge(1e7)].copy();rings=a.scatter(mega.lon,mega.lat,s=size_area(mega.pop_2025.values)+7,fc='none',ec=P['ink'],lw=.55,transform=ccrs.PlateCarree(),zorder=4);a._city_artists.append(rings)
 total=c.weakest_dimension.value_counts();legend=[f'{name} {100*total[key]/len(c):.1f}% ({total[key]:,})' for name,key in zip(CNAME,['absorptive','response','restorative'])]
 
 legend_ax=axis_mm(fig,[10,112,167,5]);legend_ax.axis('off');legend_ax.legend([Line2D([],[],marker='o',ls='none',color=col,ms=3) for col in CC]+[Line2D([],[],marker='o',ls='none',mfc='none',mec=P['ink'],ms=4)],legend+['Megacity ≥10M, n=35'],loc='center',ncol=4,frameon=False,fontsize=5.5,columnspacing=.8,handlelength=1,handletextpad=.35)
 reg=c.groupby('region_group').weakest_dimension.value_counts(normalize=True).unstack().reindex(REGIONS)[['absorptive','response','restorative']]*100
 # Order is computed from restorative share; no assumed regional ordering.
 order=reg.restorative.sort_values(ascending=False).index.tolist();groups=[('Global',c)]+[(RLABEL[REGIONS.index(r)],c[c.region_group.eq(r)]) for r in order]
 b=axis_mm(fig,[36,68,55,38]);tag_mm(fig,3,111,'b')
 from matplotlib.patches import Wedge
 for i,(name,g) in enumerate(groups):
  vals=np.array([100*g.weakest_dimension.eq(k).mean() for k in ['absorptive','response','restorative']]);b.hlines(i,vals.min(),vals.max(),color='#7A848C',lw=.8)
  for j,(v,col,mark) in enumerate(zip(vals,CC,['o','^','s'])):b.scatter(v,i,s=21,marker=mark,fc=col,ec='white',lw=.5,zorder=4)
  for rank,j in enumerate(np.argsort(vals)[-2:][::-1]):b.text(vals[j],i+(-.26 if rank==0 else .30),f'{vals[j]:.1f}',ha='center',va='center',fontsize=5.5,color=CC[j])
  b.text(98,i,f'{len(g):,}',fontsize=5.8,ha='center',va='center',clip_on=False)
  cy=68+38*(6.6-i)/7.2;text_mm(fig,14,cy,name,fontsize=5.5,va='center');donut=axis_mm(fig,[8,cy-2.2,4.4,4.4]);donut.pie(vals,colors=CC,startangle=90,wedgeprops={'width':.36,'edgecolor':'white','linewidth':.25});donut.set(aspect='equal');donut.axis('off')
 b.text(98,-.85,'n',ha='center',fontsize=6,clip_on=False);b.set(xlim=(0,90),ylim=(6.6,-.6),yticks=range(7),yticklabels=['']*len(groups),xticks=[0,30,60,90],xlabel='Weakest capacity (%)');clean_ax(b);b.tick_params(labelsize=6.2)
 names=['0.1–0.3','0.3–1','1–5','5–10','≥10'];c['size_bin']=pd.cut(c.pop_2025,[1e5,3e5,1e6,5e6,1e7,np.inf],right=False,labels=names);grp=c.groupby('size_bin',observed=True);shares=grp.weakest_dimension.value_counts(normalize=True).unstack()[['absorptive','response','restorative']]*100;counts=grp.size()
 ax=axis_mm(fig,[110,68,66,38]);tag_mm(fig,99,111,'c');base=np.zeros(5)
 for j,col in enumerate(CC):
  vals=shares.iloc[:,j].values
  for i in range(4):bezier_band(ax,i+.28,base[i],base[i]+vals[i],i+1-.28,base[i+1],base[i+1]+vals[i+1],col,.22)
  ax.bar(range(5),vals,bottom=base,width=.56,color=col,ec='white',lw=.4,zorder=3)
  for i,v in enumerate(vals):
   if v>=18:ax.text(i,base[i]+v/2,f'{v:.1f}' if i==4 and j==0 else f'{v:.0f}',ha='center',va='center',fontsize=5.8,color='#FFFFFF',gid='white_text',zorder=4)
  base+=vals
 for i,n in enumerate(counts):ax.text(i,104,f'n={n}',ha='center',fontsize=5.4)
 ax.set(xlim=(-.5,4.5),ylim=(0,113),yticks=[0,50,100],xticks=range(5),xticklabels=names,xlabel='Population (millions)');clean_ax(ax);ax.tick_params(labelsize=5.7)
 d=axis_mm(fig,[14,15,77,39]);tag_mm(fig,3,60,'d');rng=np.random.default_rng(20261113);bootrows=[];means=[];replicates=[]
 for name in names:
  g=c[c.size_bin.eq(name)];w=g.pop_2025.to_numpy();vals=g[CAPS+['gciri']].to_numpy();indices=rng.integers(0,len(g),size=(300,len(g)));rep=(vals[indices]*w[indices][...,None]).sum(1)/w[indices].sum(1)[:,None];mean=np.average(vals,axis=0,weights=w);qs=np.quantile(rep,[.025,.975],axis=0);means.append(mean);replicates.append(rep)
  for j,col in enumerate(CAPS+['gciri']):bootrows.append({'size_bin':name,'capacity':col,'mean':mean[j],'n':len(g),'bootstrap_p025':qs[0,j],'bootstrap_p975':qs[1,j],'weighting':'population'})
 boot=pd.DataFrame(bootrows);means=np.asarray(means);ensemble=np.stack(replicates);bundle_rows=[]
 for j,(col,color) in enumerate(zip(CAPS+['gciri'],CC+[P['ink']])):
  for k in range(24):d.plot(range(5),ensemble[:,k,j],color=color,lw=.45,alpha=.20)
  for k in range(300):
   for i,name in enumerate(names):bundle_rows.append({'size_bin':name,'replicate':k,'capacity':col,'population_weighted_mean':ensemble[i,k,j]})
  d.plot(range(5),means[:,j],color=color,marker='o',ms=3.5,mec='white',mew=.7,lw=1.8,ls='-',label=CNAME[j] if j<3 else 'GCIRI')
 d.annotate('',(4,means[-1,2]),(4,means[-1,0]),arrowprops={'arrowstyle':'<->','color':P['slate'],'lw':.6});d.axvspan(1.7,2.3,color=P['slate'],alpha=.05)
 d.text(2,69,'1–5M',ha='center',fontsize=6,color=P['slate']);d.text(3.2,means[-1,2]+1.2,f'+{means[-1,2]-means[-1,0]:.1f} pts',fontsize=6,color=P['slate']);d.set(ylim=(32,72),xlim=(-.15,4.3),xticks=range(5),xticklabels=names,yticks=[35,45,55,65],xlabel='Population (millions)',ylabel='Pop.-weighted score');clean_ax(d);d.tick_params(labelsize=5.7);d.legend(loc='upper left',fontsize=5.2,ncol=2,frameon=False,handlelength=1.5,columnspacing=.7)
 e=axis_mm(fig,[116,15,47,37]);tag_mm(fig,99,60,'e');mega['abs_deficit']=mega[['response_strength','restorative_strength']].min(axis=1)-mega.absorptive_strength;top=mega[mega.abs_deficit.gt(.01)].nlargest(14,'abs_deficit').copy()
 for i,row in enumerate(top.itertuples()):
  vals=[getattr(row,col) for col in CAPS];e.hlines(i,min(vals),max(vals),color='#7A848C',lw=.8);e.hlines(i,vals[0],min(vals[1:]),color=P['rose'],alpha=.17,lw=4,zorder=1)
  for v,col,mark in zip(vals,CC,['o','^','s']):e.scatter(v,i,s=10,marker=mark,color=col,zorder=4)
  e.text(104,i,f'{row.abs_deficit:+.1f}',ha='left',va='center',fontsize=6.8,clip_on=False)
 labels=top.city_name.astype(str).str.replace(' metropolitan area','',regex=False).str.slice(0,18)
 e.set(xlim=(15,100),ylim=(13.6,-.65),yticks=range(14),yticklabels=labels,xticks=[20,60,100],xlabel='Pure indicator strength');clean_ax(e);e.tick_params(labelsize=6.8,length=1.8,pad=1.5);e.text(104,-1.0,'Abs. gap',fontsize=6.8,clip_on=False);e.legend([Line2D([],[],marker=m,ls='none',color=co,ms=3) for m,co in zip(['o','^','s'],CC)],['Abs.','Resp.','Rest.'],loc='lower center',bbox_to_anchor=(.45,1.03),ncol=3,frameon=False,fontsize=6.8,columnspacing=.5,handletextpad=.3,handlelength=.8)
 source('fig4_region_shares',reg.reset_index());source('fig4_size_shares',shares.reset_index().assign(n=counts.values));source('fig4_size_capacities',pd.DataFrame(means[:,:3],columns=CAPS).assign(size_bin=names,n=counts.values));source('fig4_size_bootstrap',boot);source('fig4_size_bootstrap_curves',pd.DataFrame(bundle_rows));source('fig4_megacity_diagnostics',top[['city','city_name','pop_2025']+CAPS+['abs_deficit']])
 add_zoom_system(fig,a,c,'weak')
 export(fig,'fig4_fpv_v2',c,'Capacity bottlenecks across regions and city sizes. Map/country tints denote deterministic weakest pure capacity; exact ties use absorption,response,restoration order. Six insets resolve dense urban clusters; dark rings identify35 megacities. Regional connected tri-dot comparisons and three-sector donuts include global total; Europe restorative-weakest48.6%. Ribbons between size bars connect category proportions schematically,not city movements. Thirty-three of35 megacities are absorptive-weakest(94.3%). Scale curves use population-weighted means and24displayed trajectories from300 city-resampling bootstrap replicates; percentile intervals are retained in audit tables,conditional on assessed cities; no temporal or causal trajectory is inferred. Dumbbells show the14 megacities with largest positive absorptive gaps; absorption gap=min(response,restoration)−absorption may be negative.')
if __name__=='__main__':render()

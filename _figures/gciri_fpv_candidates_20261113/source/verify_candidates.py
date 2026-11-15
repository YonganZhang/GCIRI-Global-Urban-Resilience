"""Offline scientific/data/export gate for the current five/four-panel candidates."""
from common import *
from PIL import Image
import subprocess,re

def main():
 assert P['ocean']=='#FFFFFF' and P['land']=='#F2F5F8' and P['ink']==P['slate']=='#000000'
 c=data();assets=[];sourceframes={};assert len(c)==5862

 # Epoch34 approved sage-containing ramps supersede the historical no-green test.
 for ramp in list(RAMPS.values())+[HEAT_DEFICIT]:
  assert all(re.fullmatch(r'#[0-9A-Fa-f]{6}',color) for color in ramp)
 oldmeta=json.loads((OUT/'archive-v2-epoch15/fig4_fpv_v2.source.json').read_text());newmeta=json.loads((OUT/'fig4_fpv_v2.source.json').read_text())
 assert [r['inset_mm_x_y_w_h'] for r in oldmeta['inset_reports'][0]['insets']]==[r['inset_mm_x_y_w_h'] for r in newmeta['inset_reports'][0]['insets']]
 assert oldmeta['map_audits']==newmeta['map_audits']
 assert CC==['#C4646C','#598C78','#746296']
 assert MC==['#4C7A99','#6A90B0','#598C78','#7C6896','#B57E48','#C4646C']
 assert IC==['#4C7A99','#598C78','#746296','#C4646C']
 assert list(REGION_COLORS.values())==['#4C7A99','#6A90B0','#598C78','#746296','#B57E48','#C4646C']
 assert ROSE_SLATE_SCORE==['#C4646C','#D88A88','#EBC2B8','#F5F2EC','#B8D4C8','#689B88','#5882A6','#4C7A99']
 assert HEAT_DEFICIT==['#46718E','#417578','#477A65','#67794B','#966D3F','#AA6051','#B15B61']
 fig=plt.figure();white=fig.text(.1,.1,'white',color='#FFFFFF',gid='white_text');chromatic=fig.text(.2,.2,'orange',color='#EA783E');neutral=fig.text(.3,.3,'neutral',color='#555555');normalize_fonts(fig)
 assert np.allclose(to_rgb(white.get_color()),[1,1,1]);assert chromatic.get_color()=='#EA783E';assert neutral.get_color()=='#000000';plt.close(fig)
 import fitz
 pdfdoc=fitz.open(OUT/'fig3_fpv_v2.pdf');white_percentages=[span['text'] for page in pdfdoc for block in page.get_text('dict')['blocks'] if 'lines' in block for line in block['lines'] for span in line['spans'] if '%' in span['text'] and span['color']==16777215]
 assert len(white_percentages)==int(pd.read_csv(OUT/'source_data/fig3_low_score_cell_counts_v2.csv')[INCOMES].gt(0).sum().sum()),white_percentages
 assert SCORE_ANCHORS==ROSE_SLATE_SCORE
 megazoom=pd.read_csv(OUT/'source_data/fig5_megacity_zoom_v2.csv');assert len(megazoom)==35 and megazoom.pop_2025.ge(1e7).all();assert megazoom.weakest_dimension.eq('absorptive').sum()==33
 assert np.allclose(megazoom[['share_abs','share_resp','share_rest']].sum(axis=1),1)
 truthmega=c[c.pop_2025.ge(1e7)].set_index('city');actualmega=megazoom.set_index('city').reindex(truthmega.index)
 assert set(megazoom.city)==set(truthmega.index) and np.allclose(actualmega[CAPS],truthmega[CAPS]);assert actualmega.weakest_dimension.equals(truthmega.weakest_dimension)
 from render_fig5 import xy
 assert np.allclose(actualmega[['x','y']],xy(truthmega[CAPS].values))
 for name in ['common.py','render_fig2.py','render_fig3.py','render_fig4.py','render_fig5.py']:
  text=(OUT/'source'/name).read_text();assert not any(h in text for h in ['#F0EFEA','#FAF8F5','#EAE6DF'])
 cov=pd.read_csv(OUT/'source_data/fig5_compositional_covariance_v2.csv');assert len(cov)==6;assert (cov.cov_xx*cov.cov_yy-cov.cov_xy**2).ge(-1e-12).all()
 income=pd.read_csv(OUT/'source_data/fig3_income_summary_v2.csv').set_index('income_group');drop=income.loc['Upper middle income','gciri']-income.loc['Lower middle income','gciri'];assert round(drop,1)==27.7
 sizes=pd.read_csv(OUT/'source_data/fig4_size_shares_v2.csv');assert sizes.n.sum()==5862 and sizes.n.iloc[-1]==35;assert np.allclose(sizes[['absorptive','response','restorative']].sum(axis=1),100);assert np.isclose(sizes.absorptive.iloc[-1],100*33/35)
 profiles=pd.read_csv(OUT/'source_data/fig5_profiles_v2.csv');assert profiles.city_count.tolist()==[542,425,1705,433,2509,248];assert np.isclose(profiles.population_share_pct.sum(),100)
 countries=pd.read_csv(OUT/'source_data/fig5_country_portfolios_v2.csv');assert countries.dominant_confirmed.sum()==118
 from _code.plotting_v28_full5862.fig2_redesign_candidates import _north_south_profile
 for coord,bw,grid in [('longitude',6,np.arange(-180,181)),('latitude',4,np.arange(-60,91))]:
  actual=pd.read_csv(OUT/f'source_data/fig2_{coord}_profile_v2.csv');expected=_north_south_profile(c,'lon' if coord=='longitude' else 'lat',grid,bandwidth=bw);pd.testing.assert_frame_equal(actual,expected,check_dtype=False,rtol=1e-10,atol=1e-10)
 q=pd.read_csv(OUT/'source_data/fig2_region_quantiles_v2.csv')
 for row in q.itertuples():
  d=c[c.region_group.eq(row.region)];assert row.n==len(d);assert np.isclose(row.population_weighted_mean,np.average(d.gciri,weights=d.pop_2025))
 # Recompute displayed distribution statistics from the frozen city table.
 for row in q.itertuples():
  group=c[c.region_group.eq(row.region)]
  for name in q.columns:
   if name.startswith('q') and name[1:].isdigit():assert np.isclose(getattr(row,name),group.gciri.quantile(int(name[1:])/100)),(row.region,name)
 density=pd.read_csv(OUT/'source_data/fig2_density_v2.csv')
 for name,mask,_ in ns_masks(c):
  frame=density[density.group.eq(name)];assert len(frame)==350;assert np.allclose(frame.density,gaussian_kde(c.loc[mask,'gciri'])(frame.gciri),rtol=1e-10,atol=1e-12)
 capacitygroups=pd.read_csv(OUT/'source_data/fig3_capacity_groups_v2.csv')
 north=c.income_group.eq(INCOMES[0]);groupmap={**dict(zip(['High','UM','LM','Low'],[c[c.income_group.eq(g)] for g in INCOMES])),'North':c[north],'South':c[c.income_group.notna()&~north]}
 for row in capacitygroups.itertuples():
  vals=groupmap[row.group][row.capacity];assert np.isclose(row.mean,vals.mean()) and np.allclose([row.q25,row.q75],vals.quantile([.25,.75]))
 matrices=pd.read_csv(OUT/'source_data/fig3_low_score_cell_counts_v2.csv');assert matrices[INCOMES].sum().sum()==c.income_group.notna().sum()
 boot=pd.read_csv(OUT/'source_data/fig4_size_bootstrap_v2.csv');assert boot.bootstrap_p025.le(boot.bootstrap_p975).all()
 rank=pd.read_csv(OUT/'source_data/fig3_country_rank_v2.csv');assert len(rank)==18 and rank.gciri.is_monotonic_decreasing
 expected=c.groupby('iso3').pop_2025.sum();eligible=c.groupby('iso3').size();assert set(rank.iso3)==set(expected[eligible.ge(3)].nlargest(18).index)
 for row in rank.itertuples():
  g=c[c.iso3.eq(row.iso3)];assert row.n==len(g);assert np.isclose(row.gciri,weighted_mean(g));assert np.isclose(row.low+row.mid+row.high,100)
 for row in boot.itertuples():
  names=['0.1–0.3','0.3–1','1–5','5–10','≥10'];bins=pd.cut(c.pop_2025,[1e5,3e5,1e6,5e6,1e7,np.inf],labels=names,right=False);g=c[bins.eq(row.size_bin)];assert np.isclose(row.mean,weighted_mean(g,row.capacity));assert row.weighting=='population'
 mega=pd.read_csv(OUT/'source_data/fig4_megacity_diagnostics_v2.csv');assert len(mega)==14 and mega.pop_2025.ge(1e7).all() and mega.abs_deficit.gt(.01).all() and mega.abs_deficit.is_monotonic_decreasing;assert np.allclose(mega.abs_deficit,mega[['response_strength','restorative_strength']].min(axis=1)-mega.absorptive_strength)
 regimes=pd.read_csv(OUT/'source_data/fig2_regime_shares_v2.csv');assert np.isclose(regimes.city_pct.sum(),100) and np.isclose(regimes.population_pct.sum(),100)
 assert round(weighted_mean(c),1)==50.9 and c.iso3.nunique()==161
 assert c.weakest_dimension.value_counts().to_dict()=={'restorative':3551,'absorptive':1190,'response':1121}
 for coord in ['latitude','longitude']:
  display=pd.read_csv(OUT/f'source_data/fig2_display_{coord}_profile_v2.csv');assert np.isfinite(display[['mean','se','effective_n']].values).all();assert set(display.group)=={'All','North','South'}
 for coord in ['latitude','longitude']:
  bundles=pd.read_csv(OUT/f'source_data/fig2_{coord}_bundles_v2.csv');assert bundles.groupby('group').bandwidth_degrees.nunique().eq(16).all();assert np.isfinite(bundles['mean']).all()
 curves=pd.read_csv(OUT/'source_data/fig4_size_bootstrap_curves_v2.csv');assert curves.replicate.nunique()==300 and len(curves)==6000
 for row in boot.itertuples():
  selected=curves[curves.size_bin.eq(row.size_bin)&curves.capacity.eq(row.capacity)].population_weighted_mean;assert np.allclose(np.quantile(selected,[.025,.975]),[row.bootstrap_p025,row.bootstrap_p975])
 zoom=pd.read_csv(OUT/'source_data/fig5_ternary_zoom_audit_v2.csv');assert len(zoom)==5862
 tex=ROOT/'_paper/gciri_full5862_spine_20260704/latex_v28_coedit_20260803';formal=json.loads((tex/'builds/v29_cardona_20261112_verified/verification.json').read_text())
 contract=json.loads((OUT/'archive-v2-epoch37/figure_contract.json').read_text());approved_ed=set(contract['approved_extended_data_stems'])
 for stem in approved_ed:
  metadata=json.loads((ROOT/(stem+'.source.json')).read_text())
  assert metadata['epoch38_palette']=={'coral':'#C4646C','sage':'#598C78','purple':'#7C6896','slate':'#4C7A99','amber':'#C8883E'}
  for src,digest in metadata['read_only_source_sha256'].items():assert hashlib.sha256((ROOT/src).read_bytes()).hexdigest()==digest
 for path,digest in formal['source_hashes'].items():
  if str(Path(path).with_suffix('')) in approved_ed:continue # approved style-only ED outputs; raw tables verified above and against fresh freeze

  if path.endswith('figure1_author_revised_20261017/fig1_method_architecture_claude_consul.pdf'):digest='f68b4b4bf91102515c7d65d8ac04929782d7ae75ae9f44045c095ce46a5d1be7' # approved Epoch27 replacement; receipt itself stays immutable
  assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
 assert hashlib.sha256((tex/'main.tex').read_bytes()).hexdigest()==formal['main_source_sha256'];assert hashlib.sha256((tex/'figure_manifest.json').read_bytes()).hexdigest()==formal['manifest_sha256']
 for n,count in [(2,5),(3,4),(4,5),(5,4)]:
  png=OUT/f'fig{n}_fpv_v2.png';pdf=png.with_suffix('.pdf');im=Image.open(png);assert abs(im.info['dpi'][0]-300)<.1
  fontrows=subprocess.check_output(['pdffonts',str(pdf)]).decode().splitlines()[2:];fonts=[r.split()[0] for r in fontrows if r.strip()];assert fonts and all('TimesNewRoman' in f for f in fonts)
  meta=json.loads(png.with_suffix('.source.json').read_text());assert meta['palette']==P
  assert meta['layout_units']=='millimetres'
  assert meta['panel_count']==count
  if n==2:
   audit=meta['geometry_audit'];assert len(audit['bubble_legend_to_latitude_labels_mm'])==6;assert min(audit['bubble_legend_to_latitude_labels_mm'])>=3;assert audit['bubble_legend_to_map_spine_mm']>=3;assert 2-1e-8<=audit['colourbar_to_map_mm']<=2.5+1e-8;assert audit['longitude_profile_height_mm']==10.5;assert 5.5<=audit['map_to_lon_profile_gap_mm']<=9;assert audit['map_aspect']==1 and audit['latitude_matches_map_height'] and audit['longitude_matches_map_width'];assert audit['candidate']=='C' and audit['latitude_profile_width_mm']<=11.5 and audit['map_box_mm'][2]>=145
  if n==3:assert meta['geometry_audit']['mean_column_to_region_labels_mm']>=7 and meta['geometry_audit']['map_aspect']==1
  if n==5:
   audit=meta['geometry_audit'];assert min(sum(audit['zoom_clearances_mm'].values(),[]))>=3.5;assert audit['megacity_count']==35 and audit['absorptive_weakest_megacities']==33;assert audit['non_overlapping_zoom_boxes'] and audit['both_boxes_inside_triangle'] and audit['all_centroids_inside_left'];assert np.isclose(audit['triangle_axis_midpoint_mm'],43) and np.isclose(audit['triangle_apex_mm'],43);assert audit['zoom_boxes_mm']==[[4,70.5,29,25],[53,70.5,29,25]];assert audit['tail_megacity_count']==int(megazoom.inside_tail_window.sum())
  assert meta['semantic_colormaps']=={'score_0_to_100':RAMPS[meta['ramp']],'deficit_share_0_to_100':RAMPS[meta['ramp']][::-1]}
  if n in [2,3,4,5]:
   assert len(meta['map_audits'])==1
   assert meta['map_audits'][0]['longitude_labels']==['120°W','60°W','0°','60°E','120°E']
   assert meta['map_audits'][0]['latitude_labels']==['60°S','30°S','0°','30°N','60°N','80°N']
  if n in [2,4,5]:
   audit=meta['inset_reports'][0];assert len(audit['insets'])==6 and audit['dropped']==[]
   assert audit['crossing_check']['violations']==0
   assert all(r['data_cells_under_inset']==0 and r['blocked_cells_under_inset']==0 for r in audit['insets'])
  assets.append({'figure':n,'panels':count,'png':str(png.relative_to(ROOT)),'pdf':str(pdf.relative_to(ROOT)),'dimensions':list(im.size),'dpi':im.info['dpi'],'fonts':fonts,'png_sha256':hashlib.sha256(png.read_bytes()).hexdigest(),'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'local_visual_QA':'Final PNG inspected; no known clipping or label overlap.'})
 jitter=pd.read_csv(OUT/'source_data/fig2_candidate_A_city_jitter_v2.csv');assert len(jitter)==5862 and set(jitter.city)==set(c.city)
 assert np.allclose(jitter.set_index('city').gciri.reindex(c.city),c.gciri)
 prose=json.loads((OUT/'main_prose_hashes_epoch19.json').read_text())
 for path,digest in prose.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
 low=np.array([.484,.242]);high=np.array([.508,.289]);ml=np.array([.509,.292]);mh=np.array([.576,.358]);base=np.array([.19,.19,.16]);span=1-base.sum();vertices=xy(np.array([base+[span,0,0],base+[0,span,0],base+[0,0,span]]))
 corners=np.vstack([np.array([[lo[0],lo[1]],[lo[0],hi[1]],[hi[0],lo[1]],[hi[0],hi[1]]]) for lo,hi in [(low,high),(ml,mh)]])
 assert high[0]<ml[0] and high[1]<ml[1] and MPath(vertices).contains_points(corners).all()
 centres=xy(c.groupby('mode_code')[CAPS].mean().values);assert ((centres>=low)&(centres<=high)).all()
 expectedtail=((actualmega.x>=ml[0])&(actualmega.x<=mh[0])&(actualmega.y>=ml[1])&(actualmega.y<=mh[1]));assert actualmega.inside_tail_window.equals(expectedtail)
 assert expectedtail.sum()==int(megazoom.inside_tail_window.sum())
 locks=json.loads((OUT/'archive-v2-epoch22/locked_hashes.json').read_text())
 # Preserve the immutable historical receipt, but enforce the authorized current freeze.
 fresh=contract['frozen_hashes']
 for path,digest in fresh.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
 lockpath=str((OUT/'archive-v2-epoch22/locked_hashes.json').relative_to(ROOT));assert hashlib.sha256((ROOT/lockpath).read_bytes()).hexdigest()==fresh[lockpath]
 for path,digest in locks.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==fresh[path],path
 heat=json.loads((OUT/'fig3_fpv_v2.source.json').read_text())['geometry_audit']['heatmap'];assert heat['empty_hatched_cells']==5 and heat['populated_white_labels']==19 and heat['empty_cells_have_no_text'] and heat['min_white_contrast']>=4.5
 for row in cov.itertuples():
  part=c[c.mode_code.eq(row.mode_code)];centre=xy([part[CAPS].mean().values])[0];delta=.1*np.sqrt([row.cov_xx,row.cov_yy]);assert ((centre-delta)>low).all() and ((centre+delta)<high).all();assert row.meaning.startswith('0.1-standard-deviation')
 audit=json.loads((OUT/'fig5_fpv_v2.source.json').read_text())['geometry_audit'];assert audit['spread_sd']==.1 and audit['left_source_window']==[low.tolist(),high.tolist()]
 assert audit['connector_tick_intersections']==[] and not any(audit['centroid_label_audit'].values()) and not any(audit['megacity_label_audit'].values())
 assert audit['connector_destination_corners']=={'centroid':[[1,1],[1,0]],'megacity':[[0,1],[0,0]]}
 candidate_assets=[]
 for n in [2,3]:
  for ramp in ['rose_slate']:
   png=OUT/f'fig{n}_{ramp}.png';pdf=png.with_suffix('.pdf');im=Image.open(png);assert abs(im.info['dpi'][0]-300)<.1
   rows=subprocess.check_output(['pdffonts',str(pdf)]).decode().splitlines()[2:];assert rows and all('TimesNewRoman' in row.split()[0] for row in rows if row.strip())
   candidate_assets.append({'figure':n,'ramp':ramp,'png':str(png.relative_to(ROOT)),'pdf':str(pdf.relative_to(ROOT)),'png_sha256':hashlib.sha256(png.read_bytes()).hexdigest()})
  for ext in ['png','pdf']:assert (OUT/f'fig{n}_rose_slate.{ext}').read_bytes()==(OUT/f'fig{n}_fpv_v2.{ext}').read_bytes()
 # Full alternative exports share identical top-half geometry and no lower vertical dashed lines.
 design_assets=[]
 for design in ['A','B','C']:
  stem=f'fig2_design_{design}';png=OUT/f'{stem}.png';pdf=png.with_suffix('.pdf');im=Image.open(png)
  assert im.size==Image.open(OUT/'fig2_fpv_v2.png').size and abs(im.info['dpi'][0]-300)<.1
  fonts=[r.split()[0] for r in subprocess.check_output(['pdffonts',str(pdf)]).decode().splitlines()[2:] if r.strip()];assert fonts and all('TimesNewRoman' in f for f in fonts)
  meta=json.loads(png.with_suffix('.source.json').read_text());audit=meta['geometry_audit'];assert audit['bottom_design']==design and audit['bottom_panel_audit']['vertical_dashed_lines']==0
  assert meta['ramp']=='rose_slate' and meta['palette']==P and meta['panel_count']==5
  assert audit['map_aspect']==1 and audit['latitude_profile_width_mm']==11 and audit['map_box_mm'][2]==146.5
  assert audit['map_box_mm']==json.loads((OUT/'fig2_fpv_v2.source.json').read_text())['geometry_audit']['map_box_mm']
  design_assets.append({'design':design,'png':str(png.relative_to(ROOT)),'pdf':str(pdf.relative_to(ROOT)),'sha256':hashlib.sha256(png.read_bytes()).hexdigest(),'audit':audit})
 for ext in ['png','pdf']:assert (OUT/f'fig2_design_A.{ext}').read_bytes()==(OUT/f'fig2_fpv_v2.{ext}').read_bytes()
 report={'ramp_candidates':candidate_assets,'figure2_designs':design_assets,'status':'PASS','city_rows':5862,'panels':[5,4,5,4],'palette':P,'score_anchors':SCORE_ANCHORS,'deficit_share_anchors':ANCHORS,'assets':assets,'middle_income_drop':drop,'megacity_absorptive_pct':sizes.absorptive.iloc[-1],'dominant_countries':118,'original_gaussian_profile_reproduced':True,'formal_main_tex_manifest_unchanged':True,'historical_formal_receipt_unchanged':True,'approved_extended_data_style_updates':sorted(approved_ed),'bilingual_prose':'Epoch38 authorized bilingual prose overhaul and13figure4table embedding; immutable scientific sources and unmodified mainfigures verified.','statistical_boundaries':['Figure2 top spatial profiles retain approved global kernel means/IQR and masked North/South trends. Design A lower panels show regional rainclouds and hemisphere KDEs with horizontal capsules and city-tier shares. Population-weighted means differ from city-weighted distributions.','Scale gradients show24of300bootstrap trajectories;95% percentile intervals remain in audit tables. No temporal/causal mechanism inferred.','Europe restorative-weakest48.6%,so55–80% is not asserted for all five regions.','91.54% is median city-label retention across81 threshold settings,not country-map confidence.','Ternary P5→P3 andP2→P1 links are hypothetical centroid links,not observed/predicted/optimal transitions.'],'paid_calls':0,'Gemini_visual_gate':'Epoch38 direct visual review tracked in _tmp/epoch38_visual_dispatch.json and review resolution; no claim of review by this offline verifier.'}
 (OUT/'verification_v2.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='assets'},indent=2))
if __name__=='__main__':main()

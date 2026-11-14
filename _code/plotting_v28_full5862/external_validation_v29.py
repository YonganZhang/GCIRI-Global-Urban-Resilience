"""Offline, deterministic v29 proxy checks. No model or network calls.
Run from project root with Python, pandas, scipy and pyarrow.
P values are descriptive two-sided scipy asymptotic tests, not exact randomization tests.
Country-inherited metrics and observational cross-run contrasts are never city-level truth.
"""
from pathlib import Path
import json,hashlib,re,unicodedata,shutil,sys
import numpy as np
import pandas as pd
from scipy.stats import pearsonr,spearmanr
ROOT=Path(__file__).resolve().parents[2]
V=ROOT/'_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112'
PAPER=ROOT/'_paper/gciri_full5862_spine_20260704'
OUT=PAPER/'external_validation_v29_20261114'
LOCAL=ROOT/'_data/external_validation_v29'
SIB=ROOT.parent/'自己-严老师的能源安全指数-6b51dd/data'
CAP=['gciri','absorptive_strength','response_strength','restorative_strength']
ROWS=[];INPUTS={};MATCHES={}
def load(p):
 p=Path(p)
 if not p.exists() and p.name in ['step_03_r1.csv','step_04_r2.csv']:p=p.with_name(p.stem+'_ratings.csv.gz')
 INPUTS[str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 return pd.read_parquet(p) if p.suffix=='.parquet' else pd.read_csv(p)
def norm(x):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',str(x)).encode('ascii','ignore').decode().lower())
ALIASES={'saopaulo':'saopaulo','newyorkcity':'newyork','washingtondc':'washington','delhi':'newdelhi','ho chi minh city':'hochiminhcity','bombay':'mumbai','peking':'beijing','santiago de chile':'santiago'}
def key(x):
 s=norm(str(x).split(',')[0]);return ALIASES.get(s,s)
def corr(frame,x,y,scope,benchmark):
 z=frame[[x,y]].apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
 if len(z)<3 or z[x].nunique()<2 or z[y].nunique()<2:return
 r,p=pearsonr(z[x],z[y]);rho,sp=spearmanr(z[x],z[y]);ROWS.append(dict(scope=scope,benchmark=benchmark,x=x,y=y,n=len(z),pearson_r=float(r),pearson_p=float(p),spearman_rho=float(rho),spearman_p=float(sp)))
def demean(d,cols):
 d=d.copy();n=d.groupby('iso3').city.transform('size');d=d[n>=3].copy()
 for col in cols:d[col]=d[col]-d.groupby('iso3')[col].transform('mean')
 return d

def main():
 OUT.mkdir(parents=True,exist_ok=True);LOCAL.mkdir(parents=True,exist_ok=True)
 # Copy explicitly allowed read-only sibling sources, never mutate the sibling.
 sources=[SIB/'processed/cesi_master_indicators_poc500.csv',SIB/'processed/cesi_indicator_c2_wb_outage_poc500.csv']+list((SIB/'raw/indicators/world_bank').glob('*_wb_*.csv'))
 sources=[p for p in sources if p.name.startswith('cesi_') or any(t in p.name for t in ['outages_per','firms_pct','value_lost','td_loss'])]
 for src in sources:
  if src.exists():shutil.copy2(src,LOCAL/src.name)
 c=load(V/'analysis/full_gciri_with_meta.csv');assert len(c)==5862 and c.city.is_unique
 master=load(ROOT/'_outputs/master_v27_6/master_v28_ucdb.parquet');c=c.merge(master[['ucdb_id','exp_ntl_city__RAW']],on='ucdb_id',how='left',validate='one_to_one');c['log_ntl']=np.log1p(c.exp_ntl_city__RAW)
 dm=demean(c,CAP+['r_ph_city','log_ntl']);assert len(dm)==5819 and dm.iso3.nunique()==127
 for x in CAP+['r_ph_city']:corr(dm,x,'log_ntl','city-within-country','VIIRS NTL proxy')
 poc=load(LOCAL/'cesi_master_indicators_poc500.csv');matched=[]
 for idx,row in poc.iterrows():
  same=c[c.iso3.eq(row.country_iso3)];dist=np.hypot(same.lat-row.latitude_x,same.lon-row.longitude_x)
  if len(dist) and max(abs(same.loc[dist.idxmin()].lat-row.latitude_x),abs(same.loc[dist.idxmin()].lon-row.longitude_x))<.2:
   hit=same.loc[dist.idxmin()].to_dict();hit.update({col:row[col] for col in ['gdp_sum_2020_ppp','gdp_avg_2020_ppp']});hit['poc_city']=row.city;hit['distance_degrees']=float(dist.min());matched.append(hit)
 g=pd.DataFrame(matched).sort_values('distance_degrees').drop_duplicates('city');MATCHES['GDP']={'n_poc_rows':len(poc),'raw_matched_poc_rows':len(matched),'canonical_collisions_removed':len(matched)-len(g),'n_unique_canonical':len(g),'rule':'nearest Euclidean candidate with each coordinate difference <0.2 degrees within identical ISO3; canonical collisions retain nearest'};g.to_csv(OUT/'gdp_city_matches.csv',index=False)
 for col in ['gdp_sum_2020_ppp','gdp_avg_2020_ppp']:
  for x in CAP:corr(g,x,col,'city-proxy','GDP coordinate match');corr(demean(g,CAP+[col]),x,col,'city-within-country','GDP coordinate match')
 # Latest available observation per country, with explicit unmatched names.
 # Offline country normalization uses canonical names and Natural Earth ISO metadata.
 country_alias={'congodemrep':'COD','congorep':'COG','egyptarabrep':'EGY','iranislamicrep':'IRN','yemenrep':'YEM','korearep':'KOR','laopdr':'LAO','slovakrepublic':'SVK','kyrgyzrepublic':'KGZ','russianfederation':'RUS','venezuela rb':'VEN','venezuelarb':'VEN','gambi athe':'GMB','gambiathe':'GMB','bahamasthe':'BHS','turkiye':'TUR','cotedivoire':'CIV','westbankandgaza':'PSE','syrianarabrepublic':'SYR'}
 byname={norm(row.country_name):row.iso3 for row in c.itertuples()}
 def iso(name):
  n=norm(name)
  if n in country_alias:return country_alias[n]
  if n in byname:return byname[n]
  return None
 means=c.groupby('iso3')[CAP].mean().reset_index()
 for path in sorted(LOCAL.glob('*_wb_*.csv')):
  if path.name.startswith('cesi_'):continue
  w=load(path);cols=[x for x in w if x.startswith('wb_')];col=cols[0];w['iso3']=w.country_name.map(iso);MATCHES[col+'_unmatched_names']=sorted(w.loc[w.iso3.isna(),'country_name'].dropna().unique().tolist());w[col]=pd.to_numeric(w[col],errors='coerce');w=w.dropna(subset=[col,'iso3']).sort_values('year').drop_duplicates('iso3',keep='last');m=means.merge(w[['iso3',col,'year']],on='iso3',validate='one_to_one');m.to_csv(OUT/(col+'_country_matches.csv'),index=False);MATCHES[col]={'n':len(m),'years':sorted(m.year.unique().tolist()),'aggregation':'unweighted v29 city mean matched to latest nonmissing country observation; WBES and WDI country-level only'}
  for x in CAP:corr(m,x,col,'national-WBES' if 'td_loss' not in col else 'national-WDI',col)
 outage=load(LOCAL/'cesi_indicator_c2_wb_outage_poc500.csv');m=g.merge(outage,on='poc_city' if False else 'city') if False else g.merge(outage,left_on=['poc_city','iso3'],right_on=['city','country_iso3'],suffixes=('','_poc'))
 for x in CAP:corr(m,x,'wb_outages_per_month_ic_elc','city-matched-national-WBES','POC500 inherited outages')
 # Conservative name matching: explicit historic mapping, then unique normalized city name.
 mapping=load(LOCAL/'city_name_mapping.csv');names={}
 for row in c.itertuples():names.setdefault(key(row.city_name),[]).append(row)
 for filename,cols,mapcol in [('eiu_safe_cities_2024.csv',['raw_score','infra_security','health_security'],'eiu_safe_name'),('numbeo_qol_2024.csv',['qol_index','pollution','purchasing_power'],'numbeo_name')]:
  src=ROOT/'代码/pipeline_v25/data/external_validation'/filename
  if src.exists():shutil.copy2(src,LOCAL/filename)
  e=load(LOCAL/filename).drop_duplicates('city_name_external');matched=[];unmatched=[]
  maps={str(row[mapcol]):row for _,row in mapping.dropna(subset=[mapcol]).iterrows()}
  for _,row in e.iterrows():
   ext=row.city_name_external;explicit=maps.get(str(ext));name=explicit.our_city if explicit is not None else (row.get('city_name_our') if pd.notna(row.get('city_name_our')) else ext);candidates=names.get(key(name),[])
   isocode=explicit.our_iso3 if explicit is not None else row.get('iso3')
   if pd.notna(isocode):candidates=[a for a in candidates if a.iso3==isocode]
   if len(candidates)==1:
    result=candidates[0]._asdict();result.update({col:row[col] for col in cols});result['external_name']=ext;matched.append(result)
   else:unmatched.append(ext)
  m=pd.DataFrame(matched).drop_duplicates('city');m.to_csv(OUT/(filename.replace('.csv','_matches.csv')),index=False);MATCHES[filename]={'source_unique':len(e),'matched_unique':len(m),'unmatched':unmatched,'rule':'explicit mapping or unique accent/punctuation-normalized name, restricted ISO3 where known'}
  for col in cols:
   for x in CAP:corr(m,x,col,'city-benchmark',filename)
 # Observational historical run contrast, not a randomized retrieval-only ablation.
 old=V.parent/'v28_b50_7council_20260530';off=V.parent/'v28_b50_post_cityf_fix_20260603_000552';a=load(old/'step_05_consul.csv');z=load(off/'step_05_consul.csv');m=a[['city','indicator','mean_score']].merge(z[['city','indicator','mean_score']],on=['city','indicator'],suffixes=('_retrieval','_off'),validate='one_to_one');assert len(m)==900 and m.mean_score_retrieval.between(0,100).all();corr(m,'mean_score_retrieval','mean_score_off','50-city-retrieval-cross-run','cell-level');cm=m.groupby('city')[['mean_score_retrieval','mean_score_off']].mean();corr(cm,'mean_score_retrieval','mean_score_off','50-city-retrieval-cross-run','city-mean')
 retrieval={'n_cells':len(m),'n_cities':len(cm),'cell_MAE_0_100':float(abs(m.mean_score_retrieval-m.mean_score_off).mean()),'cell_MAD_0_100':float(np.median(abs(m.mean_score_retrieval-m.mean_score_off))),'city_MAE_0_100':float(abs(cm.mean_score_retrieval-cm.mean_score_off).mean()),'city_MAD_0_100':float(np.median(abs(cm.mean_score_retrieval-cm.mean_score_off))),'confounding':'historical runs differ in dates, council coverage and pipeline corrections; association is not a causal retrieval-only effect'}
 sys.path.insert(0,str(ROOT/'_pipelines/01_baseline_gciri'));from evidence_quality import detect_city_evidence_marker,CITY_EVIDENCE_RE
 retrieval['CITY_EVIDENCE_RE']=CITY_EVIDENCE_RE.pattern;retrieval['evidence']={}
 for label,path in [('audit',old),('baseline',V)]:
  for stage in ['r1','r2']:
   e=load(path/f'step_{"03" if stage=="r1" else "04"}_{stage}.csv');retrieval['evidence'][label+'_'+stage]={'n':len(e),'labels_pct':(e.evidence_strength.fillna('missing').value_counts(normalize=True)*100).to_dict(),'valid_labels_pct':(e.evidence_strength.dropna().value_counts(normalize=True)*100).to_dict(),'no_lexical_marker_pct':float((~e.reasoning.map(detect_city_evidence_marker)).mean()*100) if 'reasoning' in e else float((~e.city_evidence_marker.astype(bool)).mean()*100)}
 tavily=old/'step_02_tavily.yml';import yaml
 t=yaml.safe_load(tavily.read_text());retrieval['tavily_artifact']={'sha256':hashlib.sha256(tavily.read_bytes()).hexdigest(),'n_cities':t.get('n_cities'),'n_missing':t.get('n_missing'),'nonempty_contexts':sum(bool(v) for v in t.get('tavily',{}).values())}
 # Record the actual code injection switches without inferring historical booleans from current defaults.
 retrieval['historical_config_files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in old.glob('*meta.yml')};retrieval['injection_note']='All50 step02 contexts exist. Historical commit e8528f9 prompt_builder.py lines214-222 gates injection on _include_tavily or LLM_INCLUDE_TAVILY; the persisted run metadata does not record that switch. Therefore injection into actual prompts is not independently established by the context file alone.'
 normc={key(row.city_name):row for row in c.itertuples()};align=[]
 for name in cm.index:
  hits=[row for row in c.itertuples() if row.city_name==name]
  if not hits:hits=[normc[key(name)]] if key(name) in normc else []
  if len(hits)==1:align.append({'audit_city':name,'city':hits[0].city,'iso3':hits[0].iso3,'ucdb_id':hits[0].ucdb_id})
 pd.DataFrame(align).to_csv(OUT/'audit50_v29_alignment.csv',index=False);retrieval['v29_name_alignment_n']=len(align);retrieval['v29_unmatched_names']=sorted(set(cm.index)-{a['audit_city'] for a in align})
 # Full precision versus stored modes and exact tie policies.
 mode=load(PAPER/'result4_mode_validation_20261112_211732/city_mode_table.csv');strength=['absorptive_strength','response_strength','restorative_strength'];v=c[strength].to_numpy();vm=mode[strength].to_numpy();mega=c[c.pop_2025>=1e7];gap=mega[strength[1:]].min(axis=1)-mega[strength[0]]
 facts={'countries_ge3':127,'cities_ge3':len(dm),'city_coverage_pct':len(dm)/len(c)*100,'population_coverage_pct':dm.pop_2025.sum()/c.pop_2025.sum()*100,'megacities':len(mega),'megacity_positive_gap_gt001':int((gap>.01).sum()),'megacity_exact_zero_gap':int((gap==0).sum()),'megacity_negative_gap':int((gap<0).sum()),'megacity_deterministic_weakest':dict(zip(strength,np.bincount(np.argmin(mega[strength].to_numpy(),axis=1),minlength=3).tolist())),'full_precision_exact_minimum_ties':int(((v==v.min(axis=1)[:,None]).sum(axis=1)>1).sum()),'stored_exact_minimum_ties':int(((vm==vm.min(axis=1)[:,None]).sum(axis=1)>1).sum()),'rounded_two_decimal_minimum_ties':int(((np.round(vm,2)==np.round(vm,2).min(axis=1)[:,None]).sum(axis=1)>1).sum()),'stored_nearties_0011':int(((vm-vm.min(axis=1)[:,None]<=.011+1e-9).sum(axis=1)>1).sum())}
 consul=load(V/'step_05_consul.csv');sys.path.insert(0,str(ROOT/'_code/llm'));from tier_to_score import TIER_TO_MIDPOINT
 consul['tier_score']=consul.tier.map(TIER_TO_MIDPOINT);assert consul.tier_score.notna().all();wide=consul.pivot(index='city',columns='indicator',values='tier_score');ab=[]
 for name,drops in [('full',[]),('no_research_technology',['Research_Development','Technology_achievement_index']),('civic_three',['Research_Development','Technology_achievement_index','Economic_complexity_index'])]:
  restcols=[x for x in wide if x in ['Access_to_quality_education','Economic_complexity_index','Government_Effectiveness_Index','Human_Development_Index','Research_Development','Technology_achievement_index'] and x not in drops]
  assert len(restcols)==6-len(drops),(name,restcols)
  a=c.set_index('city')[strength].copy();a[strength[0]]=wide[['Building_safety_governance','Urban_ecosystem_health','Urban_income_equity','Urban_safety_and_social_cohesion','Housing_habitability','Infrastructure_quality']].mean(axis=1);a[strength[1]]=wide[['Urban_mobile_connectivity','Municipal_public_integrity','Local_financial_buffer_capacity','Logistics_performance_index','Local_economic_stability','Local_governance_stability']].mean(axis=1);a[strength[2]]=wide[restcols].mean(axis=1);vv=a.to_numpy();labels=(vv-vv.min(axis=1)[:,None]<=1e-9).argmax(axis=1);near=vv-vv.min(axis=1)[:,None]<=.011+1e-9;frac=near/near.sum(axis=1)[:,None];mg=c.set_index('city').loc[a.index].pop_2025>=1e7
  for label,mask in [('all',np.ones(len(a),dtype=bool)),('megacity',mg.to_numpy())]:
   ab.append({'construct':name,'scope':label,'n':int(mask.sum()),'restorative_indicators':len(restcols),'absorptive_weakest_pct':float((labels[mask]==0).mean()*100),'restorative_weakest_pct':float((labels[mask]==2).mean()*100),'restorative_fractional_pct':float(frac[mask,2].mean()*100)})
 canonical_labels=mode.weakest_dimension
 for scope,mask in [('all',np.ones(len(mode),dtype=bool)),('megacity',mode.pop_2025.ge(1e7).to_numpy())]:
  ab.append({'construct':'canonical_stored_labels','scope':scope,'n':int(mask.sum()),'restorative_indicators':6,'absorptive_weakest_pct':float(canonical_labels[mask].eq('absorptive').mean()*100),'restorative_weakest_pct':float(canonical_labels[mask].eq('restorative').mean()*100),'restorative_fractional_pct':None})
 abpath=PAPER/'result4_restorative_boundary_20261112_211732/restorative_indicator_ablation_v29.csv';pd.DataFrame(ab).to_csv(abpath,index=False)
 summary=pd.DataFrame(ROWS);summary.to_csv(OUT/'external_validation_summary.csv',index=False)
 report={'status':'completed_with_scope_caveats','paid_calls':0,'canonical_cities':len(c),'facts':facts,'matching':MATCHES,'retrieval':retrieval,'ablation':ab,'input_sha256':INPUTS,'p_value_method':'scipy two-sided Pearson beta-distribution and Spearman asymptotic t approximation; not exact permutation p values; within-country residuals are clustered and these descriptive p values do not correct country clustering','limitations':['NTL/GDP measure development and activity, not observed recovery. Demeaning removes additive country means, not every national/income confounder.','WBES/WDI are national outcomes inherited by matched cities, not city-level outages. Observation years differ.','EIU local CSV is manually transcribed from a secondary source, labeled2024 in legacy file; edition provenance is not independently established. Numbeo is a perception/composite benchmark.','Retrieval cross-run comparisons are observational and confounded by other pipeline changes. Lexical markers do not verify factual truth.'],'metrics':ROWS}
 (OUT/'external_validation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n');print(json.dumps({'facts':facts,'retrieval':retrieval,'matches':MATCHES},ensure_ascii=False,default=str))
if __name__=='__main__':main()

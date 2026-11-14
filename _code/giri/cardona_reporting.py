"""Unmixed capacities and available-model disagreement for Cardona v29.

No calls or imputation. Every model profile needs all six indicators in all
three groups. Frozen R2 results and the council use a shared theoretical scale.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from trapezoid import compute_theoretical_giri, _ap_ratio


def compute_weakest_shares(strengths, atol=.011):
    """Tie-neutral per-city weights. Tolerance covers the 0.01 stored-score unit."""
    values=np.asarray(strengths,float)
    tied=np.isclose(values,values.min(axis=1,keepdims=True),rtol=0,atol=atol)
    return tied/tied.sum(axis=1,keepdims=True)


def compute_model_profiles(r2_path, group_map):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'llm'))
    from tier_to_score import TIER_TO_MIDPOINT
    d=pd.read_csv(r2_path,usecols=['city','model','indicator','tier'])
    if d.duplicated(['city','model','indicator']).any():raise ValueError('Duplicate R2 keys')
    if set(d.indicator)!=set(group_map):raise ValueError('R2 indicator contract changed')
    d['score']=d.tier.astype('string').str.strip().map(TIER_TO_MIDPOINT)
    d['capacity']=d.indicator.map(group_map)
    g=d.groupby(['city','model','capacity']).score.agg(['mean','count'])
    means=g['mean'].where(g['count'].eq(6)).unstack('capacity')
    counts=g['count'].unstack('capacity').add_prefix('n_valid_')
    return means.join(counts).reset_index()


def compute_cardona_table(full,master,run):
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'_pipelines/01_baseline_gciri'))
    from step_06_compute_f import ABS_6
    from step_08_compute_capacities import RESP_6,REC_6
    out=full.copy()
    out['f_deficit']=1-out.f_city
    out['absorptive_indicator_strength']=100*out.f_city
    out['absorptive_strength']=out.absorptive_indicator_strength
    out['response_strength']=100-out.cap_resp
    out['restorative_strength']=out.cap_rest
    risk=pd.read_csv(run/'step_07_r_ph_city.csv')[['city','r_ph_city','r_ph_national','h_ratio']]
    out=out.merge(risk.rename(columns={'r_ph_city':'risk_full_precision'}),on='city',validate='1:1')
    out['gciri_rn_only']=compute_theoretical_giri(out.f_deficit,out.cap_resp,out.cap_rest,out.r_ph_national)
    out['national_giri_null']=out.ucdb_id.map(master.set_index('ucdb_id').GIRI__RAW_nat)
    y=50*out.risk_full_precision*(1+out.f_deficit)
    q=y/np.tan(np.deg2rad(10+.7*out.cap_rest))
    out['restorative_reversal_zone']=(y>0)&(y*np.hypot(y,q)+y*y<2*out.cap_resp*q)
    ap=_ap_ratio(y,out.cap_resp,out.cap_rest)
    low,high=float(ap.min()),float(ap.max())
    out['gciri_city_minmax']=np.clip(100*(high-ap)/(high-low),0,100)
    group_map={i:k for k,inds in [('absorptive',ABS_6),('response',RESP_6),('restorative',REC_6)] for i in inds}
    profiles=compute_model_profiles(run/'step_04_r2.csv',group_map)
    profiles=profiles.merge(out[['city','risk_full_precision']],on='city',validate='m:1')
    valid=profiles[['absorptive','response','restorative']].notna().all(axis=1)
    profiles['complete_profile']=valid
    profiles.loc[valid,'gciri']=compute_theoretical_giri(1-profiles.loc[valid,'absorptive']/100,
        100-profiles.loc[valid,'response'],profiles.loc[valid,'restorative'],profiles.loc[valid,'risk_full_precision'])
    g=profiles.groupby('city').gciri
    for name,vals in {'gciri_model_mean':g.mean(),'gciri_model_sd':g.std(),
                      'gciri_model_p10':g.quantile(.1),'gciri_model_p90':g.quantile(.9),
                      'gciri_model_iqr':g.quantile(.75)-g.quantile(.25),'n_models_valid':g.count()}.items():
        out[name]=out.city.map(vals)
    if out.n_models_valid.lt(2).any():raise ValueError('Too few complete model profiles')
    fractions=compute_weakest_shares(out[['absorptive_strength','response_strength','restorative_strength']])
    for j,name in enumerate(['absorptive','response','restorative']):out[f'weakest_{name}_fraction']=fractions[:,j]
    (run/'analysis').mkdir(exist_ok=True)
    profiles.to_csv(run/'analysis/model_profiles_revised.csv',index=False)
    profiles.groupby('model').complete_profile.agg(['sum','count']).to_csv(run/'analysis/model_profile_coverage.csv')
    return out

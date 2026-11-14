"""Verify independently replayed core values and reattach frozen ancillary annotations.
This does not re-estimate ensemble diagnostics or city metadata. It checks each
core field before reproducing the archived full table with those frozen fields.
"""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DEFAULT='_pipelines/01_baseline_gciri/outputs/rerun'
CANON=ROOT/'_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112/analysis/full_gciri_with_meta.csv'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',default=DEFAULT);args=p.parse_args();run=ROOT/args.run
 a=pd.read_csv(run/'step_09_gciri.csv').set_index('city');f=pd.read_csv(CANON);b=f.set_index('city');assert a.index.is_unique and len(a)==len(b)==5862 and set(a.index)==set(b.index)
 cols=['cap_abs','cap_resp','cap_rest','r_ph_city','f_city','gciri'];delta={}
 for col in cols:
  x=a.loc[b.index,col].to_numpy();y=b[col].to_numpy();delta[col]=float(np.max(abs(x-y)));assert np.array_equal(x,y),(col,delta[col]);b[col]=x
 out=run/'analysis';out.mkdir(exist_ok=True);target=out/'full_gciri_with_meta.csv';b.reset_index()[f.columns].to_csv(target,index=False)
 got=pd.read_csv(target);pd.testing.assert_frame_equal(got,f)
 proof={'status':'PASS','cities':5862,'core_max_absolute_differences':delta,'all_columns_equal_after_csv_roundtrip':True,'ancillary_fields':'Released frozen metadata and ensemble diagnostics reattached, not independently re-estimated.','output':str(target.relative_to(ROOT))};(run/'replay_verification.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
if __name__=='__main__':main()

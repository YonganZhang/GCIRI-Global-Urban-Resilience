"""Embed the five current PNGs verbatim after the shared bilingual HTML build."""
from pathlib import Path
import re,base64,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[3]
def main():
 draft=ROOT/'_paper/gciri_full5862_spine_20260704/bilingual_draft';out=ROOT/'_outputs/paper2-bilingual-html';page=out/'index.html';text=page.read_text();paths=re.findall(r'^@fig (.*?) \|',(draft/'zh.md').read_text(),re.M);assert len(paths)==5
 uri=re.compile(r'src="data:image/(?:jpeg|png);base64,[^"]+"');assert len(uri.findall(text))==5
 records=[];i=iter(enumerate(paths,1))
 def replacement(match):
  n,path=next(i);src=ROOT/path;payload=src.read_bytes();dest=out/'assets'/f'figure-{n:02d}.png';shutil.copy2(src,dest);digest=hashlib.sha256(payload).hexdigest();records.append({'figure':n,'source':path,'source_sha256':digest,'embedded_png_sha256':digest,'asset_png_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()});return 'src="data:image/png;base64,'+base64.b64encode(payload).decode()+'"'
 text=uri.sub(replacement,text);page.write_text(text);actual=re.findall(r'data:image/png;base64,([^"]+)',text);assert len(actual)==5
 for data,record in zip(actual,records):assert hashlib.sha256(base64.b64decode(data)).hexdigest()==record['source_sha256']
 (out/'png_embedding_verification.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps({'embedded_pngs':len(records),'html_bytes':page.stat().st_size}))
if __name__=='__main__':main()

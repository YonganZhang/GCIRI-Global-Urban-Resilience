"""Embed the all current PNGs verbatim after the shared bilingual HTML build."""
from pathlib import Path
import re,base64,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[3]
def main():
 draft=ROOT/'_paper/gciri_full5862_spine_20260704/bilingual_draft';out=ROOT/'_outputs/paper2-bilingual-html';page=out/'index.html';text=page.read_text();paths=re.findall(r'^@fig (.*?) \|',(draft/'zh.md').read_text(),re.M);assert len(paths)==13
 uri=re.compile(r'src="data:image/(?:jpeg|png);base64,[^"]+"');assert len(uri.findall(text))==len(paths)
 records=[];i=iter(enumerate(paths,1))
 def replacement(match):
  n,path=next(i);src=ROOT/path;payload=src.read_bytes();dest=out/'assets'/f'figure-{n:02d}.png';shutil.copy2(src,dest);digest=hashlib.sha256(payload).hexdigest();records.append({'figure':n,'source':path,'source_sha256':digest,'embedded_png_sha256':digest,'asset_png_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()});return 'src="data:image/png;base64,'+base64.b64encode(payload).decode()+'"'
 text=uri.sub(replacement,text)
 # One bilingual table per scientific table, retaining language-view toggles.
 from bs4 import BeautifulSoup
 soup=BeautifulSoup(text,'html.parser')
 for n in range(1,5):
  pair=soup.find('section',id=f'ed-tbl{n}');tables=pair.find_all('table');assert len(tables)==2
  merged=soup.new_tag('table',attrs={'class':'sci-table'});head=soup.new_tag('thead');body=soup.new_tag('tbody');merged.extend([head,body])
  zr=tables[0].find_all('tr');er=tables[1].find_all('tr');assert len(zr)==len(er)
  for ri,(zrow,erow) in enumerate(zip(zr,er)):
   row=soup.new_tag('tr');zc=zrow.find_all(['th','td'],recursive=False);ec=erow.find_all(['th','td'],recursive=False);assert len(zc)==len(ec)
   for z,e in zip(zc,ec):
    cell=soup.new_tag('th' if ri==0 else 'td')
    if z.get_text().strip()==e.get_text().strip():
     div=soup.new_tag('div',attrs={'class':'shared-cell'})
     for child in list(e.contents):div.append(child.extract())
     cell.append(div);row.append(cell);continue
    for value,lang in [(z,'zh'),(e,'en')]:
     div=soup.new_tag('div',attrs={'class':lang,'lang':'zh-CN' if lang=='zh' else 'en'})
     for child in list(value.contents):div.append(child.extract())
     cell.append(div)
    row.append(cell)
   (head if ri==0 else body).append(row)
  pair.clear();wrap=soup.new_tag('div',attrs={'class':'tbl-wrap','style':'grid-column:1 / -1'});wrap.append(merged);pair.append(wrap)
 style=soup.new_tag('style');style.string='math[display=block]{display:block;max-width:100%;overflow-x:auto;overflow-y:hidden}.pair p{overflow-wrap:anywhere}.shared-table{min-width:0}.shared-cell{font-family:"Times New Roman",serif}.sci-table td,.sci-table th{text-align:left;vertical-align:top}.views label{cursor:pointer}#b:checked~.views label[for=b],#z:checked~.views label[for=z],#e:checked~.views label[for=e]{text-decoration:underline}' ;soup.head.append(style)
 text=str(soup);assert len(soup.find_all('table'))==4;page.write_text(text);actual=re.findall(r'data:image/png;base64,([^"]+)',text);assert len(actual)==len(paths)
 for data,record in zip(actual,records):assert hashlib.sha256(base64.b64decode(data)).hexdigest()==record['source_sha256']
 (out/'png_embedding_verification.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps({'embedded_pngs':len(records),'html_bytes':page.stat().st_size}))
if __name__=='__main__':main()

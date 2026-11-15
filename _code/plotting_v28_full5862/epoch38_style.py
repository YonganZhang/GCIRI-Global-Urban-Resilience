"""Read-only source-table restyling for the approved Extended Data package."""
from pathlib import Path
import json,hashlib
import matplotlib
from matplotlib import font_manager
from matplotlib.text import Text
from matplotlib.colors import to_hex
ROOT=Path(__file__).resolve().parents[2]
PALETTE={'coral':'#C4646C','sage':'#598C78','purple':'#7C6896','slate':'#4C7A99','amber':'#C8883E'}
def setup():
 for p in (Path.home()/'.local/share/fonts').rglob('*'):
  if p.suffix.lower()in['.ttf','.otf'] and 'times'in p.name.lower():font_manager.fontManager.addfont(str(p))
 matplotlib.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'custom','mathtext.rm':'Times New Roman','mathtext.it':'Times New Roman:italic','mathtext.bf':'Times New Roman:bold','pdf.fonttype':42,'font.size':7,'axes.labelsize':7,'xtick.labelsize':6,'ytick.labelsize':6,'text.color':'#000000','axes.labelcolor':'#000000','xtick.color':'#000000','ytick.color':'#000000','figure.facecolor':'white','axes.facecolor':'white'})
def save(fig,out,stem,panels,sources):
 setup()
 for t in fig.findobj(Text):
  t.set_fontfamily('Times New Roman')
  if t.get_fontsize()<5:t.set_fontsize(5)
  t.set_color('white' if to_hex(t.get_color()).lower()=='#ffffff' else '#000000')
  if len(t.get_text())!=1 or t.get_text()not in'abcdefgh':t.set_fontweight('normal')
  if t.get_bbox_patch():t.get_bbox_patch().set_edgecolor('none')
 for ext in ['png','pdf']:fig.savefig(out/f'{stem}.{ext}',dpi=300,facecolor='white',bbox_inches='tight')
 path=out/f'{stem}.source.json';m=json.loads(path.read_text()) if path.exists() else {}
 m.update({'country_label_geometry':getattr(fig,'_epoch38_label_audit',{}),'formats':['png','pdf'],'epoch38_palette':PALETTE,'font':'Times New Roman','dpi':300,'panels':panels,'read_only_source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (out/'source_data').glob('*.csv')}})
 path.write_text(json.dumps(m,indent=2)+'\n')

def country_labels(fig,ax,country,selected):
 import numpy as np
 from matplotlib.transforms import Bbox
 from matplotlib.text import Text
 from matplotlib.path import Path as MPath
 setup();fig.canvas.draw();ren=fig.canvas.get_renderer()
 points=ax.transData.transform(country[['official_giri','gciri_mean']].to_numpy());rad=(np.sqrt(10+3*np.sqrt(country.n_cities.clip(lower=1)))/2+1)*fig.dpi/72
 dots=[Bbox.from_bounds(q[0]-v,q[1]-v,2*v,2*v)for q,v in zip(points,rad)]
 obstacles=[t.get_window_extent(ren)for t in fig.findobj(Text)if t.get_visible()and t.get_text().strip()];leaders=[];placed=[]
 for row in selected.itertuples():
  target=ax.transData.transform([row.official_giri,row.gciri_mean]);ann=ax.annotate(row.iso3,(row.official_giri,row.gciri_mean),xytext=(8,6),textcoords='offset points',ha='center',va='center',fontsize=6.5,color='#000000',bbox={'fc':'white','ec':'none','alpha':.90,'pad':.3},arrowprops={'arrowstyle':'-','color':'#6E7781','lw':.55},zorder=9)
  candidates=sorted((np.hypot(x,y),x,y)for x in range(-42,43,4)for y in range(-34,35,4)if np.hypot(x,y)>=8)
  for _,dx,dy in candidates:
   ann.set_position((dx,dy));ann.update_positions(ren);ann.update_bbox_position_size(ren);bb=ann.get_bbox_patch().get_window_extent(ren).expanded(1.12,1.25)
   inner=ax.bbox.padded(-2*fig.dpi/72)
   if not inner.contains(*bb.min)or not inner.contains(*bb.max):continue
   if any(bb.overlaps(z)for z in obstacles+dots):continue
   center=np.array([(bb.x0+bb.x1)/2,(bb.y0+bb.y1)/2]);line=MPath([center,target])
   if any(line.intersects_bbox(z,filled=False)for z in obstacles):continue
   if any(MPath([a,b]).intersects_bbox(bb,filled=False)for a,b in leaders):continue
   from shapely.geometry import LineString
   if any(LineString([center,target]).crosses(LineString([a,b]))for a,b in leaders):continue
   obstacles.append(bb);leaders.append((center,target));placed.append({'country':row.iso3,'offset_pt':[dx,dy]});break
  else:raise AssertionError(('No clear country-label position',row.iso3))
 return {'placed':placed,'label_overlap_pairs':[],'label_marker_overlap_pairs':[],'leader_crossing_pairs':[]}

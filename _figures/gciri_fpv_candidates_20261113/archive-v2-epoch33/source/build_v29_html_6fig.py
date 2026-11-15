"""Rebuild the live bilingual v29 preview and retain exact original PNG bytes."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[3]
draft=root/'_paper/gciri_full5862_spine_20260704/bilingual_draft'
builder=Path('/mnt/data/yongan-admin-2/.ai-shared/skills/share-sci-write/scripts/build_bilingual_html.py')
subprocess.run([sys.executable,str(builder),'build',str(draft/'zh.md'),str(draft/'en.md'),'--base',str(root),'--out',str(root/'_outputs/paper2-bilingual-html'),'--title','全球城市韧性评估与格局'],check=True)
subprocess.run([sys.executable,str(Path(__file__).with_name('embed_html_png_6fig.py'))],check=True)

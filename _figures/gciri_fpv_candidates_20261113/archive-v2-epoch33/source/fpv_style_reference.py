"""Shared visual grammar for the v9 main figures (as v8) (v6 style + continuous map colour scales in OKLCh + inset frame colours)."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.colors import ListedColormap, to_rgb
import cartopy.crs as ccrs
import cartopy.feature as cfeature

PALETTE={'L1': '#305F85', 'L2': '#278C89', 'L3': '#C77431', 'access': '#1F6765', 'restriction': '#D16A60', 'caution': '#D9B362', 'unknown': '#78AEBB', 'lake': '#6BAED6', 'reservoir': '#FD8D3C', 'ink': '#000000', 'muted': '#000000', 'grid': '#D7E1E4', 'land': '#F0F3F3', 'ocean': '#FAFCFC'}
QUANT_COLORS=['#6BAED6', '#FED976', '#FEB24C', '#FD8D3C', '#E31A1C', '#800026']
QUANT_CMAP=ListedColormap(QUANT_COLORS, name="original_fig2_six_colors")
EXTENT=(-180.,180.,-60.,85.)

def configure_fonts():
    for p in (Path.home()/".local/share/fonts/msttcorefonts").glob("Times*.TTF"):
        fm.fontManager.addfont(str(p))
    font=fm.findfont(fm.FontProperties(family="Times New Roman"),fallback_to_default=False)
    plt.rcParams.update({
        "font.family":"serif","font.serif":["Times New Roman"],"font.size":8,
        "axes.labelsize":8,"xtick.labelsize":8,"ytick.labelsize":8,"legend.fontsize":8,
        "text.color":PALETTE["ink"],"axes.labelcolor":PALETTE["ink"],
        "xtick.color":PALETTE["ink"],"ytick.color":PALETTE["ink"],
        "mathtext.fontset":"stix","pdf.fonttype":42,"ps.fonttype":42,
        "svg.fonttype":"none","figure.facecolor":"white","axes.facecolor":"white",
        "legend.frameon":False,"axes.linewidth":.5})
    return font

def contrast_text(color):
    def lum(c):
        a=np.array(to_rgb(c))
        a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
        return float(a@[.2126,.7152,.0722])
    l=lum(color);ink=lum(PALETTE["ink"])
    return "white" if 1.05/(l+.05) >= (l+.05)/(ink+.05) else PALETTE["ink"]

def longitude_label(v):
    return "0°" if v==0 else f"{abs(v):g}°"+("W" if v<0 else "E")
def latitude_label(v):
    return "0°" if v==0 else f"{abs(v):g}°"+("S" if v<0 else "N")

def add_map(fig,box_mm,fig_size_mm=(183,190),fontsize=8,
            meridians=(-120,-60,0,60,120),
            parallels=(-60,-30,0,30,60,80),
            latitude_labels=(-60,-30,0,30,60,80), draw_features=True):
    w,h=fig_size_mm
    x,y,ww,hh=box_mm
    proj=ccrs.Robinson();pc=ccrs.PlateCarree()
    ax=fig.add_axes([x/w,y/h,ww/w,hh/h],projection=proj)
    xmax=abs(proj.transform_point(180,0,pc)[0])
    ymin=proj.transform_point(0,EXTENT[2],pc)[1]
    ymax=proj.transform_point(0,EXTENT[3],pc)[1]
    ax.set_xlim(-xmax,xmax);ax.set_ylim(ymin,ymax)
    ax.set_facecolor(PALETTE["ocean"])
    if draw_features: ax.add_feature(cfeature.LAND.with_scale("110m"),facecolor=PALETTE["land"],edgecolor="none",zorder=0)
    if draw_features: ax.add_feature(cfeature.COASTLINE.with_scale("110m"),edgecolor="#9BAAB1",linewidth=.28,zorder=1)
    if draw_features: ax.add_feature(cfeature.BORDERS.with_scale("110m"),edgecolor="#BCC7CC",linewidth=.18,zorder=1)
    ax.gridlines(crs=pc,xlocs=meridians,ylocs=parallels,color=PALETTE["grid"],
                 linewidth=.26,alpha=.9,zorder=0)
    ax.spines["geo"].set_linewidth(.6);ax.spines["geo"].set_edgecolor("#000000")
    ax.spines["geo"].set_edgecolor("#9BAAB1")
    for lon in meridians:
        px,py=proj.transform_point(lon,EXTENT[2],pc)
        ax.annotate("",xy=(px,py),xytext=(0,-2.5),textcoords="offset points",
                    arrowprops=dict(arrowstyle="-",lw=.45,color="#000000"),
                    annotation_clip=False,zorder=7)
        t=ax.annotate(longitude_label(lon),xy=(px,py),xytext=(0,-4.5),
                      textcoords="offset points",ha="center",va="top",
                      fontsize=fontsize,color=PALETTE["muted"],
                      annotation_clip=False,zorder=7)
        t.set_gid("longitude_label")
    for lat in latitude_labels:
        px,py=proj.transform_point(-180,lat,pc)
        ax.annotate("",xy=(px,py),xytext=(-2.5,0),textcoords="offset points",
                    arrowprops=dict(arrowstyle="-",lw=.45,color="#000000"),
                    annotation_clip=False,zorder=7)
        t=ax.annotate(latitude_label(lat),xy=(px,py),xytext=(-4,0),
                      textcoords="offset points",ha="right",va="center",
                      fontsize=fontsize,color=PALETTE["muted"],
                      annotation_clip=False,zorder=7)
        t.set_gid("latitude_label")
    ax._unified_map_audit={
        "projection":"Robinson","extent_degrees":list(EXTENT),
        "longitude_labels":[longitude_label(v) for v in meridians],
        "latitude_labels":[latitude_label(v) for v in latitude_labels],
        "no_data_removal":"View extent only; plot datasets unchanged."}
    return ax

# Constraint fills sample the author's six-colour quantitative ramp in
# constraint order. This is a categorical assignment, not a loss magnitude scale.
ENV_ORDER = ['climate_ice', 'conservation', 'observed_dryup', 'unknown_dryup', 'water_level', 'ecological_area']
TECH_ORDER = ['depth', 'wind_structural', 'road', 'grid', 'population', 'cost', 'development_area', 'wind_downtime']

def sample_quant_ramp(count):
    from matplotlib.colors import to_hex
    anchors=np.array([to_rgb(c) for c in QUANT_COLORS])
    x=np.linspace(0.,1.,len(anchors));q=np.linspace(0.,1.,count)
    channels=np.column_stack([np.interp(q,x,anchors[:,k]) for k in range(3)])
    return [to_hex(rgb).upper() for rgb in channels]

ENV_COLORS=dict(zip(ENV_ORDER,QUANT_COLORS))
ENV_COLORS.update({'pass':PALETTE['grid'],'L2':PALETTE['L2']})
TECH_RAMP=sample_quant_ramp(8)  # kept for the access-state colours of carried-over supplementary figures
# v6: colours by visual importance, not constraint order. The three largest Fig3a map classes
# (population 32.1%, road 31.8%, grid 26.8% of failing L2) take the palette extremes and the yellow;
# grid uses the lightest yellow and gets a dark same-hue edge on the map. Development area and
# wind downtime have no map class and use darker same-hue variants (#2F7DAB as in Fig4; #8E5201 of #FEB24C).
TECH_COLORS={'road':'#6BAED6','population':'#E31A1C','grid':'#FED976','cost':'#800026',
             'depth':'#FD8D3C','wind_structural':'#FEB24C','development_area':'#2F7DAB','wind_downtime':'#8E5201'}
TECH_MAP_EDGE={'grid':'#9A7B00'}   # darker same-hue edge for the light-yellow map dots
PASS_GREY='#B5BBBE'  # slightly darker neutral than v5 #D7E1E4 so passed dots show on the light land
TECH_COLORS.update({'L3':PALETTE['L3'],'joint':PALETTE['access']})
ACCESS_STATE_COLORS=[TECH_RAMP[i] for i in [0,3,7]]
ACCESS_STATE_NAMES=['No access pass','Upper-only access L3','Lower-bound access L3']

def relative_luminance(color):
    a=np.asarray(to_rgb(color))
    a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    return float(a@[.2126,.7152,.0722])

def contrast_ratio(first,second):
    a,b=sorted([relative_luminance(first),relative_luminance(second)])
    return (b+.05)/(a+.05)

def is_light_fill(color):
    return contrast_ratio(color,'white')<3.0

def readable_stroke(color):
    """A darker outline for light categorical fills; the fill itself is unchanged."""
    from matplotlib.colors import to_hex
    if not is_light_fill(color):return color
    base=np.asarray(to_rgb(color));ink=np.asarray(to_rgb(PALETTE['ink']))
    for strength in np.linspace(.05,.85,17):
        edge=to_hex(base*(1-strength)+ink*strength).upper()
        if contrast_ratio(edge,'white')>=3.1:return edge
    return PALETTE['ink']

def palette_audit():
    import ast,hashlib
    root=next(q for q in Path(__file__).resolve().parents if (q/'src/analysis').is_dir())
    source=root/'paper/figures/v2026-10-29_socioecon/src/unified_style.py'
    values={}
    for node in ast.parse(source.read_text()).body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name) and target.id in ['PALETTE','QUANT_COLORS']:
                    values[target.id]=ast.literal_eval(node.value)
    assert PALETTE==values['PALETTE'] and QUANT_COLORS==values['QUANT_COLORS']
    assert [ENV_COLORS[k] for k in ENV_ORDER]==QUANT_COLORS
    expected=['#6BAED6','#D4CD91','#FEC864','#FEAD4A','#FD923E','#EE4B2A','#C7131F','#800026']
    assert TECH_RAMP==expected and len(set(TECH_RAMP))==8
    assert len(set(TECH_COLORS[k] for k in TECH_ORDER))==8
    assert {TECH_COLORS[k] for k in TECH_ORDER[:6]}==set(QUANT_COLORS)
    assert ENV_COLORS['L2']==PALETTE['L2'] and TECH_COLORS['L3']==PALETTE['L3']
    luminance={c:{'white_background_contrast':contrast_ratio(c,'white'),
                  'ink_text_on_fill_contrast':contrast_ratio(PALETTE['ink'],c),
                  'outline':readable_stroke(c),
                  'outline_white_contrast':contrast_ratio(readable_stroke(c),'white')}
               for c in dict.fromkeys(QUANT_COLORS+TECH_RAMP+list(TECH_COLORS.values()))}
    for c,rec in luminance.items():
        if is_light_fill(c):assert rec['outline_white_contrast']>=3.0
    return {'authoritative_source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
      'palette_matches_source':True,'PALETTE':PALETTE,'QUANT_COLORS':QUANT_COLORS,
      'environment':ENV_COLORS,'technical_economic':TECH_COLORS,
      'derivation':'v6: six map classes take the six fixed-palette colours by visual importance; development area #2F7DAB and wind downtime #8E5201 are darker same-hue variants.',
      'assignment_meaning':'Categorical; largest map classes get the most different colours (blue, red, yellow).',
      'endpoint_colours_unchanged':True,
      'access_state_colours':dict(zip(ACCESS_STATE_NAMES,ACCESS_STATE_COLORS)),
      'access_map_semantics':'Three composite site/access pass states are retained; these states do not represent individual constraints.',
      'contrast':luminance,
      'readability':'Exact ramp fills; light map markers and comparison marks have darkened outlines. Flow ribbons have no outline or minimum width.'}


def text_color(color, target=4.5):
    """Same-hue darkening for text and leader lines on white.

    Keeps hue and saturation (HLS) and lowers lightness only until the WCAG
    contrast against white reaches `target` (4.5:1, normal text). Colours that
    already pass are returned unchanged."""
    import colorsys
    from matplotlib.colors import to_hex
    if contrast_ratio(color,'white')>=target:return to_hex(color).upper()
    h,l,s=colorsys.rgb_to_hls(*to_rgb(color))
    for light in np.linspace(l,0.,400):
        c=to_hex(np.clip(colorsys.hls_to_rgb(h,light,s),0,1)).upper()
        if contrast_ratio(c,'white')>=target:return c
    return PALETTE['ink']

def text_color_audit():
    out={}
    for k,c in list(ENV_COLORS.items())+list(TECH_COLORS.items()):
        import colorsys
        t=text_color(c)
        out[k]={'fill':c,'text':t,'text_white_contrast':contrast_ratio(t,'white'),
                'hue_fill':colorsys.rgb_to_hls(*to_rgb(c))[0],'hue_text':colorsys.rgb_to_hls(*to_rgb(t))[0]}
        assert out[k]['text_white_contrast']>=4.5 and abs(out[k]['hue_fill']-out[k]['hue_text'])<0.01
    return out


# ---------------------------------------------------------------------------
# v8: continuous map colour scales.
# Each fixed-palette anchor is pinned at the LOWER boundary of the bin it used to
# fill; the last bin keeps the last anchor.  v8 interpolates between anchors in
# OKLCh (perceptual lightness, chroma and hue; shortest hue arc) instead of sRGB, so
# the blue->yellow segment passes through saturated cyan-green tones rather than a
# dull grey-green.  A piecewise-linear FuncNorm maps the nonlinear boundaries to equal
# spacing (equally spaced ticks).  `below` adds a separate segment with a hard step
# at bounds[k] (sign change in Fig5b).
# ---------------------------------------------------------------------------
from matplotlib.colors import ListedColormap as _LCM, FuncNorm, to_hex as _to_hex

_M1=np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]])
_M2=np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]])

def _lin(c):
    c=np.asarray(c,float);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def _gam(c):
    c=np.asarray(c,float);return np.where(c<=.0031308,12.92*c,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def srgb_to_oklab(rgb):
    lms=_lin(rgb)@_M1.T;return np.cbrt(lms)@_M2.T
def oklab_to_srgb(lab):
    lms=(np.asarray(lab)@np.linalg.inv(_M2).T)**3;return _gam(lms@np.linalg.inv(_M1).T)
def oklch(c):
    L,a,b=srgb_to_oklab(to_rgb(c));return np.array([L,np.hypot(a,b),np.degrees(np.arctan2(b,a))%360])

def interp_oklch(c0,c1,t):
    """OKLCh interpolation along the shortest hue arc; returns sRGB rows (clipped to gamut)."""
    p,q=oklch(c0),oklch(c1);t=np.atleast_1d(t)[:,None]
    dh=((q[2]-p[2]+180)%360)-180
    L=p[0]+(q[0]-p[0])*t[:,0];C=p[1]+(q[1]-p[1])*t[:,0];h=np.radians(p[2]+dh*t[:,0])
    rgb=oklab_to_srgb(np.c_[L,C*np.cos(h),C*np.sin(h)])
    return np.clip(rgb,0,1)

def piecewise_norm(bounds):
    b=np.asarray(bounds,float)
    assert np.all(np.diff(b)>0)
    pos=np.linspace(0.,1.,len(b))
    # masked (no-data) values must stay masked: map them to NaN, which FuncNorm masks again.
    fwd=lambda v: np.interp(np.ma.filled(np.ma.asarray(v,dtype=float),np.nan),b,pos)
    inv=lambda u: np.interp(np.ma.filled(np.ma.asarray(u,dtype=float),np.nan),pos,b)
    return FuncNorm((fwd,inv),vmin=b[0],vmax=b[-1],clip=True)


def continuous_scale(bounds, anchors=None, below=None, name='v8_continuous', space='oklch', n=2048):
    """Colormap + norm. anchors[i] pinned at bounds[i]; last bin(s) uniform.
    below=(k, colours): first k bins form their own segment (colours pinned at bounds[0..k]) with a hard
    step at bounds[k]; the regular anchors start at bounds[k]. space: 'oklch' (v8) or 'srgb' (v7, for comparison).
    Returns (cmap, norm, stops) where stops lists (position, value, left colour, right colour)."""
    b=list(map(float,bounds));nb=len(b)-1
    anchors=list(QUANT_COLORS if anchors is None else anchors)
    pos=np.linspace(0.,1.,nb+1)
    segs=[]  # (p0,p1,c0,c1)
    start=0
    if below is not None:
        k,cols=below;assert len(cols)==k+1
        for i in range(k):segs.append((pos[i],pos[i+1],cols[i],cols[i+1]))
        start=k
    for j in range(len(anchors)-1):
        i=start+j
        if i>=nb:break
        segs.append((pos[i],pos[i+1],anchors[j],anchors[j+1]))
    last_i=start+len(anchors)-1
    if last_i<nb:segs.append((pos[last_i],1.,anchors[-1],anchors[-1]))
    x=(np.arange(n)+.5)/n
    rgb=np.zeros((n,3))
    for p0,p1,c0,c1 in segs:
        m=(x>=p0)&(x<p1+1e-12)
        t=(x[m]-p0)/(p1-p0)
        if space=='oklch':rgb[m]=interp_oklch(c0,c1,t)
        else:
            A=np.array(to_rgb(c0));B=np.array(to_rgb(c1));rgb[m]=A*(1-t[:,None])+B*t[:,None]
    cmap=_LCM(rgb,name=name)
    cmap.set_bad((0,0,0,0))
    stops=[{'position':float(p0),'value':float(np.interp(p0,pos,b)),'colour_from':c0,'position_end':float(p1),'colour_to':c1} for p0,p1,c0,c1 in segs]
    cmap._v8_segments=segs
    return cmap,piecewise_norm(b),stops


def cielab_chroma_profile(cmap):
    """Min CIELAB chroma per segment vs the lower of its two anchors (greyness check)."""
    from skimage.color import rgb2lab
    out=[]
    for p0,p1,c0,c1 in cmap._v8_segments:
        xs=np.linspace(p0,p1,80,endpoint=False)+(p1-p0)/160
        lab=rgb2lab(cmap(xs)[:,:3].reshape(1,-1,3))[0]
        ch=np.hypot(lab[:,1],lab[:,2])
        ends=[float(np.hypot(*rgb2lab(np.array(to_rgb(c)).reshape(1,1,3))[0,0,1:])) for c in (c0,c1)]
        out.append({'from':c0,'to':c1,'min_chroma':float(ch.min()),'anchor_chroma':ends,
                    'min_over_lower_anchor':float(ch.min()/min(ends)) if min(ends)>0 else None})
    return out


def smooth_colorbar(fig,cax,cmap,norm,bounds,labels=None,label=None,fontsize=8):
    """Gradient colour bar with ticks at the (equally spaced) bin boundaries."""
    import matplotlib.pyplot as _plt
    sm=_plt.cm.ScalarMappable(norm=norm,cmap=cmap)
    cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=list(bounds))
    cb.set_ticklabels(labels if labels is not None else [f'{v:g}'.replace('-','−') for v in bounds])
    cb.ax.tick_params(labelsize=fontsize,length=2.5,width=.4,pad=2)
    cb.outline.set_linewidth(.55);cb.outline.set_edgecolor('#000000');cb.ax.tick_params(colors='#000000',width=.55)
    if label:cb.set_label(label,fontsize=fontsize,labelpad=3)
    return cb


def colorbar_smoothness(cmap,n=512):
    """Max per-step RGB change along the bar (continuity check) and number of hard steps."""
    rgb=cmap(np.linspace(0,1,n))[:,:3]
    d=np.abs(np.diff(rgb,axis=0)).max(axis=1)
    return {'max_step':float(d.max()),'steps_over_0.05':int((d>.05).sum())}


def blend_colors_v8(first, second, fraction):
    """Linear sRGB blend (used for light tints of the level colours)."""
    from matplotlib.colors import to_hex
    a=np.array(to_rgb(first));b=np.array(to_rgb(second))
    return to_hex(a*(1-fraction)+b*fraction).upper()


# v8 inset frame colours: dark tones outside the data palette, pairwise CIEDE2000 >= 20
# and >= 20 from every map data colour (checked in build_delivery_v8).
FRAME_COLOURS = {'charcoal': '#262626', 'deep_purple': '#5A2D82', 'dark_green': '#2E5E1E', 'dark_brown': '#6E3B15', 'dark_teal': '#00504C',
                 'mauve_grey': '#99738A', 'warm_grey': '#73736B'}  # v9: sixth/seventh frame tones (mid neutrals)
# Region -> frame colour, kept the same across figures where a region recurs.
REGION_FRAME = {'europe': FRAME_COLOURS['dark_green'], 'north_america': FRAME_COLOURS['deep_purple'],
                'central_america': FRAME_COLOURS['deep_purple'], 'east_asia': FRAME_COLOURS['dark_brown'],
                'southeast_asia': FRAME_COLOURS['dark_brown'], 'japan': FRAME_COLOURS['charcoal'],
                'south_asia': FRAME_COLOURS['dark_teal'], 'west_africa': FRAME_COLOURS['charcoal'],
                'south_america': FRAME_COLOURS['charcoal']}
NOT_APPLICABLE_V8 = '#D4D4D4'  # neutral grey; CIEDE2000 >= 20 from every colour of the v8 gradient (v7: #CBD4D9, 18.4)
REGION_FRAME['west_asia'] = FRAME_COLOURS['charcoal']
REGION_FRAME['western_north_america'] = FRAME_COLOURS['mauve_grey']
REGION_FRAME['australia'] = FRAME_COLOURS['warm_grey']
REGION_FRAME['southern_africa'] = FRAME_COLOURS['dark_teal']
REGION_FRAME['west_africa'] = FRAME_COLOURS['mauve_grey']
REGION_FRAME['japan'] = FRAME_COLOURS['mauve_grey']   # v9: frees charcoal for southern South America in Fig1


# ===========================================================================
# v16 muted palette (author, 2026-11-03): old Fig4/Fig5 read too saturated.
# Every v16 colour is derived in CIELAB LCh from its v15 source colour:
#   chroma x MUTE_CHROMA (about -35 %), lightness + MUTE_DL (slightly lighter), hue unchanged.
# Large-area fills (country maps) and categorical constraint colours both use these muted versions.
# Fig1 keeps its v15 colours (author's reference look).
# ===========================================================================
MUTE_CHROMA = 0.65
MUTE_DL = 3.0      # CIELAB L* units


def _lab(c):
    from skimage.color import rgb2lab
    return rgb2lab(np.asarray(to_rgb(c), float).reshape(1, 1, 3))[0, 0]


def _from_lab(lab):
    from skimage.color import lab2rgb
    from matplotlib.colors import to_hex
    rgb = lab2rgb(np.asarray(lab, float).reshape(1, 1, 3))[0, 0]
    return to_hex(np.clip(rgb, 0, 1)).upper()


def mute(c, chroma=MUTE_CHROMA, dl=MUTE_DL):
    """Muted version of a colour: CIELAB LCh chroma scaled, lightness raised, hue kept."""
    L, a, b = _lab(c)
    return _from_lab([min(L + dl, 98.), a * chroma, b * chroma])


def lch(c):
    L, a, b = _lab(c)
    return float(L), float(np.hypot(a, b)), float(np.degrees(np.arctan2(b, a)) % 360)


def delta_e(c1, c2):
    from skimage.color import deltaE_ciede2000
    return float(deltaE_ciede2000(_lab(c1), _lab(c2)))


# v16 source (full-chroma) categorical colours for the merged Fig2. Environmental constraints take a cool
# family (blues, purples, slate), techno-economic constraints a warm family (yellows, oranges, reds, browns),
# so the two stages separate by hue in the continuous flow and the continental bars.
ENV16_SOURCE = {'climate_ice': '#7FB3D9', 'conservation': '#2A7BC8', 'ecological_area': '#C7C3E0',
                'water_level': '#4A2A85', 'observed_dryup': '#9B86C9', 'unknown_dryup': '#8A9A7B'}
TECH16_SOURCE = {'road': '#FCA94F', 'grid': '#FEE391', 'population': '#D7301F', 'depth': '#F48C8C',
                 'development_area': '#8B1A1A', 'cost': '#E05A8C', 'wind_structural': '#6B3A10', 'wind_downtime': '#9A8F86'}
ENV16 = {k: mute(v) for k, v in ENV16_SOURCE.items()}
TECH16 = {k: mute(v) for k, v in TECH16_SOURCE.items()}
LEVEL16 = {k: mute(PALETTE[k]) for k in ('L1', 'L2', 'L3')}
RETAINED16 = '#E6E9EA'        # very light neutral for water bodies that meet every mapped constraint
QUANT_MUTED = [mute(c) for c in QUANT_COLORS]
LAKE16, RESERVOIR16 = mute(PALETTE['lake']), mute(PALETTE['reservoir'])
NEUTRAL16 = '#F3F1EC'         # diverging-scale midpoint (warm-neutral, near the land tone)
NO_DATA16 = '#D9DCDD'

# Constraint labels in "condition not met" wording (v16, author request: describe the failed condition,
# not the factor). Ecological area, development area and wind downtime are area/yield reductions, not
# pass/fail conditions, so they are named as reductions.
ENV16_LABEL = {'climate_ice': 'Ice cover > 6 months', 'conservation': 'Strictly protected',
               'ecological_area': 'Ecological set-aside', 'water_level': 'Too small at low water',
               'observed_dryup': 'Dries up (observed)', 'unknown_dryup': 'Persistence unconfirmed'}
TECH16_LABEL = {'road': 'Far from roads', 'grid': 'Far from grid', 'population': 'Far from population centres',
                'depth': 'Water too deep (> 50 m)', 'development_area': 'Development set-aside',
                'cost': 'Cost above 100 USD MWh$^{-1}$', 'wind_structural': 'Gusts above 58 m s$^{-1}$',
                'wind_downtime': 'Wind downtime'}


def diverging_lake_reservoir(n=512):
    """Lake share 0 -> 100 %: reservoir orange -> neutral -> lake blue, interpolated in CIELAB between the
    muted endpoints, with a darker muted end at each side so that lightness falls monotonically away from
    the neutral midpoint."""
    from matplotlib.colors import ListedColormap
    # 2026-11-05: softer ends (author: Fig3 looked heavier than Fig1/2); hues unchanged
    # 2026-11-05c: same temperature-like feel as the Fig1 maps (red - orange - pale yellow - light blue - blue),
    # reservoir side warm, lake side cool
    res_dark = mute('#E31A1C', .7, 6); lake_dark = mute('#2C7FB8', .75, 6)
    stops = [(0., res_dark), (.25, mute('#FD8D3C', .75, 6)), (.5, blend_colors_v8(mute('#FED976'), '#FFFFFF', .45)),
             (.75, mute('#6BAED6', .8, 6)), (1., lake_dark)]
    x = np.linspace(0, 1, n); labs = np.array([_lab(c) for _, c in stops]); pos = [p for p, _ in stops]
    lab = np.column_stack([np.interp(x, pos, labs[:, k]) for k in range(3)])
    from skimage.color import lab2rgb
    rgb = np.clip(lab2rgb(lab.reshape(1, -1, 3))[0], 0, 1)
    cm = ListedColormap(rgb, name='lake_reservoir_muted'); cm.set_bad((0, 0, 0, 0))
    cm._v16_stops = stops
    return cm


def muted_audit():
    """Checks: hue kept, chroma reduced, lightness raised; categorical pairs distinguishable (CIEDE2000)."""
    out = {'rule': f'CIELAB LCh: chroma x {MUTE_CHROMA}, L* + {MUTE_DL}, hue unchanged', 'pairs': {}}
    src = {**{'env:' + k: v for k, v in ENV16_SOURCE.items()}, **{'tech:' + k: v for k, v in TECH16_SOURCE.items()},
           **{'level:' + k: PALETTE[k] for k in ('L1', 'L2', 'L3')}, 'lake': PALETTE['lake'], 'reservoir': PALETTE['reservoir'],
           **{f'quant:{i}': c for i, c in enumerate(QUANT_COLORS)}}
    rows = {}
    for k, c in src.items():
        m = mute(c); a, b = lch(c), lch(m)
        dh = abs(((a[2] - b[2]) + 180) % 360 - 180)
        assert b[1] <= a[1] * (MUTE_CHROMA + .02) + .5 and b[0] >= a[0] - .5, (k, a, b)
        assert dh < 3. or a[1] < 10, (k, dh)   # near-neutral colours: hue is ill-defined
        rows[k] = {'v15': to_hex_up(c), 'v16_muted': m, 'L_C_h_v15': [round(v, 1) for v in a], 'L_C_h_v16': [round(v, 1) for v in b]}
    out['colours'] = rows
    cats = {**{'env:' + k: v for k, v in ENV16.items()}, **{'tech:' + k: v for k, v in TECH16.items()},
            **{'level:' + k: v for k, v in LEVEL16.items()}, 'retained': RETAINED16}
    import itertools
    de = sorted((delta_e(a, b), ka, kb) for (ka, a), (kb, b) in itertools.combinations(cats.items(), 2))
    out['categorical_min_pairs'] = [{'deltaE2000': round(d, 1), 'a': a, 'b': b} for d, a, b in de[:8]]
    # mapped categories of one map must stay clearly separable from each other and from the retained grey
    for stage, keys in (('env', ['climate_ice', 'conservation', 'water_level', 'observed_dryup', 'unknown_dryup']),
                        ('tech', ['road', 'grid', 'population', 'depth', 'cost', 'wind_structural'])):
        pal = ENV16 if stage == 'env' else TECH16
        cols = [pal[k] for k in keys] + [RETAINED16]
        m = min(delta_e(a, b) for a, b in itertools.combinations(cols, 2))
        out['pairs'][f'{stage}_map_min_deltaE2000'] = round(m, 1)
        assert m >= 12, (stage, m)
    allcat = list(ENV16.values()) + list(TECH16.values())
    out['pairs']['all_constraints_min_deltaE2000'] = round(min(delta_e(a, b) for a, b in itertools.combinations(allcat, 2)), 1)
    cm = diverging_lake_reservoir()
    from skimage.color import rgb2lab
    L = rgb2lab(cm(np.linspace(0, 1, 101))[:, :3].reshape(1, -1, 3))[0][:, 0]
    out['diverging_lightness_monotone_each_side'] = bool(np.all(np.diff(L[:51]) >= -1e-6) and np.all(np.diff(L[50:]) <= 1e-6))
    assert out['diverging_lightness_monotone_each_side']
    out['diverging_stops'] = [(p, c) for p, c in cm._v16_stops]
    return out


def to_hex_up(c):
    from matplotlib.colors import to_hex
    return to_hex(c).upper()


# v16 scenario colours (muted, four reserved; figures draw only the scenarios present in the data)
SCEN16 = {'ssp126': '#4C7A99', 'ssp245': '#6E9168', 'ssp370': '#B98A3E', 'ssp585': '#A6503F'}
SCEN16_LABEL = {'ssp126': 'SSP1-2.6', 'ssp245': 'SSP2-4.5', 'ssp370': 'SSP3-7.0', 'ssp585': 'SSP5-8.5'}
MODEL16_MARKER = {'MPI-ESM1-2-LR': 'o', 'MRI-ESM2-0': '^', 'UKESM1-0-LL': 's'}
MODEL16_SHORT = {'MPI-ESM1-2-LR': 'MPI', 'MRI-ESM2-0': 'MRI', 'UKESM1-0-LL': 'UKESM'}
# four sources of future L3 change (muted, distinct from the scenario colours)
SOURCE16 = {'sunlight_temperature_twh': ('Sunlight and temperature', '#7FA3BD'), 'ice_twh': ('Shorter ice cover', '#E6D3A1'),
            'cost_twh': ('Lower investment and financing cost', '#CF9A6E'), 'population_twh': ('Population redistribution', '#7B5A55')}
# access bottleneck in ledger order road -> grid -> population (same family as the techno-economic TECH16 colours)
ACCESS16 = {'road': TECH16['road'], 'grid': TECH16['grid'], 'population': TECH16['population']}
ACCESS16_LABEL = {'road': 'Far from roads', 'grid': 'Far from grid', 'population': 'Far from population centres'}
# v16b (author): large stacked blocks lighter. Population (the largest block in Fig5a) one more muted step
# (chroma x 0.72, L* + 7, same hue as Fig2); road and grid keep the Fig2 fills (a lighter road would merge
# with grid, CIEDE2000 10.9). Lines use the readable same-hue tone with chroma x 0.72 (white contrast >= 3).
ACCESS16_FILL = {'road': TECH16['road'], 'grid': TECH16['grid'], 'population': mute(TECH16['population'], .72, 7)}
ACCESS16_LINE = {k: mute(text_color(TECH16[k], 3.0), .72, 0) for k in ('road', 'grid', 'population')}


# 2026-11-05 (author: Fig4/5 lacked contrast). Fig2 identities kept (roads orange, power grid yellow, towns red, economic
# potential = Fig1 L3 orange), but separated by lightness: dark L3 brown, mid orange roads, pale yellow grid, deep red towns.
ACCESS16_CONTRAST = {'road': mute('#EE8A3C', .85, 0), 'grid': mute('#FCE38A', .8, 3), 'population': mute('#C0392B', .8, 0)}
ACCESS16_EDGE = {'road': '#B86A2C', 'grid': '#B89A4A', 'population': '#8E2A20'}
BUILT16 = mute('#3A9E5F', .85, 2)   # what can be built: green ('go'); author disliked the dark brown (2026-11-05)
# ordinal distance classes, temperature-like: near (easy) blue -> far (hard) red
DIST16 = [mute('#2C7BB6', .8, 4), mute('#ABD9E9', .8, 0), mute('#FDAE61', .8, 0), mute('#D7191C', .8, 0)]

# 2026-11-05b (author: use clearly different hues, as in Fig1/2, not three shades of orange):
ACCESS16_HUE = {'road': mute('#E6873A', .85, 0), 'grid': mute('#2F7FC1', .8, 4), 'population': mute('#7A4FA3', .8, 6)}
ACCESS16_HUE_EDGE = {'road': '#A85E22', 'grid': '#1F5A8C', 'population': '#55357A'}
INFRA16 = {'frozen': '#A3ADB3', 'bau': mute('#2F7FC1', .85, 4), 'x2': mute('#6A3D9A', .9, 2)}   # grey / blue / purple

# 2026-11-05d (author: Fig5 colours too saturated): same hues, lower chroma
ACCESS16_HUE = {k: mute(v, .78, 4) for k, v in ACCESS16_HUE.items()}
INFRA16 = {k: (v if k == 'frozen' else mute(v, .8, 3)) for k, v in INFRA16.items()}
BUILT16 = mute(BUILT16, .78, 4)
DIST16 = [mute(c, .78, 4) for c in DIST16]

# 2026-11-05e (author: identity colours across the paper). Fig2 candidate with roads/power grid/towns in the Fig4/5 hues
# (ACCESS16_HUE: orange/blue/purple). The environmental stage then leaves the blue-purple family so it does not collide with
# grid blue and towns purple: ice light cyan, protection green, low water dark teal, dry-up olive, set-aside pale green,
# persistence unconfirmed grey (all pairs CIEDE2000 >= 13 against the techno-economic colours, L2 teal and the retained grey).
ENV16_UNIFIED = {k: mute(v, .9, 2) for k, v in {'climate_ice': '#7DC0D8', 'conservation': '#5A9C50', 'ecological_area': '#CFE3BC',
                                                 'water_level': '#24555E', 'observed_dryup': '#9DB84E', 'unknown_dryup': '#9AA3A8'}.items()}

# ===========================================================================
# 2026-11-12 Unified SCI Rose-Crimson, Dusty Blush & Cool Slate-Blue Palette
# (Official default across all SCI / Sub-journal / Conference figures; zero bright orange)
# ===========================================================================
PALETTE_SCI_ROSE_SLATE_10 = [
    '#162830',  # 1. Deep Ink-Navy (L4 / built baseline / dark ink anchor)
    '#4C7A99',  # 2. Deep Slate-Blue (L1 / SSP1-2.6 / primary cool anchor)
    '#5882A6',  # 3. Cool Slate-Blue (natural lakes / baseline model / <=20 km near-access / grid)
    '#A4BED1',  # 4. Soft Ice-Blue (map cool transition / 0.1x frozen pace / ice filter)
    '#5E9680',  # 5. Calm Sage-Jade (L3 buildable today / cost reduction / SSP2-4.5)
    '#8E7CA6',  # 6. Soft Dusty Plum (towns / climate & ice / 2x pace / auxiliary factor)
    '#FFF0C4',  # 7. Warm Ivory-Cream (map neutral midpoint / sweet-spot background tint)
    '#E8B8AE',  # 8. Light Blush-Pink (map warm transition / secondary locked ribbon)
    '#D67E7D',  # 9. Dusty Rose-Pink (L2.5 locked body / >20 km locked gap / road / SSP3-7.0)
    '#B8525A',  # 10. SCI Muted Crimson-Rose (our method / reservoirs / L2.5 edge / SSP5-8.5 / 10x pace)
]

PALETTE_SCI_ROSE_SLATE_4 = ['#5882A6', '#5E9680', '#D67E7D', '#B8525A']

MAP_ANCHORS_ROSE_SLATE_6 = ['#6A90B0', '#A4BED1', '#FFF0C4', '#F4C8AE', '#D67E7D', '#B8525A']

SCI_ROSE_SLATE_SCHEMES = {
    'scheme_1_dual_contrast': {
        'cool_primary': '#5882A6',   # Cool Slate-Blue (Natural lakes / Baseline)
        'cool_light': '#8CAEC8',     # Soft Ice-Blue (Secondary cool branch)
        'warm_primary': '#B8525A',   # SCI Muted Crimson-Rose (Reservoirs / Our method)
        'warm_light': '#E2A39B',     # Soft Blush-Rose (Secondary warm branch / CI band)
        'neutral_locked': '#C8D1D7', # Cool Grey (Background / Locked limit)
    },
    'scheme_2_tier_ladder': {
        'tier1_built_ink': '#162830',     # Deep Ink-Navy (L4 built today)
        'tier2_ready_sage': '#629078',    # Calm Sage-Jade (L3 buildable today)
        'tier3_near_slate': '#7B9AB6',    # Cool Slate-Blue (<=20 km near-access)
        'tier4_core_blush': '#DE9698',    # Dusty Rose-Pink fill (L2.5 / >20 km core bottleneck)
        'tier4_core_crimson': '#A6424C',  # Deep Plum-Rose edge/hatch
        'tier5_limit_grey': '#C8D1D7',    # Cool Grey (Water depth or cost limit)
    },
    'scheme_3_trajectories': {
        'four_scenarios': ['#4C7A99', '#629078', '#CC787D', '#A43E4C'],
        'five_rates': ['#95A7B5', '#5882A6', '#7C6896', '#D0747B', '#A43A48'],
    },
    'scheme_4_factor_breakdown': {
        'factor1_grid_slate': '#6B8FB2',  # Cool Slate-Blue
        'factor2_road_rose': '#D47A80',   # Dusty Rose-Pink (focus factor; dark edge #A8424D)
        'factor3_cost_sage': '#5E9680',   # Calm Sage-Jade
        'factor4_aux_plum': '#9580A8',    # Soft Dusty Plum
    },
    'scheme_5_temperature_map': {
        'anchors_6': ['#6A90B0', '#A4BED1', '#FFF0C4', '#F4C8AE', '#D67E7D', '#B8525A'],
    },
}


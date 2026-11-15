"""v16 zoom insets: every source box side, inset frame side and connector is drawn as its own figure-level
vector line with one shared width and dash pattern, rescaled per segment so that each segment starts and ends
on a dash (no solid-looking corners or half-dash ends, no geo-spine or map-outline line under a dash).
Insets keep >= OUTLINE_CLEAR mm from the map outline.

v10 zoom insets (v9 + optional per-region avoid areas) for Robinson world maps: near placement, dashed frames and non-crossing connector lines.

v9 rules (author, 2026-10-30): connectors never intersect another connector, inset or source box (asserted);
each inset within NEAR_FRAC x map width of its own source box (edge gap); magnification >= 1.3 (larger preferred);
a region may fall back to a smaller alternative box, or is dropped from that panel and reported.

Usage (per map panel):
    specs = [InsetSpec('europe', 'Europe', (-10, 30, 36, 60), '#2E5E1E'), ...]
    report = place_and_draw(fig, ax, specs, data_artists, draw_fn, fig_mm=(W, H))

Placement rules (author, 2026-10-30):
- each inset as close as possible to its own source box (edge-to-edge gap distance);
- never covers a data pixel (cells, points or coloured polygons), text, another inset or any source box,
  and stays inside the map outline; open ocean or land without data are both allowed;
- as large as space allows, magnification >= MIN_MAG (inset width / source-box width at mid-latitude);
- connectors: two dashed lines between facing corners (classic zoom); one line between facing edge
  midpoints if two lines would cross data; connectors never cross another inset or box.

Data occupancy is measured on the rendered figure: the figure is drawn with and without the data
artists and every pixel that changes is data.  The search runs on a 0.25 mm grid; all permutations
of the greedy order are tried and the order with the lowest total score is kept.
"""
from dataclasses import dataclass, field
import itertools, math
import numpy as np
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.path import Path as MPath
import shapely.geometry as sg

PC = ccrs.PlateCarree()
MERC = ccrs.Mercator()
DASH = (0, (3.0, 1.6))
LINE_W = 0.7         # pt, shared by source boxes, inset frames and connectors (v16)
DASH_ON, DASH_OFF = 2.4, 1.5   # pt, nominal dash and gap (v16), rescaled per segment
OUTLINE_CLEAR = 0.6  # mm clearance between an inset and the map outline (v16)
G = 4.0            # grid cells per mm
MIN_MAG = 1.3
NEAR_FRAC = 0.10   # maximum edge gap source box -> inset, as a fraction of the map width
MAX_MAG = 4.0
MARGIN = 0.3       # mm clearance around data, texts, boxes and other insets
LAMBDA = 0.5       # score = gap distance - LAMBDA * inset width (mm): trades a little distance for size


@dataclass
class InsetSpec:
    key: str
    label: str
    box: tuple          # lon0, lon1, lat0, lat1
    colour: str
    max_mag: float = MAX_MAG
    min_mag: float = None   # per-region minimum magnification (None = module MIN_MAG)
    alts: tuple = ()     # smaller fallback boxes, tried after the main box
    extra: dict = field(default_factory=dict)

    @property
    def variants(self):
        return (tuple(self.box),) + tuple(tuple(b) for b in self.alts)


def merc_aspect(box):
    lon0, lon1, lat0, lat1 = box
    p = MERC.transform_points(PC, np.array([lon0, lon1, lon0]), np.array([lat0, lat0, lat1]))
    return (p[2, 1] - p[0, 1]) / (p[1, 0] - p[0, 0])


def box_line(box, n=60):
    lon0, lon1, lat0, lat1 = box
    lo = np.r_[np.linspace(lon0, lon1, n), np.full(n, lon1), np.linspace(lon1, lon0, n), np.full(n, lon0)]
    la = np.r_[np.full(n, lat0), np.linspace(lat0, lat1, n), np.full(n, lat1), np.linspace(lat1, lat0, n)]
    return lo, la


class Frame:
    """mm <-> pixel <-> map data conversions for one figure and one map axes."""
    def __init__(self, fig, ax, fig_mm):
        self.fig, self.ax = fig, ax
        self.W, self.H = fig_mm
        fig.canvas.draw()
        self.wpx, self.hpx = fig.canvas.get_width_height()
        self.ppm = self.wpx / self.W

    def mm_to_disp(self, xy):
        xy = np.atleast_2d(xy)
        return np.c_[xy[:, 0] / self.W * self.wpx, xy[:, 1] / self.H * self.hpx]

    def disp_to_mm(self, d):
        d = np.atleast_2d(d)
        return np.c_[d[:, 0] / self.wpx * self.W, d[:, 1] / self.hpx * self.H]

    def lonlat_to_mm(self, lon, lat):
        p = self.ax.projection.transform_points(PC, np.asarray(lon, float), np.asarray(lat, float))[:, :2]
        return self.disp_to_mm(self.ax.transData.transform(p))


def render(fig):
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()


def data_pixels(fig, data_artists):
    a = render(fig)
    vis = [x.get_visible() for x in data_artists]
    for x in data_artists: x.set_visible(False)
    b = render(fig)
    for x, v in zip(data_artists, vis): x.set_visible(v)
    m = np.any(a != b, axis=2)       # row 0 = top of figure
    return m[::-1]                   # row 0 = bottom (matches mm y upward)


def integral(m):
    s = np.zeros((m.shape[0] + 1, m.shape[1] + 1), np.int64)
    s[1:, 1:] = np.cumsum(np.cumsum(m, 0), 1)
    return s


def rect_sum(S, y0, x0, y1, x1):
    return S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0]


def gap(r, s):
    dx = max(0., s[0] - r[2], r[0] - s[2]); dy = max(0., s[1] - r[3], r[1] - s[3])
    return math.hypot(dx, dy)


def connectors(src_corners, sb, r):
    """Candidate connector sets: [('two', [seg, seg]), ('one', [seg])]. Points in mm.
    src_corners: dict BL/BR/TL/TR (projected); sb: source bbox; r: inset rect (x0,y0,x1,y1)."""
    gx_r = r[0] - sb[2]; gx_l = sb[0] - r[2]; gy_a = r[1] - sb[3]; gy_b = sb[1] - r[3]
    side = max([('right', gx_r), ('left', gx_l), ('above', gy_a), ('below', gy_b)], key=lambda t: t[1])[0]
    ic = {'BL': (r[0], r[1]), 'BR': (r[2], r[1]), 'TL': (r[0], r[3]), 'TR': (r[2], r[3])}
    pairs = {'right': [('TR', 'TL'), ('BR', 'BL')], 'left': [('TL', 'TR'), ('BL', 'BR')],
             'above': [('TL', 'BL'), ('TR', 'BR')], 'below': [('BL', 'TL'), ('BR', 'TR')]}[side]
    two = [(src_corners[a], ic[b]) for a, b in pairs]
    c = src_corners
    mid = lambda a, b: ((c[a][0] + c[b][0]) / 2, (c[a][1] + c[b][1]) / 2)
    sm = {'right': (mid('TR', 'BR'), (r[0], (r[1] + r[3]) / 2)),
          'left': (mid('TL', 'BL'), (r[2], (r[1] + r[3]) / 2)),
          'above': (mid('TL', 'TR'), ((r[0] + r[2]) / 2, r[1])),
          'below': (mid('BL', 'BR'), ((r[0] + r[2]) / 2, r[3]))}[side]
    return side, [('two', two), ('one', [sm])]


class Placer:
    def __init__(self, fig, ax, specs, data_artists, fig_mm, texts_block=True):
        self.f = Frame(fig, ax, fig_mm)
        self.specs = specs
        px = data_pixels(fig, data_artists)
        self.px = px
        self.Spx = integral(px)
        fr = self.f
        bb = ax.get_window_extent()
        (ax0, ay0), (ax1, ay1) = fr.disp_to_mm([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        self.ax_mm = (ax0, ay0, ax1, ay1)
        self.nx = int((ax1 - ax0) * G); self.ny = int((ay1 - ay0) * G)
        xs = ax0 + (np.arange(self.nx) + .5) / G; ys = ay0 + (np.arange(self.ny) + .5) / G
        X, Y = np.meshgrid(xs, ys)
        # map outline (projection boundary within the view limits)
        disp = fr.mm_to_disp(np.c_[X.ravel(), Y.ravel()])
        dat = ax.transData.inverted().transform(disp)
        bound = np.asarray(ax.projection.boundary.coords)[:, :2]
        inside = MPath(bound).contains_points(dat)
        xl, yl = ax.get_xlim(), ax.get_ylim()
        inside &= (dat[:, 0] >= xl[0]) & (dat[:, 0] <= xl[1]) & (dat[:, 1] >= yl[0]) & (dat[:, 1] <= yl[1])
        outside = ~inside.reshape(X.shape)
        from scipy.ndimage import binary_dilation
        k = int(math.ceil(OUTLINE_CLEAR * G))
        outside[0, :] = outside[-1, :] = True; outside[:, 0] = outside[:, -1] = True   # axes edge counts as outline
        outside = binary_dilation(outside, structure=np.ones((2 * k + 1, 2 * k + 1), bool))
        # data occupancy per grid cell, dilated by MARGIN
        datag = self._cells_from_px(px, MARGIN)
        blocked = outside | datag
        self.data_grid = datag
        # texts
        r = fig.canvas.get_renderer()
        self.text_rects = []
        if texts_block:
            from matplotlib.text import Text
            for t in fig.findobj(match=Text):
                if not t.get_visible() or not str(t.get_text()).strip(): continue
                e = t.get_window_extent(r)
                (x0, y0), (x1, y1) = fr.disp_to_mm([[e.x0, e.y0], [e.x1, e.y1]])
                self.text_rects.append((x0, y0, x1, y1))
        for rc in self.text_rects:
            blocked |= self._rect_cells(rc, MARGIN)
        # source boxes (main box blocks; alternatives are nested inside it)
        self.src = {}
        for s in specs:
            self.src[s.key] = [self._src_info(b) for b in s.variants]
            blocked |= self._rect_cells(self.src[s.key][0]['bbox'], MARGIN)
        self.blocked = blocked
        self.S = integral(blocked)
        self.xs, self.ys = xs, ys

    def _src_info(self, box):
        fr = self.f
        lo, la = box_line(box)
        pts = fr.lonlat_to_mm(lo, la)
        sb = (pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max())
        corners = dict(zip(['BL', 'BR', 'TL', 'TR'], fr.lonlat_to_mm([box[0], box[1], box[0], box[1]], [box[2], box[2], box[3], box[3]])))
        latm = (box[2] + box[3]) / 2
        mid = fr.lonlat_to_mm([box[0], box[1]], [latm, latm])
        return {'box': tuple(box), 'bbox': sb, 'corners': {k: tuple(v) for k, v in corners.items()},
                'width_mid_mm': float(np.hypot(*(mid[1] - mid[0]))), 'poly': sg.Polygon(pts)}

    def _cells_from_px(self, px, margin):
        fr = self.f
        ax0, ay0 = self.ax_mm[:2]
        out = np.zeros((self.ny, self.nx), bool)
        # pixel bounds of each grid cell (expanded by margin)
        xe = ax0 + np.arange(self.nx + 1) / G; ye = ay0 + np.arange(self.ny + 1) / G
        xi0 = np.clip(np.floor((xe[:-1] - margin) * fr.ppm).astype(int), 0, px.shape[1])
        xi1 = np.clip(np.ceil((xe[1:] + margin) * fr.ppm).astype(int), 0, px.shape[1])
        yi0 = np.clip(np.floor((ye[:-1] - margin) * fr.ppm).astype(int), 0, px.shape[0])
        yi1 = np.clip(np.ceil((ye[1:] + margin) * fr.ppm).astype(int), 0, px.shape[0])
        S = self.Spx
        out = (S[yi1[:, None], xi1[None, :]] - S[yi0[:, None], xi1[None, :]] - S[yi1[:, None], xi0[None, :]]
               + S[yi0[:, None], xi0[None, :]]) > 0
        return out

    def _rect_cells(self, rc, margin):
        ax0, ay0 = self.ax_mm[:2]
        m = np.zeros((self.ny, self.nx), bool)
        i0 = max(0, int(math.floor((rc[0] - margin - ax0) * G))); i1 = min(self.nx, int(math.ceil((rc[2] + margin - ax0) * G)))
        j0 = max(0, int(math.floor((rc[1] - margin - ay0) * G))); j1 = min(self.ny, int(math.ceil((rc[3] + margin - ay0) * G)))
        if i1 > i0 and j1 > j0: m[j0:j1, i0:i1] = True
        return m

    def candidates(self, s, keep=1500):
        near = NEAR_FRAC * (self.ax_mm[2] - self.ax_mm[0])
        out = []
        ax0, ay0 = self.ax_mm[:2]
        for vi, box in enumerate(s.variants):
            src = self.src[s.key][vi]; sb = src['bbox']
            asp = merc_aspect(box)
            wmin = (s.min_mag or MIN_MAG) * src['width_mid_mm']; wmax = s.max_mag * src['width_mid_mm']
            widths = np.arange(wmax, wmin - 1e-9, -.5)
            if len(widths) == 0 or widths[-1] > wmin + 1e-9: widths = np.r_[widths, wmin]
            for w in widths:
                h = w * asp
                wc = int(math.ceil(w * G)); hc = int(math.ceil(h * G))
                if wc >= self.nx or hc >= self.ny: continue
                S = self.S
                tot = S[hc:, wc:] - S[:-hc, wc:] - S[hc:, :-wc] + S[:-hc, :-wc]
                jj, ii = np.nonzero(tot == 0)
                if len(ii) == 0: continue
                x0 = ax0 + ii / G; y0 = ay0 + jj / G
                x1 = x0 + w; y1 = y0 + h
                dx = np.maximum(0, np.maximum(sb[0] - x1, x0 - sb[2])); dy = np.maximum(0, np.maximum(sb[1] - y1, y0 - sb[3]))
                d = np.hypot(dx, dy)
                ok = d <= near
                for av in s.extra.get('avoid_lonlat', ()):   # v10: keep this inset out of a crowded area
                    lo, la = box_line(av)
                    q = self.f.lonlat_to_mm(lo, la)
                    ax0_, ay0_, ax1_, ay1_ = q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()
                    ok &= (x1 <= ax0_) | (x0 >= ax1_) | (y1 <= ay0_) | (y0 >= ay1_)
                if not ok.any(): continue
                x0, y0, d = x0[ok], y0[ok], d[ok]
                sc = d - LAMBDA * w + 3.0 * vi          # alternatives only if the main box does not fit
                o = np.argsort(sc)
                binkey = (np.floor(x0[o] / 2).astype(int) * 100000 + np.floor(y0[o] / 2).astype(int))
                _, first = np.unique(binkey, return_index=True)
                for k in o[np.sort(first)][:keep]:
                    out.append((float(sc[k]), float(d[k]), float(w), float(h), float(x0[k]), float(y0[k]), vi))
        out.sort()
        return out

    def seg_data_mm(self, seg):
        (xa, ya), (xb, yb) = seg
        L = math.hypot(xb - xa, yb - ya)
        n = max(2, int(L / .1))
        t = np.linspace(0, 1, n)
        x = xa + (xb - xa) * t; y = ya + (yb - ya) * t
        pxx = np.clip((x * self.f.ppm).astype(int), 0, self.px.shape[1] - 1)
        pyy = np.clip((y * self.f.ppm).astype(int), 0, self.px.shape[0] - 1)
        return float(self.px[pyy, pxx].sum() * L / n)

    def search(self, max_orders=900):
        import random
        cands = {s.key: self.candidates(s) for s in self.specs}
        self.n_candidates = {s.label: len(cands[s.key]) for s in self.specs}
        specs = [s for s in self.specs]
        orders = list(itertools.permutations(specs)) if len(specs) <= 6 else []
        if not orders:
            rng = random.Random(1)
            base = sorted(specs, key=lambda s: len(cands[s.key]))
            orders = [tuple(base)] + [tuple(rng.sample(specs, len(specs))) for _ in range(max_orders)]
        best = None
        for perm in orders:
            placed = {}; total = 0.
            for s in perm:
                pick = self._pick(s, cands[s.key], placed)
                if pick is not None:
                    placed[s.key] = pick; total += pick['score']
            key = (-len(placed), total)
            if best is None or key < best[0]:
                best = (key, [p.key for p in perm], placed)
        return best[0][1], best[1], best[2]

    def _pick(self, s, cands, placed):
        others_src = {k: v[0]['poly'].buffer(.2) for k, v in self.src.items() if k != s.key}
        placed_lines = [sg.LineString(seg) for p in placed.values() for seg in p['segments']]
        placed_rects = [sg.box(*p['rect']) for p in placed.values()]
        placed_srcs = [self.src[k][p['variant']]['poly'] for k, p in placed.items()]
        for sc, d, w, h, x0, y0, vi in cands:
            r = (x0, y0, x0 + w, y0 + h)
            rb = sg.box(*r)
            if any(rb.buffer(MARGIN).intersects(q) for q in placed_rects): continue
            if any(rb.buffer(MARGIN * .6).intersects(l) for l in placed_lines): continue
            src = self.src[s.key][vi]
            own = src['poly']
            side, sets = connectors(src['corners'], src['bbox'], r)
            chosen = None
            for kind, segs in sets:
                lines = [sg.LineString(x) for x in segs]
                bad = False
                for ln in lines:
                    if any(ln.intersects(b) for b in others_src.values()): bad = True; break
                    if any(ln.intersects(q.buffer(.2)) for q in placed_rects): bad = True; break
                    if any(ln.intersects(l) for l in placed_lines): bad = True; break
                    if ln.intersection(rb.buffer(-.05)).length > .05: bad = True; break
                    if ln.intersection(own.buffer(-.1)).length > .05: bad = True; break
                if not bad and kind == 'two' and lines[0].intersects(lines[1]): bad = True
                if bad: continue
                dmm = sum(self.seg_data_mm(x) for x in segs)
                if chosen is None or (kind == 'one' and dmm < chosen[2] - .5):
                    chosen = (kind, segs, dmm)
                if kind == 'two' and dmm <= .5: break
            if chosen is None: continue
            return {'score': sc, 'gap_mm': d, 'rect': r, 'w': w, 'h': h, 'side': side, 'variant': vi,
                    'connector': chosen[0], 'segments': chosen[1], 'connector_data_mm': chosen[2]}
        return None


def verify_no_crossings(items):
    """items: list of dicts with rect, poly (source), segments. Returns (pairs checked, violations)."""
    viol = []; n = 0
    for i, a in enumerate(items):
        la = [sg.LineString(x) for x in a['segments']]
        if len(la) == 2:
            n += 1
            if la[0].intersects(la[1]): viol.append((a['region'], 'own connectors cross'))
        for l in la:
            n += 2
            if l.intersection(sg.box(*a['rect']).buffer(-.05)).length > .05: viol.append((a['region'], 'connector inside own inset'))
            if l.intersection(a['poly'].buffer(-.1)).length > .05: viol.append((a['region'], 'connector inside own box'))
        for j, b in enumerate(items):
            if i == j: continue
            lb = [sg.LineString(x) for x in b['segments']]
            for l in la:
                n += 2
                if l.intersects(sg.box(*b['rect'])): viol.append((a['region'], 'connector x inset ' + b['region']))
                if l.intersects(b['poly']): viol.append((a['region'], 'connector x box ' + b['region']))
                if j > i:
                    for m in lb:
                        n += 1
                        if l.intersects(m): viol.append((a['region'], 'connector x connector ' + b['region']))
            if j > i:
                n += 1
                if sg.box(*a['rect']).intersects(sg.box(*b['rect'])): viol.append((a['region'], 'inset x inset ' + b['region']))
            n += 1
            if sg.box(*a['rect']).intersects(b['poly']): viol.append((a['region'], 'inset x box ' + b['region']))
    return n, viol


def place_and_draw(fig, ax, specs, data_artists, draw_fn, fig_mm, texts_block=True, lw=.8):
    """Search positions, then draw source boxes, insets (draw_fn(inset_ax, spec, magnification)) and connectors.
    Regions that cannot be placed near their box without crossings are dropped and reported."""
    P = Placer(fig, ax, specs, data_artists, fig_mm, texts_block)
    total, order, placed = P.search()
    fr = P.f
    report = []; dropped = []; axes = {}; dash_records = []
    for s in specs:
        if s.key not in placed:
            dropped.append({'region': s.label, 'key': s.key, 'candidates_within_near_limit': P.n_candidates[s.label],
                            'reason': 'no position within the near limit that avoids data, other insets, boxes and connector crossings'})
            continue
        p = placed[s.key]; box = s.variants[p['variant']]; src = P.src[s.key][p['variant']]
        lo, la = box_line(box)
        for side in np.split(np.arange(len(lo)), 4):           # four sides, each on its own dash cycle
            pts = fr.lonlat_to_mm(lo[side], la[side])
            dash_records.append(add_dashed(fig, pts, s.colour, fr, s.label, 'source box'))
        x0, y0, x1, y1 = p['rect']
        ia = fig.add_axes([x0 / fr.W, y0 / fr.H, (x1 - x0) / fr.W, (y1 - y0) / fr.H], projection=MERC)
        ia.set_extent(box, crs=PC)
        mag = p['w'] / src['width_mid_mm']
        draw_fn(ia, s, mag)
        ia.spines['geo'].set_visible(False)
        for a_, b_ in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
            dash_records.append(add_dashed(fig, np.array([a_, b_]), s.colour, fr, s.label, 'inset frame'))
        for seg in p['segments']:
            dash_records.append(add_dashed(fig, np.array(seg), s.colour, fr, s.label, 'connector'))
        sb = src['bbox']
        cs = ((sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2); ci = ((x0 + x1) / 2, (y0 + y1) / 2)
        axes[s.key] = ia
        report.append({'region': s.label, 'key': s.key, 'lonlat_box': list(box), 'box_variant': p['variant'],
                       'dash_colour': s.colour,
                       'inset_mm_x_y_w_h': [round(x0, 2), round(y0, 2), round(p['w'], 2), round(p['h'], 2)],
                       'source_bbox_mm': [round(v, 2) for v in sb],
                       'magnification': round(mag, 2), 'gap_distance_mm': round(p['gap_mm'], 2),
                       'centre_distance_mm': round(math.hypot(ci[0] - cs[0], ci[1] - cs[1]), 2),
                       'side': p['side'], 'connector': p['connector'],
                       'connector_data_crossing_mm': round(p['connector_data_mm'], 2)})
    fig.canvas.draw()
    for r in report:
        ia = axes[r['key']]
        pos = ia.get_position()
        got = [pos.x0 * fr.W, pos.y0 * fr.H, pos.width * fr.W, pos.height * fr.H]
        assert np.allclose(got, r['inset_mm_x_y_w_h'], atol=.15), (r['region'], got, r['inset_mm_x_y_w_h'])
        x0, y0, w, h = got
        cells = P._rect_cells((x0 + .1, y0 + .1, x0 + w - .1, y0 + h - .1), 0)   # 0.1 mm inward: grid rounding
        r['data_cells_under_inset'] = int((cells & P.data_grid).sum())
        r['blocked_cells_under_inset'] = int((cells & P.blocked).sum())
        assert r['data_cells_under_inset'] == 0 and r['blocked_cells_under_inset'] == 0, r
        spec = next(s_ for s_ in specs if s_.key == r['key'])
        assert r['magnification'] >= (spec.min_mag or MIN_MAG) - 1e-9, r
    items = [{'region': s.label, 'rect': placed[s.key]['rect'], 'poly': P.src[s.key][placed[s.key]['variant']]['poly'],
              'segments': placed[s.key]['segments']} for s in specs if s.key in placed]
    # source boxes of dropped regions are not drawn; they do not take part in the crossing check
    n_checks, viol = verify_no_crossings(items)
    assert not viol, viol
    free = ~P.blocked.copy()
    for r in report:
        x0, y0, w, h = r['inset_mm_x_y_w_h']
        free &= ~P._rect_cells((x0, y0, x0 + w, y0 + h), MARGIN)
    for it in items:
        for seg in it['segments']:
            (xa, ya), (xb, yb) = seg
            for t in np.linspace(0, 1, 200):
                xx = xa + (xb - xa) * t; yy = ya + (yb - ya) * t
                free &= ~P._rect_cells((xx, yy, xx, yy), MARGIN)
    report_free = largest_free(P, free, ax, fr)
    return {'order': order, 'total_score': total, 'insets': report, 'dropped': dropped,
            'crossing_check': {'checks': n_checks, 'violations': len(viol)},
            'near_limit_mm': round(NEAR_FRAC * (P.ax_mm[2] - P.ax_mm[0]), 2),
            'dash_lines': dash_summary(dash_records),
            'largest_free_squares': report_free, 'lambda': LAMBDA, 'min_mag': MIN_MAG, 'grid_per_mm': G, 'margin_mm': MARGIN}


def largest_free(P, free, ax, fr, n=3):
    out = []
    free = free.copy()
    for _ in range(n):
        D = np.zeros(free.shape, int)
        for j in range(free.shape[0]):
            row = free[j]
            prev = D[j - 1] if j else np.zeros(free.shape[1], int)
            for i in range(free.shape[1]):
                if row[i]:
                    D[j, i] = 1 + min(prev[i], D[j, i - 1] if i else 0, prev[i - 1] if i else 0)
        k = int(D.max())
        if k < 4 * G: break
        j, i = np.unravel_index(int(D.argmax()), D.shape)
        x1 = P.ax_mm[0] + (i + 1) / G; y1 = P.ax_mm[1] + (j + 1) / G; side = k / G
        cx, cy = x1 - side / 2, y1 - side / 2
        dat = ax.transData.inverted().transform(fr.mm_to_disp([[cx, cy]]))
        ll = PC.transform_points(ax.projection, dat[:, 0], dat[:, 1])[0]
        out.append({'square_side_mm': round(side, 1), 'centre_mm': [round(cx, 1), round(cy, 1)],
                    'centre_lon_lat': [round(float(ll[0]), 1), round(float(ll[1]), 1)]})
        free[j - k + 1:j + 1, i - k + 1:i + 1] = False
    return out


def add_dashed(fig, pts_mm, colour, fr, region, kind, lw=LINE_W):
    """One polyline (mm) as a figure-level dashed line that starts and ends on a full dash.
    The nominal on/off pattern is scaled by s so that length = n*(on+off)+on exactly."""
    from matplotlib.lines import Line2D
    pts_mm = np.asarray(pts_mm, float)
    L = float(np.hypot(*np.diff(pts_mm, axis=0).T).sum()) * 72 / 25.4      # pt
    n = max(1, int(round((L - DASH_ON) / (DASH_ON + DASH_OFF))))
    sc = L / (n * (DASH_ON + DASH_OFF) + DASH_ON)
    on, off = DASH_ON * sc, DASH_OFF * sc
    ln = Line2D(pts_mm[:, 0] / fr.W, pts_mm[:, 1] / fr.H, transform=fig.transFigure, color=colour, lw=lw,
                ls=(0, (on / lw, off / lw)), zorder=9, dash_capstyle='butt', solid_capstyle='butt',
                solid_joinstyle='miter', dash_joinstyle='miter')
    ln.set_gid(f'inset_dash_{kind.replace(" ", "_")}')
    fig.add_artist(ln)
    return {'region': region, 'kind': kind, 'length_pt': round(L, 2), 'dashes': n + 1, 'on_pt': round(on, 3),
            'off_pt': round(off, 3), 'linewidth_pt': lw, 'starts_and_ends_on_dash': True}


def dash_summary(recs):
    on = [r['on_pt'] for r in recs]
    return {'segments': len(recs), 'linewidth_pt': sorted({r['linewidth_pt'] for r in recs}),
            'all_dashed': all(r['dashes'] >= 2 for r in recs),
            'on_pt_range': [min(on), max(on)] if on else None,
            'nominal_on_off_pt': [DASH_ON, DASH_OFF], 'shortest_segment_pt': min((r['length_pt'] for r in recs), default=None),
            'rule': 'each side / connector rescaled to start and end on a dash; one width for boxes, frames and connectors',
            'segments_detail': recs}


def matplotlib_line(xs, ys, colour, lw):
    from matplotlib.lines import Line2D
    return Line2D(xs, ys, color=colour, lw=lw, ls=DASH, zorder=9, solid_capstyle='butt', dash_capstyle='butt')


def add_base(ia, land_colour, ocean_colour, coast='#9BAAB1', borders=True):
    ia.set_facecolor(ocean_colour)
    ia.add_feature(cfeature.NaturalEarthFeature('physical', 'land', '50m'), facecolor=land_colour, edgecolor='none', zorder=0)
    ia.add_feature(cfeature.NaturalEarthFeature('physical', 'coastline', '50m'), facecolor='none', edgecolor=coast, linewidth=.25, zorder=1)
    if borders:
        ia.add_feature(cfeature.BORDERS.with_scale('110m'), edgecolor='#BCC7CC', linewidth=.2, zorder=1)

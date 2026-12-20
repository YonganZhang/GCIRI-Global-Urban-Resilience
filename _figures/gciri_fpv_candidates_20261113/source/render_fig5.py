"""Six archetypal resilience modes linked to geographic city typologies and scale regimes (Fig. 5 / fig5_fpv_v2)."""
from common import *


def xy(v):
    p = np.asarray(v, float)
    p = p / p.sum(axis=-1, keepdims=True)
    return np.column_stack([p[:, 1] + 0.5 * p[:, 2], np.sqrt(3) / 2 * p[:, 2]])


def render():
    c = data()
    W, H = 183, 200
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    fig._panel_count = 4

    ports = D.compute_country_mode_portfolios(c)
    p = ports[ports.n_cities.ge(3)].copy()
    arr = np.sort(p[[f'share_m{i}' for i in range(1, 7)]].values, axis=1)
    p['dominant_confirmed'] = arr[:, -1] - arr[:, -2] >= 10
    assert p.dominant_confirmed.sum() == 118
    dom = p[p.dominant_confirmed].set_index('iso3').dominant_mode_code.to_dict()
    mixed = p.loc[~p.dominant_confirmed, 'iso3'].tolist()

    # Canonical archetype order P1-P6 strictly descending by mean GCIRI (84.0, 80.0, 57.5, 56.2, 29.0, 25.9).
    codes = list(MODE_CODES_BY_GCIRI)
    code_idx = {code: idx for idx, code in enumerate(codes)}

    # a: P1-P6 global map with normal black boundaries, provincial zoom insets, and uniform dots.
    a = map_mm(fig, [10, 123, 166, 68], c)
    tag_mm(fig, 2.5, 196, 'a')
    categorical_country(a, c, dom, dict(zip(codes, MC)), mixed)
    a._city_alpha = 0.88
    cities_map(a, c, 'mode')
    a.legend(
        [Line2D([], [], marker='o', ls='none', color=col, ms=3.4) for col in MC]
        + [Rectangle((0, 0), 1, 1, fc='#F2F5F8', ec='#000000', lw=0.3, hatch='////')],
        ['P1 Balanced high', 'P2 Imbalanced / low-hazard', 'P3 Bottleneck trans.', 'P4 Mixed trans.', 'P5 Concentrated low', 'P6 Compound low', 'Mixed country'],
        ncol=4,
        loc='lower center',
        bbox_to_anchor=(0.5, -0.18),
        frameon=False,
        fontsize=5.2,
        handlelength=1.0,
        columnspacing=0.9,
        handletextpad=0.3,
    )

    # b: Barycentric capacity ternary composition + 2 zooms.
    values = c[CAPS].values
    points = xy(values)
    profiles = c.groupby('mode_code')[['gciri'] + CAPS].mean().reindex(codes)
    centres = xy(profiles[CAPS].values)

    b = axis_mm(fig, [4, 2, 72, 86], (W, H))
    tag_mm(fig, 2.5, 102, 'b')
    base = np.array([0.19, 0.19, 0.16])
    span = 1 - base.sum()
    vertices = xy(np.array([base + [span, 0, 0], base + [0, span, 0], base + [0, 0, span]]))
    tri = Polygon(vertices, closed=True, fc='#FFFFFF', ec='#000000', lw=0.75)
    b.add_patch(tri)
    for i in range(3):
        for frac in [0.25, 0.5, 0.75]:
            q1 = base.copy()
            q2 = base.copy()
            q1[i] += span * frac
            q2[i] += span * frac
            q1[(i + 1) % 3] += span * (1 - frac)
            q2[(i + 2) % 3] += span * (1 - frac)
            line = xy([q1, q2])
            b.plot(line[:, 0], line[:, 1], color='#D6E0E4', lw=0.4, zorder=1)
    colors = [MC[code_idx[code]] for code in c.mode_code]
    sc = b.scatter(points[:, 0], points[:, 1], s=3.0, c=colors, alpha=0.52, lw=0, rasterized=True, zorder=2)
    sc.set_clip_path(tri)
    x = np.linspace(vertices[:, 0].min(), vertices[:, 0].max(), 140)
    y = np.linspace(vertices[:, 1].min(), vertices[:, 1].max(), 140)
    xx, yy = np.meshgrid(x, y)
    z = gaussian_kde(points.T)(np.vstack([xx.ravel(), yy.ravel()])).reshape(xx.shape)
    bT = yy / (np.sqrt(3) / 2)
    bR = xx - 0.5 * bT
    bA = 1 - bR - bT
    inside_grid = (bA >= base[0]) & (bR >= base[1]) & (bT >= base[2])
    z = np.where(inside_grid, z, np.nan)
    lev = np.unique(np.nanquantile(z, [0.4, 0.6, 0.75, 0.85, 0.93, 0.98]))
    contours = b.contour(xx, yy, z, levels=lev, colors='#5A6B78', linewidths=0.45, alpha=0.8, zorder=3)
    contours.set_clip_path(tri)
    core = b.contourf(xx, yy, z, levels=lev[-3:], colors=['#C5D6E2', '#A4BED1'], alpha=0.28, zorder=1)
    core.set_clip_path(tri)
    for i in range(len(profiles)):
        b.scatter(*centres[i], marker='D', s=17, fc=MC[i], ec='white', lw=0.65, zorder=12)
    left_ticks = []
    right_ticks = []
    for t in [0.2, 0.4, 0.6, 0.8]:
        q = vertices[0] * (1 - t) + vertices[1] * t
        b.text(q[0], q[1] - 0.027, f'{100 * (base[1] + span * t):.0f}', ha='center', va='top', fontsize=6.4)
        q = vertices[1] * (1 - t) + vertices[2] * t
        right_ticks.append(b.text(q[0] + 0.027, q[1] + 0.012, f'{100 * (base[2] + span * t):.0f}', ha='center', va='center', fontsize=6.4, rotation=-60))
        q = vertices[2] * (1 - t) + vertices[0] * t
        left_ticks.append(b.text(q[0] - 0.027, q[1] + 0.012, f'{100 * (base[0] + span * t):.0f}', ha='center', va='center', fontsize=6.4, rotation=60))
    b.text(0.50, vertices[0, 1] - 0.072, 'Response share (%)', ha='center', fontsize=6.6)
    b.text(0.31, 0.33, 'Absorptive share (%)', ha='center', fontsize=6.6, rotation=60, rotation_mode='anchor')
    b.text(0.69, 0.33, 'Restorative share (%)', ha='center', fontsize=6.6, rotation=-60, rotation_mode='anchor')
    b.set(xlim=(0.24, 0.76), ylim=(0.06, 0.56), aspect='equal')
    b.axis('off')

    # Left centroid zoom
    detail = axis_mm(fig, [4, 72.5, 28, 24], (W, H))
    detail.set_facecolor('#F9FBFD')
    low = np.array([0.484, 0.242])
    high = np.array([0.508, 0.289])
    from matplotlib.patches import Ellipse, ConnectionPatch
    import matplotlib.patheffects as pe
    gx = np.linspace(low[0], high[0], 80)
    gy = np.linspace(low[1], high[1], 80)
    gxx, gyy = np.meshgrid(gx, gy)
    gz = gaussian_kde(points.T)(np.vstack([gxx.ravel(), gyy.ravel()])).reshape(gxx.shape)
    detail.contour(gxx, gyy, gz, levels=5, colors='#AABBC6', linewidths=0.35, alpha=0.65)
    local_c = ((points >= low) & (points <= high)).all(axis=1)
    detail.scatter(points[local_c, 0], points[local_c, 1], s=2, c=np.asarray(colors)[local_c], alpha=0.16, lw=0, rasterized=True, zorder=1)
    ellipse_rows = []
    for i, code in enumerate(codes):
        v = points[c.mode_code.eq(code)]
        cov = np.cov(v.T)
        eig, vec = np.linalg.eigh(cov)
        angle = np.degrees(np.arctan2(vec[1, 1], vec[0, 1]))
        ell = Ellipse(centres[i], 0.2 * np.sqrt(eig[1]), 0.2 * np.sqrt(eig[0]), angle=angle, fc=light(MC[i], 0.83), ec=MC[i], alpha=0.24, lw=0.55, zorder=2)
        detail.add_patch(ell)
        ellipse_rows.append({'mode_code': code, 'cov_xx': cov[0, 0], 'cov_xy': cov[0, 1], 'cov_yy': cov[1, 1], 'meaning': '0.1-SD spread'})
        detail.scatter(*centres[i], marker='D', s=46, fc=MC[i], ec='white', lw=0.9, zorder=6)
        target = [(0.83, 0.94), (0.83, 0.69), (0.17, 0.20), (0.17, 0.64), (0.83, 0.34), (0.83, 0.54)][i]
        detail.annotate(f'P{i + 1}', centres[i], xytext=target, textcoords='axes fraction', ha='center', va='center', fontsize=5.4, color=MC_EDGE[i], bbox={'boxstyle': 'round,pad=.13', 'fc': 'white', 'ec': 'none', 'lw': 0, 'alpha': 0.97}, arrowprops={'arrowstyle': '-', 'color': MC[i], 'lw': 0.7}, zorder=8)
    for start, end, col in [('M5', 'M3', P['teal']), ('M2', 'M1', P['north'])]:
        i = code_idx[start]
        j = code_idx[end]
        ar = detail.annotate('', centres[j], centres[i], arrowprops={'arrowstyle': '-|>', 'lw': 1.4, 'ls': '--', 'color': col, 'connectionstyle': 'arc3,rad=.4'}, zorder=7)
        ar.arrow_patch.set_path_effects([pe.Stroke(linewidth=2.8, foreground='white'), pe.Normal()])
    detail.set(xlim=(low[0], high[0]), ylim=(low[1], high[1]), xticks=[], yticks=[])
    detail.text(0.5, 1.05, 'Centroid & pathway zoom', transform=detail.transAxes, fontsize=5.5, fontweight='bold', ha='center', va='bottom')
    for spine in detail.spines.values():
        spine.set_visible(True)
        spine.set_color(P['rose'])
        spine.set_linewidth(0.85)
        spine.set_linestyle('--')
    b.add_patch(Rectangle(low, *(high - low), fc='none', ec=P['rose'], lw=0.8, ls='--', zorder=14))
    for q, corner in [(np.array([high[0], high[1]]), (1, 1)), (np.array([high[0], low[1]]), (1, 0))]:
        fig.add_artist(ConnectionPatch(xyA=q, coordsA=b.transData, xyB=corner, coordsB=detail.transAxes, color=P['rose'], lw=0.5, ls='--', zorder=4))

    # Right megacity zoom
    mega = c[c.pop_2025.ge(1e7)].copy()
    mp = xy(mega[CAPS].values)
    ml = np.array([0.506, 0.289])
    mh = np.array([0.579, 0.361])
    megaax = axis_mm(fig, [51, 72.5, 28, 24], (W, H))
    megaax.set_facecolor('#F9FBFD')
    mx = np.linspace(ml[0], mh[0], 100)
    my = np.linspace(ml[1], mh[1], 100)
    mxx, myy = np.meshgrid(mx, my)
    mz = gaussian_kde(points.T)(np.vstack([mxx.ravel(), myy.ravel()])).reshape(mxx.shape)
    fulltri = Polygon(xy(np.eye(3)), closed=True, transform=megaax.transData)
    local = (points[:, 0] >= ml[0]) & (points[:, 0] <= mh[0]) & (points[:, 1] >= ml[1]) & (points[:, 1] <= mh[1])
    localpts = megaax.scatter(points[local, 0], points[local, 1], s=2, c=np.asarray(colors)[local], alpha=0.17, lw=0, rasterized=True, zorder=1)
    localpts.set_clip_path(fulltri)
    mcont = megaax.contour(mxx, myy, mz, levels=5, colors='#9CACB9', linewidths=0.55, alpha=0.38, zorder=2)
    mcont.set_clip_path(fulltri)
    minmask = (mxx >= 0.5) & (myy >= (1 - mxx) / np.sqrt(3))
    shade = megaax.contourf(mxx, myy, minmask.astype(float), levels=[0.5, 1.5], colors=['#F0D6D8'], alpha=0.30, zorder=0)
    shade.set_clip_path(fulltri)
    megaax.plot(mx, (1 - mx) / np.sqrt(3), color=P['north'], lw=0.6, ls='--', zorder=3)
    msizes = 16 + 22 * (mega.pop_2025.to_numpy() - 1e7) / (mega.pop_2025.max() - 1e7)
    megaax.scatter(mp[:, 0], mp[:, 1], s=msizes, c=[MC[code_idx[k]] for k in mega.mode_code], ec='#000000', lw=0.65, zorder=5)
    for name, target in [('Manila', (0.425, 0.60)), ('São Paulo', (0.525, 0.725)), ('New Delhi', (0.325, 0.85)), ('Jakarta', (0.80, 0.125))]:
        selected = mega.city_name.eq(name)
        q = mp[selected][0]
        value = c.loc[c.city.eq(mega.loc[selected, 'city'].iloc[0]), 'gciri'].iloc[0]
        megaax.annotate(f'{name} ({value:.1f})', q, xytext=target, textcoords='axes fraction', ha='center', va='center', fontsize=5.0, color=MC_EDGE[code_idx[mega.loc[selected, 'mode_code'].iloc[0]]], bbox={'boxstyle': 'round,pad=.12', 'fc': 'white', 'ec': 'none', 'lw': 0, 'alpha': 0.97}, arrowprops={'arrowstyle': '-', 'color': '#000000', 'lw': 0.5}, zorder=8)
    megaax.set(xlim=(ml[0], mh[0]), ylim=(ml[1], mh[1]), xticks=[], yticks=[])
    megaax.text(0.5, 1.05, 'Megacity bottleneck zoom', transform=megaax.transAxes, fontsize=5.5, fontweight='bold', ha='center', va='bottom')
    for spine in megaax.spines.values():
        spine.set_visible(True)
        spine.set_color(P['north'])
        spine.set_linewidth(0.85)
        spine.set_linestyle('--')
    b.add_patch(Rectangle(ml, *(mh - ml), fc='none', ec=P['north'], lw=0.75, ls='--', zorder=13))
    for q, corner in [(np.array([ml[0], mh[1]]), (0, 1)), (np.array([ml[0], ml[1]]), (0, 0))]:
        fig.add_artist(ConnectionPatch(xyA=q, coordsA=b.transData, xyB=corner, coordsB=megaax.transAxes, color=P['north'], lw=0.5, ls='--', zorder=3))

    # c: EXPANDED 16-row P1-P6 shares linking Global/North-South, Regions, Geographic Typologies, AND Scale Regimes!
    scale_order = ['Small (<1M)', 'Sweet-spot (1–5M)', 'Large/Mega (≥5M)']
    scale_disp = {'Small (<1M)': 'Small (<1M)', 'Sweet-spot (1–5M)': 'Mid-large (1–5M)', 'Large/Mega (≥5M)': 'Large/Mega (≥5M)'}
    geo_order = ['Coastal', 'Inland plains', 'Highland (>=500m)', 'Riverine lowland']
    geo_disp = {'Coastal': 'Coastal', 'Inland plains': 'Inland plains', 'Highland (>=500m)': 'Highland', 'Riverine lowland': 'Riverine lowl.'}
    n_mask = c.income_group.eq(INCOMES[0])
    s_mask = c.income_group.notna() & ~n_mask
    groups = (
        [('Global', c), ('Global North', c[n_mask]), ('Global South', c[s_mask])]
        + [(name, c[c.region_group.eq(r)]) for r, name in zip(REGIONS, RLABEL)]
        + [(geo_disp[g], c[c.geo_type.eq(g)]) for g in geo_order]
        + [(scale_disp[sc], c[c.scale_regime.eq(sc)]) for sc in scale_order]
    )

    compax = axis_mm(fig, [99, 13, 30, 81], (W, H))
    tag_mm(fig, 81, 102, 'c')
    left = np.zeros(len(groups))
    comp = []
    for j, code in enumerate(codes):
        vals = np.array([100 * d.mode_code.eq(code).mean() for _, d in groups])
        compax.barh(range(len(groups)), vals, left=left, height=0.68, color=MC[j], ec='white', lw=0.3)
        for i, v in enumerate(vals):
            if v >= 16:
                compax.text(left[i] + v / 2, i, f'{v:.0f}', ha='center', va='center', fontsize=5.4, color=fpv.contrast_text(MC[j]))
        left += vals
        for i, (name, d) in enumerate(groups):
            comp.append({'group': name, 'mode_code': code, 'share_pct': float(vals[i]), 'n': len(d)})
    for sep in [2.5, 8.5, 12.5]:
        compax.axhline(sep, color='#000000', lw=0.5, ls='--')
    compax.set(xlim=(0, 100), ylim=(len(groups) - 0.4, -0.6), yticks=range(len(groups)), yticklabels=[name for name, _ in groups], xticks=[0, 50, 100], xlabel='Cities (%)')
    clean_ax(compax)
    compax.tick_params(labelsize=5.4, length=1.5)
    compax.legend(
        [Rectangle((0, 0), 1, 1, fc=MC[i]) for i in range(6)],
        [f'P{i + 1}' for i in range(6)],
        loc='lower center',
        bbox_to_anchor=(0.45, 1.015),
        ncol=6,
        frameon=False,
        fontsize=5.0,
        columnspacing=0.45,
        handlelength=0.75,
        handletextpad=0.2,
    )

    # d: Six mode pure-capacity profiles + mean GCIRI + explicit capacity legend directly above.
    dax = axis_mm(fig, [134, 13, 46, 81], (W, H))
    tag_mm(fig, 132, 102, 'd')
    dax.axis('off')
    dax.set(xlim=(0, 1), ylim=(6.3, -0.25))
    names = ['Balanced high', 'Imbalanced / low-hazard', 'Bottleneck trans.', 'Mixed transition', 'Concentrated low', 'Compound low']
    policies = ['Maintain strengths', 'Close latent capacity lags', 'Fix one lag dimension', 'Synchronize capacities', 'Target critical gap', 'Build basic lifelines']
    rows = []
    dax.legend(
        [Line2D([], [], color=col, lw=2.4) for col in CC],
        ['Absorption', 'Response', 'Restoration'],
        loc='lower left',
        bbox_to_anchor=(0.0, 1.01),
        ncol=3,
        frameon=False,
        fontsize=4.9,
        columnspacing=0.55,
        handlelength=0.9,
        handletextpad=0.25,
    )
    dax.text(0.97, -0.22, 'GCIRI', ha='right', fontsize=5.6)
    for i, (code, row) in enumerate(profiles.iterrows()):
        part = c[c.mode_code.eq(code)]
        pop = 100 * part.pop_2025.sum() / c.pop_2025.sum()
        dax.add_patch(Rectangle((0, i), 0.025, 0.87, fc=MC[i], ec='none'))
        dax.hlines(i + 0.94, 0, 1, color='#8C969E', lw=0.45)
        dax.text(0.05, i + 0.02, f'P{i + 1}', fontsize=6.0, fontweight='bold', color=MC_EDGE[i], va='top', gid='mode_code')
        dax.text(0.16, i + 0.02, names[i], fontsize=5.8, color='#000000', va='top')
        dax.text(0.97, i + 0.44, f'{row.gciri:.1f}', ha='right', va='center', fontsize=6.2)
        dax.text(0.05, i + 0.88, policies[i], fontsize=4.6, color='#000000', va='bottom')
        for j, (col, color) in enumerate(zip(CAPS, CC)):
            y = i + 0.30 + j * 0.16
            dax.hlines(y, 0.06, 0.79, color='#E6ECEF', lw=3.2)
            dax.hlines(y, 0.06, 0.06 + 0.73 * row[col] / 100, color=color, lw=3.2)
        rows.append({'mode_code': code, 'city_count': len(part), 'population_share_pct': pop, **row.to_dict(), 'priority': policies[i]})
    for v in [0, 50, 100]:
        dax.text(0.06 + 0.73 * v / 100, 6.08, str(v), ha='center', fontsize=5.3)
    dax.text(0.425, 6.29, 'Foundational capacity strength', ha='center', fontsize=5.6)

    source('fig5_country_portfolios', p)
    source('fig5_profiles', pd.DataFrame(rows))
    source('fig5_group_compositions', pd.DataFrame(comp))
    source('fig5_compositional_covariance', pd.DataFrame(ellipse_rows))
    source('fig5_city_composition', c[['city', 'mode_code'] + CAPS].assign(x=points[:, 0], y=points[:, 1]))
    add_zoom_system(fig, a, c, 'mode')

    fig._geometry_audit = {'redesigned_epoch40': True, 'typology_and_scale_linked_5c': True, 'admin1_zoom_borders': True, 'uniform_city_dots': True}
    export(fig, 'fig5_fpv_v2', c, 'Six resilience modes linked across regions, geographic city typologies, and population scale regimes. Normal black administrative boundaries and provincial zoom boundaries accompany P1–P6 ternary structure and typology-informed planning priorities.')


if __name__ == '__main__':
    render()

"""Weakest capacities across regions, population scale, and within-country demeaned city typologies (Fig. 4 / fig4_fpv_v2)."""
from common import *
import matplotlib.patheffects as pe

TYPO_COLORS = {
    'Coastal': '#4C7A99',
    'Inland plains': '#B57E48',
    'Highland (>=500m)': '#746296',
    'Riverine lowland': '#C4646C',
}
TYPO_LABELS = {
    'Coastal': 'Coastal (n=845)',
    'Inland plains': 'Inland plains (n=1,397)',
    'Highland (>=500m)': 'Highland ≥500m (n=1,291)',
    'Riverine lowland': 'Riverine lowland (n=2,329)',
}


def render():
    c = data()
    W, H = 183, 204
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    fig._panel_count = 5

    # a: Global weakest pure capacity map with normal black borders, Admin-1 zoom polygons, and clean 4-item legend.
    a = map_mm(fig, [10, 130, 166, 66], c)
    tag_mm(fig, 2.5, 200, 'a')
    modal = c.groupby('iso3').weakest_dimension.agg(lambda v: v.value_counts().index[0]).to_dict()
    categorical_country(a, c, modal, dict(zip(['absorptive', 'response', 'restorative'], CC)))
    cities_map(a, c, 'weak')
    mega = c[c.pop_2025.ge(1e7)].copy()
    rings = a.scatter(mega.lon, mega.lat, s=11, fc='none', ec='#000000', lw=0.55, transform=ccrs.PlateCarree(), zorder=4)
    a._city_artists.append(rings)

    legend_ax = axis_mm(fig, [10, 121.5, 166, 5])
    legend_ax.axis('off')
    legend_ax.legend(
        [Line2D([], [], marker='o', ls='none', color=col, ms=3.4) for col in CC]
        + [Line2D([], [], marker='o', ls='none', mfc='none', mec='#000000', ms=4.0)],
        ['Absorption', 'Response', 'Restoration', 'Megacity (≥10M)'],
        loc='center',
        ncol=4,
        frameon=False,
        fontsize=5.6,
        columnspacing=1.2,
        handlelength=1.0,
        handletextpad=0.35,
    )

    # b: Compact grid of 7 Regional Donut/Ring charts (Global + 6 macro-regions; no clunky 0-90 lines or n= counts).
    reg = c.groupby('region_group').weakest_dimension.value_counts(normalize=True).unstack().reindex(REGIONS)[['absorptive', 'response', 'restorative']] * 100
    order = reg.restorative.sort_values(ascending=False).index.tolist()
    donut_groups = [('Global', c)] + [(RLABEL[REGIONS.index(r)], c[c.region_group.eq(r)]) for r in order]
    tag_mm(fig, 2.5, 118, 'b')
    positions = [
        (8.5, 95.5), (26.5, 95.5), (44.5, 95.5), (62.5, 95.5),
        (17.5, 71.5), (35.5, 71.5), (53.5, 71.5),
    ]
    for (name, g), (x0, y0) in zip(donut_groups, positions):
        vals = np.array([100 * g.weakest_dimension.eq(k).mean() for k in ['absorptive', 'response', 'restorative']])
        dom_idx = int(np.argmax(vals))
        dax = axis_mm(fig, [x0, y0, 17.4, 17.4], (W, H))
        dax.pie(vals, colors=CC, startangle=90, counterclock=False, wedgeprops={'width': 0.36, 'edgecolor': 'white', 'linewidth': 0.45})
        dax.text(0, 0, f'{vals[dom_idx]:.0f}%', ha='center', va='center', fontsize=6.4, fontweight='bold', color=CC_EDGE[dom_idx], gid='preserve_color')
        dax.set(aspect='equal')
        dax.axis('off')
        text_mm(fig, x0 + 8.7, y0 - 0.8, name, (W, H), ha='center', va='top', fontsize=5.5)
    text_mm(fig, 44.2, 65.8, 'Share of cities with each weakest capacity', (W, H), ha='center', va='top', fontsize=5.3)

    # c: Stretched 8 fine population bins stacked bars (Y-axis strictly aligned with panel e at x0 = 92 mm).
    names8 = ['0.1–0.2', '0.2–0.3', '0.3–0.5', '0.5–1', '1–2', '2–5', '5–10', '≥10']
    c['size_bin8'] = pd.cut(c.pop_2025, [1e5, 2e5, 3e5, 5e5, 1e6, 2e6, 5e6, 1e7, np.inf], right=False, labels=names8)
    grp8 = c.groupby('size_bin8', observed=True)
    shares8 = grp8.weakest_dimension.value_counts(normalize=True).unstack()[['absorptive', 'response', 'restorative']] * 100
    counts8 = grp8.size()

    ax = axis_mm(fig, [92, 73, 86, 39], (W, H))
    tag_mm(fig, 81, 118, 'c')
    base = np.zeros(len(names8))
    for j, col in enumerate(CC):
        vals = shares8.iloc[:, j].values
        ax.bar(range(len(names8)), vals, bottom=base, width=0.64, color=col, ec='white', lw=0.45, zorder=3)
        for i, v in enumerate(vals):
            if v >= 13:
                ax.text(i, base[i] + v / 2, f'{v:.1f}' if (i == len(names8) - 1 and j == 0) else f'{v:.0f}', ha='center', va='center', fontsize=5.4, color='#FFFFFF', gid='white_text', zorder=4)
        base += vals
    ax.set(xlim=(-0.55, len(names8) - 0.45), ylim=(0, 103), yticks=[0, 50, 100], xticks=range(len(names8)), xticklabels=names8, xlabel='City population (millions)', ylabel='Weakest capacity share (%)')
    clean_ax(ax)
    ax.tick_params(labelsize=5.5)
    ax.legend(
        [Rectangle((0, 0), 1, 1, fc=col) for col in CC],
        ['Absorption weakest', 'Response weakest', 'Restoration weakest'],
        loc='lower center',
        bbox_to_anchor=(0.5, 1.02),
        ncol=3,
        frameon=False,
        fontsize=5.2,
        columnspacing=0.9,
        handlelength=1.0,
        handletextpad=0.3,
    )

    # d: 8-bin population-weighted capacity curves showing 1–2M crossover (left-aligned with b at x0 = 12 mm).
    d = axis_mm(fig, [12, 12, 68, 40], (W, H))
    tag_mm(fig, 2.5, 57, 'd')
    rng = np.random.default_rng(20261113)
    bootrows = []
    means = []
    replicates = []
    for name in names8:
        g = c[c.size_bin8.eq(name)]
        w = g.pop_2025.to_numpy()
        vals = g[CAPS + ['gciri']].to_numpy()
        indices = rng.integers(0, len(g), size=(300, len(g)))
        rep = (vals[indices] * w[indices][..., None]).sum(1) / w[indices].sum(1)[:, None]
        mean = np.average(vals, axis=0, weights=w)
        qs = np.quantile(rep, [0.025, 0.975], axis=0)
        means.append(mean)
        replicates.append(rep)
        for j, col in enumerate(CAPS + ['gciri']):
            bootrows.append({'size_bin': name, 'capacity': col, 'mean': mean[j], 'n': len(g), 'bootstrap_p025': qs[0, j], 'bootstrap_p975': qs[1, j], 'weighting': 'population'})
    means = np.asarray(means)
    ensemble = np.stack(replicates)
    for j, (col, color) in enumerate(zip(CAPS, CC)):
        for k in range(20):
            d.plot(range(len(names8)), ensemble[:, k, j], color=color, lw=0.40, alpha=0.16)
        d.plot(range(len(names8)), means[:, j], color=color, marker='o', ms=3.1, mec='white', mew=0.5, lw=1.7, ls='-')
    d.axvspan(3.7, 5.3, color='#E6EEF4', alpha=0.65, zorder=0)
    d.text(4.5, 69.5, 'Crossover (1–5M)', ha='center', fontsize=5.1, color='#355973')
    d.set(ylim=(32, 72.5), xlim=(-0.25, len(names8) - 0.75), xticks=range(len(names8)), xticklabels=names8, yticks=[35, 45, 55, 65], xlabel='City population (millions)', ylabel='Capacity score')
    clean_ax(d)
    d.tick_params(labelsize=5.4)
    d.legend(
        handles=[Line2D([0], [0], color=col, lw=1.8, label=lbl) for col, lbl in zip(CC, list(CNAME))],
        loc='lower left',
        bbox_to_anchor=(0.0, 1.02),
        fontsize=4.9,
        ncol=3,
        frameon=False,
        handlelength=1.1,
        columnspacing=0.7,
        handletextpad=0.3,
    )

    # e: Within-country demeaned GCIRI across 127 multi-city countries (5,819 cities), resolving Simpson's paradox.
    e = axis_mm(fig, [92, 12, 86, 40], (W, H))
    tag_mm(fig, 81, 57, 'e')
    bins7 = [1e5, 2.5e5, 5e5, 1e6, 2.5e6, 5e6, 1e7, np.inf]
    labels7 = ['0.1–0.25', '0.25–0.5', '0.5–1', '1–2.5', '2.5–5', '5–10', '≥10']
    c_mc = c[c.groupby('iso3')['gciri'].transform('size') >= 3].copy()
    c_mc['gciri_dm'] = c_mc['gciri'] - c_mc.groupby('iso3')['gciri'].transform('mean')
    c_mc['size_bin7'] = pd.cut(c_mc.pop_2025, bins7, right=False, labels=labels7)
    c['size_bin7'] = pd.cut(c.pop_2025, bins7, right=False, labels=labels7)
    typo_rows = []
    e.axhspan(-6.8, 0, color='#F8ECEE', alpha=0.35, zorder=0)
    e.axhline(0, color='#667582', lw=0.75, ls='--', zorder=1)
    e.text(6.15, -0.45, 'Country mean', ha='right', va='top', fontsize=4.6, color='#556572')
    e.text(0.0, 10.1, 'Within-country scale gains', ha='left', va='top', fontsize=4.8, color='#355973')
    e.text(6.15, -6.1, 'Riverine lowlands lag country mean below 2.5M', ha='right', va='bottom', fontsize=4.6, color='#9A3D45')

    leg_handles_e = []
    typo_disp = {
        'Coastal': 'Coastal',
        'Inland plains': 'Inland plains',
        'Highland (>=500m)': 'Highland ≥500m',
        'Riverine lowland': 'Riverine lowland',
    }
    for gt in ['Coastal', 'Inland plains', 'Highland (>=500m)', 'Riverine lowland']:
        sub_mc = c_mc[c_mc.geo_type.eq(gt)]
        sub_all = c[c.geo_type.eq(gt)]
        xs, ys, ns = [], [], []
        for idx, b in enumerate(labels7):
            g_mc = sub_mc[sub_mc.size_bin7.eq(b)]
            g_all = sub_all[sub_all.size_bin7.eq(b)]
            if len(g_mc):
                typo_rows.append({
                    'geo_type': gt,
                    'size_bin': b,
                    'n_mc': len(g_mc),
                    'n_all': len(g_all),
                    'mean_gciri_dm': float(g_mc.gciri_dm.mean()),
                    'mean_gciri': float(g_all.gciri.mean()) if len(g_all) else float('nan'),
                    'pop_weighted_gciri': float(weighted_mean(g_all)) if len(g_all) else float('nan'),
                    'mean_abs': float(g_mc.absorptive_strength.mean()),
                    'mean_rest': float(g_mc.restorative_strength.mean()),
                    'mean_rc': float(g_mc.r_ph_city.mean()),
                })
            if len(g_mc) >= 8:
                xs.append(idx)
                ys.append(float(g_mc.gciri_dm.mean()))
                ns.append(len(g_mc))
        col = TYPO_COLORS[gt]
        e.plot(xs, ys, color=col, lw=1.6, marker='o', ms=3.0, mec='white', mew=0.45, zorder=4)
        leg_handles_e.append(Line2D([0], [0], color=col, lw=1.8, label=f'{typo_disp[gt]} (n={len(sub_mc):,})'))

    e.set(xlim=(-0.25, 6.25), ylim=(-6.8, 10.8), xticks=range(7), xticklabels=labels7, yticks=[-5, 0, 5, 10], xlabel='City population (millions)', ylabel='GCIRI vs. country mean (pts)')
    clean_ax(e)
    e.tick_params(labelsize=5.4)
    e.legend(handles=leg_handles_e, loc='lower left', bbox_to_anchor=(0.0, 1.02), ncol=2, frameon=False, fontsize=4.8, columnspacing=0.6, handlelength=1.1, handletextpad=0.3)

    source('fig4_region_shares', reg.reset_index())
    source('fig4_size_shares', shares8.reset_index().assign(n=counts8.values))
    source('fig4_size_capacities', pd.DataFrame(means[:, :3], columns=CAPS).assign(size_bin=names8, n=counts8.values))
    source('fig4_size_bootstrap', pd.DataFrame(bootrows))
    source('fig4_typology_sweet_spot', pd.DataFrame(typo_rows))

    add_zoom_system(fig, a, c, 'weak')
    fig._geometry_audit = {'redesigned_epoch40': True, 'compact_donut_grid_4b': True, 'eight_bin_clean_bars_4c': True, 'typology_sweet_spot_4e': True, 'within_country_demeaned_4e': True, 'admin1_zoom_borders': True, 'uniform_city_dots': True}
    export(fig, 'fig4_fpv_v2', c, 'Capacity bottlenecks across regions, eight city-size bins, and four within-country demeaned geographic city typologies. Normal black administrative borders and provincial zoom lines accompany compact regional donuts, ribbon-free size bars, capacity crossover trajectories, and within-country typology trajectories across population classes.')


if __name__ == '__main__':
    render()

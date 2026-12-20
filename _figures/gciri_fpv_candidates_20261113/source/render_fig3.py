"""Income differences expose concentrated resilience deficits (Fig. 3 / fig3_fpv_v2)."""
import os, sys, shutil
os.environ['FPV_RAMP'] = sys.argv[1] if len(sys.argv) > 1 else 'rose_slate'
from common import *


def display_country_name(name: str) -> str:
    return (
        name.replace('Democratic Republic of the Congo', 'DR Congo')
        .replace('México', 'Mexico')
    )


def render():
    c = data()
    fig = plt.figure(figsize=(183 / 25.4, 184 / 25.4))
    fig._panel_count = 4

    # a: map (normal black borders, uniform city dots) + 18-country ranked table with full names & scores.
    a = map_mm(fig, [9, 117, 118, 60], c, True, wash_alpha=0.90)
    tag_mm(fig, 2.5, 181, 'a')
    a.set_aspect('equal')
    a._city_alpha = 0.90
    cities_map(a, c, 'tier')

    grouped = []
    for iso, g in c.groupby('iso3'):
        if len(g) >= 3:
            grouped.append({
                'iso3': iso,
                'n': len(g),
                'pop': g.pop_2025.sum(),
                'gciri': weighted_mean(g),
                'lon': np.average(g.lon, weights=g.pop_2025),
                'lat': np.average(g.lat, weights=g.pop_2025),
                'low': g.gciri.lt(40).mean() * 100,
                'mid': g.gciri.between(40, 70, inclusive='left').mean() * 100,
                'high': g.gciri.ge(70).mean() * 100,
                'country': display_country_name(g.country_name.iloc[0]),
            })
    rank = pd.DataFrame(grouped).nlargest(18, 'pop').sort_values('gciri', ascending=False).reset_index(drop=True)
    rank['rank'] = range(1, 19)

    a.apply_aspect()
    pc = ccrs.PlateCarree()
    orig = a.projection.transform_points(pc, rank.lon.values, rank.lat.values)[:, :2]
    xy = a.transData.transform(orig)
    offset = xy.copy()
    offshore = {
        'TUR': (20, 42), 'EGY': (28, 20), 'IRN': (58, 29), 'PAK': (62, 17),
        'IND': (76, 5), 'BGD': (92, 9), 'CHN': (127, 39), 'KOR': (140, 50),
        'JPN': (154, 38), 'VNM': (117, 10), 'PHL': (137, 14), 'IDN': (125, -16),
    }
    for i, row in rank.iterrows():
        if row.iso3 in offshore:
            offset[i] = a.transData.transform(a.projection.transform_point(*offshore[row.iso3], pc))
    for _ in range(90):
        for i in range(18):
            for j in range(i):
                v = offset[i] - offset[j]
                dist = np.linalg.norm(v)
                if dist < 17:
                    u = v / (dist or 1)
                    if dist == 0:
                        u = np.array([0.7, 0.7])
                    delta = u * (17 - dist) * 0.52
                    offset[i] += delta
                    offset[j] -= delta
    points = a.transData.inverted().transform(offset)
    import matplotlib.patheffects as pe
    for i, (x, y) in enumerate(points):
        leader, = a.plot([orig[i, 0], x], [orig[i, 1], y], color=P['ink'], lw=0.6, zorder=5)
        leader.set_path_effects([pe.Stroke(linewidth=1.4, foreground='white'), pe.Normal()])
        a.scatter(orig[i, 0], orig[i, 1], s=3, color=P['ink'], zorder=5)
        a.text(x, y, str(i + 1), fontsize=5.2, ha='center', va='center', color='white', bbox={'boxstyle': 'circle,pad=.12', 'fc': P['ink'], 'ec': 'white', 'lw': 0.2}, zorder=6)

    a.apply_aspect()
    mpos = a.get_position()
    table = axis_mm(fig, [130, mpos.y0 * 184, 50, mpos.height * 184])
    table.axis('off')
    table.set(xlim=(0, 1), ylim=(18.8, -1.2))
    table.hlines([-0.55, 18.25], 0, 1, color='#000000', lw=0.55)
    # Explicit 3-tier resilience legend directly ABOVE the stacked tier bar column.
    table.legend(
        handles=[
            Rectangle((0, 0), 1, 1, fc=TIER_COLORS[0], label='Low (<40)'),
            Rectangle((0, 0), 1, 1, fc=TIER_COLORS[1], label='Transition (40–70)'),
            Rectangle((0, 0), 1, 1, fc=TIER_COLORS[2], label='High (≥70)'),
        ],
        loc='lower left',
        bbox_to_anchor=(0.0, 1.01),
        ncol=3,
        frameon=False,
        fontsize=4.9,
        columnspacing=0.6,
        handlelength=0.9,
        handletextpad=0.25,
    )
    table.text(0.00, -0.85, 'Rank Country (GCIRI)', fontsize=5.3, ha='left')
    table.text(0.76, -0.85, 'City tier share (%)', fontsize=5.3, ha='center')
    for i, row in rank.iterrows():
        table.axhspan(i - 0.45, i + 0.45, color='#F8FAFB' if i % 2 == 0 else 'white', zorder=0)
        table.text(0.00, i, f'{i + 1} {row.country} ({row.gciri:.1f})', fontsize=5.0, va='center')
        left = 0.54
        for v, col, edge in zip([row.low, row.mid, row.high], TIER_COLORS, TIER_EDGES):
            w_bar = v * 0.0044
            table.barh(i, w_bar, left=left, height=0.64, color=col, ec=edge, lw=0.25)
            if v >= 18:
                table.text(left + w_bar / 2, i, f'{v:.0f}%', ha='center', va='center', fontsize=4.3, fontweight='bold', color='#FFFFFF', gid='white_text', zorder=5)
            left += w_bar
        table.add_patch(Rectangle((0.54, i - 0.32), 0.44, 0.64, fc='none', ec='#AAB5BA', lw=0.35))

    # b: 4 World Bank country income groups — Y-axis strictly aligned with panel c (x0 = 21 mm, x1 = 80.5 mm).
    b = axis_mm(fig, [21, 70.5, 61, 39.5])
    tag_mm(fig, 2.5, 115, 'b')
    means = c.groupby('income_group').gciri.mean().reindex(INCOMES)
    inc = []
    for j, (gname, v) in enumerate(means.items()):
        g = c[c.income_group.eq(gname)]
        grid = np.linspace(0, 100, 250)
        density = gaussian_kde(g.gciri)(grid)
        density = density / density.max() * 0.34
        b.fill_betweenx(grid, j - 0.28, j - 0.28 + density, color=IC[j], alpha=0.65, lw=0.4)
        q = g.gciri.quantile([0.1, 0.25, 0.5, 0.75, 0.9])
        b.vlines(j + 0.14, q.loc[0.1], q.loc[0.9], color=IC[j], lw=0.7)
        b.vlines(j + 0.14, q.loc[0.25], q.loc[0.75], color=IC[j], lw=4.2, alpha=0.85)
        b.scatter(j + 0.14, v, s=16, fc='#000000', ec='white', lw=0.6, zorder=6)
        b.text(j + 0.14, max(q.loc[0.9] + 3, v + 5), f'{v:.1f}', ha='center', va='bottom', fontsize=5.6)
        inc.append({'income_group': gname, 'n': len(g), 'population_pct': 100 * g.pop_2025.sum() / c.pop_2025.sum(), 'gciri': v, **g[CAPS].mean().to_dict()})
    b.set(
        ylim=(0, 108),
        xlim=(-0.5, 3.5),
        xticks=range(4),
        xticklabels=['High\nincome', 'Upper-\nmiddle', 'Lower-\nmiddle', 'Low\nincome'],
        yticks=[0, 40, 70, 100],
        xlabel='World Bank country income group',
        ylabel='City GCIRI score',
    )
    clean_ax(b)
    b.tick_params(labelsize=5.7)
    b.legend(
        handles=[
            Line2D([0], [0], color='#5882A6', lw=3.2, label='IQR (25th–75th)'),
            Line2D([0], [0], marker='o', ls='none', mfc='#000000', mec='white', ms=3.6, label='Mean'),
        ],
        loc='lower left',
        bbox_to_anchor=(-0.02, 1.02),
        ncol=2,
        frameon=False,
        fontsize=4.9,
        columnspacing=0.8,
        handlelength=1.0,
        handletextpad=0.3,
    )

    # c: 4 Country income groups only (spanning x0=21 to x1=80.5 mm, matching panel b; numeric right table removed).
    n = c.income_group.eq(INCOMES[0])
    s = c.income_group.notna() & ~n
    d = axis_mm(fig, [21, 14, 61, 41.5])
    tag_mm(fig, 2.5, 57, 'c')
    all_frames = [c[c.income_group.eq(g)] for g in INCOMES] + [c[n], c[s]]
    all_labels = ['High income', 'Upper-mid.', 'Lower-mid.', 'Low income', 'Global North', 'Global South']
    plot_labels = all_labels[:4]
    rows = []
    for i, g in enumerate(all_frames):
        vals = g[CAPS].mean().values
        if i < 4 and i % 2 == 0:
            d.axhspan(i - 0.5, i + 0.5, color='#F4F7F9', zorder=0)
        for j, (col, color, mark) in enumerate(zip(CAPS, CC, ['o', '^', 's'])):
            v = vals[j]
            q = g[col].quantile([0.25, 0.75])
            if i < 4:
                y = i + [-0.24, 0, 0.24][j]
                d.plot(q.values, [y, y], color=color, alpha=0.35, lw=3.0, solid_capstyle='round')
                d.scatter(v, y, marker=mark, s=28, fc=color, ec='white', lw=0.55, zorder=5)
            rows.append({'group': all_labels[i], 'capacity': col, 'mean': v, 'n': len(g), 'q25': q.iloc[0], 'q75': q.iloc[1]})
    d.set(xlim=(0, 100), ylim=(3.6, -0.6), yticks=range(4), yticklabels=plot_labels, xticks=[0, 50, 100], xlabel='Foundational capacity strength')
    clean_ax(d)
    d.tick_params(labelsize=5.5)
    d.legend(
        [Line2D([], [], marker=m, ls='none', color=v, ms=3.4) for v, m in zip(CC, ['o', '^', 's'])],
        ['Absorption', 'Response', 'Restoration'],
        loc='lower left',
        bbox_to_anchor=(-0.02, 1.03),
        ncol=3,
        frameon=False,
        fontsize=4.9,
        columnspacing=0.8,
        handlelength=0.9,
        handletextpad=0.3,
    )

    # d: Expanded 10x4 (Region + Geographic City Typology) × Country Income Group heatmap of Low-resilience (<40 pts) city incidence.
    e = axis_mm(fig, [103, 14, 75, 86])
    tag_mm(fig, 86, 113, 'd')
    geo_specs = [
        ('Coastal', 'Coastal'),
        ('Inland plains', 'Inland\nplains'),
        ('Highland (>=500m)', 'Highland\n(≥500m)'),
        ('Riverine lowland', 'Riverine\nlowl.'),
    ]
    row_groups = [(r, c[c.region_group.eq(r)]) for r in REGIONS] + [(gt, c[c.geo_type.eq(gt)]) for gt, _ in geo_specs]
    row_labels_d = ['Europe', 'Oceania', 'Americas', 'E & SE\nAsia', 'Africa', 'S, C & W\nAsia'] + [lbl for _, lbl in geo_specs]
    n_rows = len(row_groups)
    matrix = np.full((n_rows, 4), np.nan)
    counts = np.zeros((n_rows, 4), int)
    row_low = []
    inclow = []
    for i, (rname, grp_df) in enumerate(row_groups):
        allgrp = grp_df[grp_df.income_group.notna()]
        row_low.append(100 * np.average(allgrp.gciri.lt(40), weights=allgrp.pop_2025))
        for j, gname in enumerate(INCOMES):
            g = grp_df[grp_df.income_group.eq(gname)]
            counts[i, j] = len(g)
            if len(g):
                matrix[i, j] = 100 * g.gciri.lt(40).mean()
                v = matrix[i, j]
                e.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc=CMAP_DEFICIT_HEAT(NORM(v)), ec='white', lw=1.0))
                e.text(j, i, f'{v:.1f}%', ha='center', va='center', fontsize=6.9, fontweight='bold', color='#FFFFFF', gid='white_text')
            else:
                matplotlib.rcParams['hatch.color'] = '#8C9BA8'
                matplotlib.rcParams['hatch.linewidth'] = 0.75
                tile = Rectangle((j - 0.5, i - 0.5), 1, 1, fc='#EEF2F6', ec='white', hatch='///', lw=1.0)
                tile._hatch_color = to_rgb('#8C9BA8') + (1,)
                e.add_patch(tile)
                e.add_patch(Rectangle((j - 0.48, i - 0.48), 0.96, 0.96, fc='none', ec='#CBD4DC', lw=0.5))

    e.axhline(5.5, color='#000000', lw=0.75, ls='--', zorder=5)
    for gname in INCOMES:
        g = c[c.income_group.eq(gname)]
        inclow.append(100 * np.average(g.gciri.lt(40), weights=g.pop_2025))
    e.set(
        xlim=(-0.5, 3.5),
        ylim=(n_rows - 0.5, -0.5),
        xticks=range(4),
        xticklabels=['High\nincome', 'Upper-\nmiddle', 'Lower-\nmiddle', 'Low\nincome'],
        yticks=range(n_rows),
        yticklabels=row_labels_d,
        xlabel='World Bank country income group',
    )
    e.tick_params(axis='x', labelsize=6.0, length=0, pad=2)
    e.tick_params(axis='y', labelsize=5.6, length=0, pad=1.8)
    cb_d = axis_mm(fig, [104, 104.5, 42, 2.2])
    fpv.smooth_colorbar(fig, cb_d, CMAP_DEFICIT_HEAT, NORM, [0, 50, 100], label=None, fontsize=4.8)
    text_mm(fig, 125, 109.2, f'Low-tier city share (<40 pts, %; global {100 * c.gciri.lt(40).mean():.1f}%)', ha='center', fontsize=5.0)
    hatch_leg = axis_mm(fig, [150, 103.5, 29, 4.5])
    hatch_leg.axis('off')
    hatch_leg.legend(
        handles=[Rectangle((0, 0), 1, 1, fc='#EEF2F6', ec='#CBD4DC', hatch='///', lw=0.5, label='No cities in stratum')],
        loc='center left',
        frameon=False,
        fontsize=4.7,
        handlelength=1.2,
        handletextpad=0.35,
    )

    row_keys = [r for r, _ in row_groups]
    source('fig3_country_rank', rank)
    source('fig3_income_summary', pd.DataFrame(inc))
    source('fig3_capacity_groups', pd.DataFrame(rows))
    source('fig3_low_score_matrix', pd.DataFrame(matrix, index=row_keys, columns=INCOMES).reset_index(names='stratum'))
    source('fig3_low_score_cell_counts', pd.DataFrame(counts, index=row_keys, columns=INCOMES).reset_index(names='stratum'))
    source('fig3_low_score_margins', pd.DataFrame({'stratum': row_keys, 'population_weighted_low_pct': row_low}))
    source('fig3_income_population_margin', pd.DataFrame({'income': INCOMES, 'population_weighted_low_pct': inclow}))

    fig._geometry_audit = {'full_country_names_with_scores': True, 'top_legend_above_3a_bars': True, 'removed_3b_cliff_clutter': True, 'explicit_income_vs_tier_distinction': True, 'typology_rows_in_3d': True}
    export(fig, f'fig3_{RAMP_NAME}', c, 'Country income differences expose concentrated city resilience deficits. Full country names and population-weighted GCIRI scores rank the 18 most populous multi-city nations with explicit 3-tier city legends above bars.')
    if RAMP_NAME == 'rose_slate':
        for ext in ['png', 'pdf', 'source.json']:
            shutil.copy2(OUT / f'fig3_{RAMP_NAME}.{ext}', OUT / f'fig3_fpv_v2.{ext}')


if __name__ == '__main__':
    render()

"""Multi-scale empirical alignment and multi-agent council robustness (Fig. 2 / fig6_validation_fpv_v2)."""
from common import *
import re
import sqlite3
import hashlib
from scipy.stats import pearsonr, spearmanr, t as student_t
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm, to_hex
from matplotlib.transforms import Bbox
from matplotlib.patches import FancyBboxPatch, Ellipse
from matplotlib.text import Text
import common as shared

OUT_SOURCE = OUT / "source_data"


def source(stem, frame):
    OUT_SOURCE.mkdir(parents=True, exist_ok=True)
    path = OUT_SOURCE / f"{stem}_v2.csv"
    frame.to_csv(path, index=False)
    return path.name


V = ROOT / "_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112"
VALID = ROOT / "_paper/gciri_full5862_spine_20260704/external_validation_v29_20261114"
COUNCIL = ROOT / "_figures/gciri_full5862_council_comparison_v29_20261112_220308"
LEDGER_5861 = ROOT / "_paper/gciri_full5862_spine_20260704/bilingual_draft/ucdb_r2024a_5861_validation_ledger.csv"
GPKG = ROOT / "_legacy/数据下载-cleanup-20260523/GHS-UCDB/R2024A/GHS_UCDB_GLOBE_R2024A.gpkg"

METRICS = CAPS + ["gciri"]
COLS = CC + ["#162830"]

CALLOUTS = []
LEADER_SEGMENTS = []
LEADER_ROUTE_FALLBACKS = []


def load(path):
    path = Path(path)
    if not path.exists() and path.name in ["step_03_r1.csv", "step_04_r2.csv"]:
        path = path.with_name(path.stem + "_ratings.csv.gz")
    return pd.read_csv(path)


def setup(ax):
    clean_ax(ax)
    ax.tick_params(labelsize=6.0, length=2)
    ax.xaxis.label.set_size(6.3)
    ax.yaxis.label.set_size(6.3)


def ols(ax, x, y, color):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    valid = np.isfinite(x) & np.isfinite(y)
    x = x[valid]
    y = y[valid]
    xx = np.linspace(x.min(), x.max(), 100)
    coef = np.polyfit(x, y, 1)
    pred = np.polyval(coef, xx)
    res = y - np.polyval(coef, x)
    se = np.sqrt((res @ res) / (len(x) - 2) * (1 / len(x) + (xx - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum()))
    ci = student_t.ppf(0.975, len(x) - 2) * se
    ax.fill_between(xx, pred - ci, pred + ci, color=color, alpha=0.12, lw=0)
    ax.plot(xx, pred, color=color, lw=1.05)


def segment_hits_box(p0, p1, box):
    if max(p0[0], p1[0]) < box.x0 or min(p0[0], p1[0]) > box.x1 or max(p0[1], p1[1]) < box.y0 or min(p0[1], p1[1]) > box.y1:
        return False
    return bool(box.contains(*p0) or box.contains(*p1) or MPath([p0, p1]).intersects_bbox(box, filled=False))


def segments_cross(a, b, c, d):
    def side(p, q, r):
        u = np.asarray(q) - p
        v = np.asarray(r) - p
        return float(u[0] * v[1] - u[1] * v[0])

    return side(a, b, c) * side(a, b, d) < -1e-7 and side(c, d, a) * side(c, d, b) < -1e-7


def _place_callouts(fig, ax, x, y, labels, radius, fontsize=5.8):
    from matplotlib.collections import PathCollection
    from matplotlib.patches import ConnectionPatch

    shared.normalize_fonts(fig)
    fig.canvas.draw()
    ren = fig.canvas.get_renderer()
    points = ax.transData.transform(np.c_[x, y])
    radii = np.asarray(radius) * fig.dpi / 72
    points = [Bbox.from_bounds(q[0] - r, q[1] - r, 2 * r, 2 * r) for q, r in zip(points, radii) if ax.bbox.contains(*q)]
    for art in ax.collections:
        if isinstance(art, PathCollection):
            coords = art.get_offset_transform().transform(art.get_offsets())
            rr = (np.sqrt(max(art.get_sizes(), default=4)) / 2 + 0.4) * fig.dpi / 72
            points.extend(Bbox.from_bounds(q[0] - rr, q[1] - rr, 2 * rr, 2 * rr) for q in coords if ax.bbox.contains(*q))
    obstacles = []
    for txt in fig.findobj(Text):
        if txt.get_visible() and txt.get_text().strip():
            obstacles.append((txt.get_bbox_patch().get_window_extent(ren) if txt.get_bbox_patch() else txt.get_window_extent(ren)).expanded(1.05, 1.12))
    placed = []
    for name, xx, yy, col in labels:
        target = ax.transData.transform([xx, yy])
        ann = ax.annotate(
            name,
            (xx, yy),
            xytext=(0.5, 0.5),
            textcoords="axes fraction",
            ha="center",
            va="center",
            fontsize=fontsize,
            zorder=13,
            bbox={"boxstyle": "round,pad=.10" if getattr(ax, "_phase", False) else "round,pad=.16", "fc": "white", "ec": col if getattr(ax, "_offshore", False) else "none", "lw": 0.7 if getattr(ax, "_offshore", False) else 0, "alpha": 0.94},
        )
        candidates = []
        grid = np.linspace(0.055, 0.945, 51) if getattr(ax, "_phase", False) else (np.linspace(0.06, 0.94, 37) if getattr(ax, "_offshore", False) else np.linspace(0.075, 0.925, 27))
        for fx in grid:
            for fy in grid:
                pos = ax.transAxes.transform([fx, fy])
                if getattr(ax, "_offshore", False):
                    q = ax.transData.inverted().transform(pos)
                    lon, lat = ccrs.PlateCarree().transform_point(*q, ax.projection)
                    from shapely.geometry import Point

                    if geography().geometry.contains(Point(lon, lat)).any():
                        continue
                candidates.append((np.linalg.norm(pos - target), fx, fy))
        fallback = None
        chosen = None
        for dist, fx, fy in sorted(candidates):
            ann.set_position((fx, fy))
            ann.update_positions(ren)
            ann.update_bbox_position_size(ren)
            bb = ann.get_bbox_patch().get_window_extent(ren).expanded(1.08, 1.16)
            if not ax.bbox.contains(*bb.min) or not ax.bbox.contains(*bb.max):
                continue
            if any(bb.overlaps(o) for o in obstacles + points):
                continue
            pos = ax.transAxes.transform([fx, fy])
            cross = sum(segment_hits_box(pos, target, o) for o in obstacles) + sum(segment_hits_box(p0, p1, bb) for p0, p1 in LEADER_SEGMENTS)
            if not getattr(ax, "_phase", False):
                cross += sum(segments_cross(pos, target, p0, p1) for p0, p1 in LEADER_SEGMENTS)
            if fallback is None or cross < fallback[0]:
                fallback = (cross, dist, fx, fy)
            if cross == 0:
                chosen = (fx, fy)
                break
        if chosen is None:
            assert fallback is not None, ("No collision-free callout location", name)
            cross, _, fx, fy = fallback
            chosen = (fx, fy)
            LEADER_ROUTE_FALLBACKS.append({"label": name, "hidden_intersections": int(cross)})
        fx, fy = chosen
        ann.set_position(chosen)
        ann.update_positions(ren)
        ann.update_bbox_position_size(ren)
        bb = ann.get_bbox_patch().get_window_extent(ren).expanded(1.08, 1.16)
        obstacles.append(bb)
        line = ConnectionPatch(xyA=chosen, coordsA=ax.transAxes, xyB=(xx, yy), coordsB=ax.transData, axesA=ax, axesB=ax, arrowstyle="-", color=col, lw=0.60, shrinkB=2, zorder=8, clip_on=True)
        ax.add_artist(line)
        ann._leader_artist = line
        LEADER_SEGMENTS.append((ax.transAxes.transform(chosen), target))
        placed.append(ann)
    CALLOUTS.extend(placed)
    return placed


def callouts(fig, ax, x, y, labels, radius, fontsize=5.8):
    if getattr(ax, "_phase", False):
        return _place_callouts(fig, ax, x, y, labels, radius, fontsize)
    initial = set(ax.get_children())
    counts = (len(CALLOUTS), len(LEADER_SEGMENTS), len(LEADER_ROUTE_FALLBACKS))
    labels = list(labels)
    rng = np.random.default_rng(37)
    orders = [labels] + [[labels[i] for i in rng.permutation(len(labels))] for _ in range(40)]
    for attempt, order in enumerate(orders):
        if any(v[0] == "IND" for v in order):
            order = sorted(order, key=lambda v: v[0] != "IND")
        try:
            placed = _place_callouts(fig, ax, x, y, order, radius, fontsize)
            accepted = len(LEADER_ROUTE_FALLBACKS) == counts[2]
        except AssertionError:
            accepted = False
        if accepted:
            return placed
        for artist in set(ax.get_children()) - initial:
            artist.remove()
        del CALLOUTS[counts[0] :]
        del LEADER_SEGMENTS[counts[1] :]
        del LEADER_ROUTE_FALLBACKS[counts[2] :]
    raise AssertionError("No all-direct arrangement for " + ",".join(str(v[0]) for v in labels))


def density(ax, x, y, color="#9BB5C8", alpha=0.35):
    xx = np.linspace(min(x), max(x), 55)
    yy = np.linspace(min(y), max(y), 55)
    gx, gy = np.meshgrid(xx, yy)
    z = gaussian_kde(np.vstack([x, y]))(np.vstack([gx.ravel(), gy.ravel()])).reshape(gx.shape)
    pos = z[z > 0]
    levels = np.unique(np.quantile(pos, [0.48, 0.65, 0.78, 0.89, 0.96, 1]))
    ax.contourf(gx, gy, z, levels=levels, colors=[color], alpha=alpha, zorder=0)
    ax.contour(gx, gy, z, levels=levels, colors=color, linewidths=0.45, alpha=0.65, zorder=1)


def load_ucdb_gdp():
    conn = sqlite3.connect(GPKG)
    cur = conn.cursor()
    cur.execute("PRAGMA table_info('GHS_UCDB_THEME_SOCIOECONOMIC_GLOBE_R2024A')")
    cmap = {r[1].lstrip("\ufeff"): r[1] for r in cur.fetchall()}
    df = pd.read_sql_query(
        f'SELECT "{cmap["ID_UC_G0"]}" AS ucdb_id, "{cmap["SC_GDP_SUM_2020"]}" AS gdp_sum_2020 FROM "GHS_UCDB_THEME_SOCIOECONOMIC_GLOBE_R2024A"',
        conn,
    )
    conn.close()
    df["ucdb_id"] = pd.to_numeric(df["ucdb_id"], errors="coerce").astype("Int64")
    df["gdp_sum_2020"] = pd.to_numeric(df["gdp_sum_2020"], errors="coerce")
    return df


def draw_phase_envelopes(fig, c, table):
    ids = [
        "council",
        "single_deepseek-v4-flash",
        "single_llama-4-scout-17b-16e-instruct",
        "single_doubao-seed-2-0-mini-260215",
        "single_gemini-2.5-flash-lite",
        "single_qwen-flash",
        "single_gpt-5-nano",
        "single_moonshot-v1-128k",
        "single_glm-4-flash",
    ]
    names = ["Council", "DS-V4", "Llama-4", "Doubao", "Gem-FL", "Qwen-FL", "GPT-5n", "Moonshot*", "GLM-4F"]
    baseline = load(COUNCIL / "variants/council/step_09_gciri.csv")[["city", "gciri"]].rename(columns={"gciri": "council_gciri"})
    base = c[["city", "income_group"]].merge(baseline, on="city", validate="one_to_one")
    assert len(base) == 5862
    loo = []
    source_hashes = {}
    for path in sorted((COUNCIL / "variants").glob("without_*/step_09_gciri.csv")):
        v = load(path)[["city", "gciri"]]
        q = base.merge(v, on="city", validate="one_to_one")
        q["delta"] = q.gciri - q.council_gciri
        q["variant"] = path.parent.name
        loo.append(q)
        source_hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    pooled = pd.concat(loo, ignore_index=True)
    summaries = []
    paired_counts = {}
    for i, key in enumerate(ids):
        path = COUNCIL / "variants" / key / "step_09_gciri.csv"
        v = load(path)[["city", "gciri"]]
        q = base.merge(v, on="city", validate="one_to_one")
        q["gciri"] = pd.to_numeric(q.gciri, errors="coerce")
        q = q[np.isfinite(q.gciri)].copy()
        q["delta"] = q.gciri - q.council_gciri
        paired_counts[names[i]] = len(q)
        use = pooled if i == 0 else q
        for group, mask in [("North", use.income_group.eq("High income")), ("South", use.income_group.isin(INCOMES[1:]))]:
            z = use.loc[mask, "delta"]
            qs = z.quantile([0.1, 0.25, 0.5, 0.75, 0.9])
            summaries.append(
                {
                    "rater": table.iloc[i].Rater,
                    "short_name": names[i],
                    "variant": key,
                    "cohort": group,
                    "n_paired_cities": len(q),
                    "n_cohort_cities": int(use.loc[mask, "city"].nunique()),
                    "n_pooled_observations": len(z),
                    "q10": qs.loc[0.1] if len(z) else np.nan,
                    "q25": qs.loc[0.25] if len(z) else np.nan,
                    "median": qs.loc[0.5] if len(z) else np.nan,
                    "q75": qs.loc[0.75] if len(z) else np.nan,
                    "q90": qs.loc[0.9] if len(z) else np.nan,
                    "national_indicator_spearman": table.iloc[i]["National agreement (rho)"],
                    "indicator_south_minus_north_tilt": table.iloc[i]["South tilt"],
                }
            )
    summary = pd.DataFrame(summaries)
    source("fig6_f_city_divergence", summary)

    env = axis_mm(fig, [100, 13, 75, 48])
    env.set(
        xlim=(-12, 15),
        ylim=(-0.7, 8.7),
        xticks=[-10, -5, 0, 5, 10],
        yticks=range(9),
        yticklabels=list(reversed(["Council LOO"] + names[1:])),
        xlabel="Score difference vs. council (pts)",
    )
    setup(env)
    env.tick_params(labelsize=5.8, length=1.5, pad=1.5)
    env.axvline(0, color="#8E9FA8", lw=0.6, ls="--", zorder=1)
    env.legend(
        handles=[
            Line2D([0], [0], color="#4C7A99", lw=2.5, label="North (IQR, med.)"),
            Line2D([0], [0], color="#C4646C", lw=2.5, label="South (IQR, med.)"),
        ],
        loc="lower left",
        bbox_to_anchor=(0.0, 1.02),
        ncol=2,
        frameon=False,
        fontsize=5.1,
        columnspacing=0.8,
        handlelength=1.1,
        handletextpad=0.3,
    )

    for i, name in enumerate(names):
        yy = 8 - i
        if i == 0:
            env.axhspan(yy - 0.44, yy + 0.44, color="#F7EAED", zorder=0)
        elif i % 2 == 0:
            env.axhspan(yy - 0.44, yy + 0.44, color="#F5F8FA", zorder=0)
        med = []
        for group, offset, col in [("North", 0.14, "#4C7A99"), ("South", -0.14, "#C4646C")]:
            row = summary[(summary.short_name == name) & (summary.cohort == group)].iloc[0]
            if np.isfinite(row["median"]):
                env.plot([row.q25, row.q75], [yy + offset] * 2, color=col, lw=2.4, alpha=0.68, solid_capstyle="round", zorder=3)
                env.scatter(row["median"], yy + offset, s=14, marker="D" if i == 0 else "o", color=col, ec="white", lw=0.45, zorder=5)
                med.append((row["median"], yy + offset))
        if len(med) == 2:
            env.plot([m[0] for m in med], [m[1] for m in med], color="#8A979E", lw=0.45, zorder=2)
        if not med:
            env.text(1.5, yy, "No full city GCIRI", ha="center", va="center", fontsize=5.2)

    return None, env, {"paired_city_counts": paired_counts, "source_sha256": source_hashes}


def load_anchor_filter():
    """Return normalized prompt-anchor names and predicate for strictly out-of-anchor validation."""
    anc_json = json.loads((ROOT / "_data/anchor_proposal_v27_3_21/_PROPOSAL_v7_final.json").read_text())
    norm_anchors = set()
    for items in anc_json["indicators"].values():
        for it in items:
            base = re.sub(r"\s*\([^)]*\)", "", it["city"].strip()).strip().lower()
            base = base.replace("washington, d.c.", "washington").replace("washington d.c.", "washington")
            norm_anchors.add(base)
    aliases = {
        "new delhi": "delhi",
        "bengaluru": "bangalore",
        "mumbai": "bombay",
        "kolkata": "calcutta",
        "ciudad de mexico": "mexico city",
        "mexico": "mexico city",
        "kyiv": "kiev",
        "new york city": "new york",
        "singapore city": "singapore",
    }
    norm_all = set(norm_anchors)
    for a in list(norm_anchors):
        norm_all.add(aliases.get(a, a))
        for k, v in aliases.items():
            if a == v:
                norm_all.add(k)

    def _norm(s):
        s = str(s).split("[")[0].split(",")[0].strip().lower()
        s = re.sub(r"\s*\([^)]*\)", "", s).strip()
        s = s.replace("washington d.c.", "washington").replace("washington, d.c.", "washington")
        s = s.replace("são paulo", "sao paulo").replace("bogotá", "bogota").replace("zürich", "zurich").replace("montréal", "montreal").replace("malé", "male")
        return s

    def is_anchor(name):
        n = _norm(name)
        return n in norm_all or aliases.get(n, n) in norm_all

    return is_anchor


def main():
    H = 224
    c = data()
    is_anchor = load_anchor_filter()
    c["is_anchor"] = c["city_name"].map(is_anchor)
    non_c = c[~c["is_anchor"]].copy()
    fig = plt.figure(figsize=(183 / 25.4, H / 25.4), dpi=300)
    fig._panel_count = 6
    matplotlib.rcParams.update({"font.size": 6.1})
    old = lambda name: load(OUT / "source_data" / f"fig6_{name}_v2.csv")

    # a: strictly out-of-anchor country validation fan with [q25, q75] city IQR whiskers (156 countries, 5,759 unseen cities).
    a = axis_mm(fig, [18, 154, 31, 56])
    tag_mm(fig, 2.5, 220, "a")
    country = (
        non_c.dropna(subset=["official_giri"])
        .groupby("iso3", as_index=False)
        .agg(
            official_giri=("official_giri", "first"),
            pop=("pop_2025", "sum"),
            income_group=("income_group", "first"),
            q25=("gciri", lambda x: x.quantile(0.25)),
            q75=("gciri", lambda x: x.quantile(0.75)),
            weighted_mean=("gciri", lambda x: np.average(x, weights=non_c.loc[x.index, "pop_2025"])),
        )
    )
    non_a = non_c.dropna(subset=["official_giri"])
    density(a, non_a.official_giri.values, non_a.gciri.values)
    from scipy.interpolate import PchipInterpolator

    bins = pd.cut(non_a.official_giri, np.linspace(0, 100, 11), include_lowest=True)
    fan = non_a.groupby(bins, observed=True).agg(x=("official_giri", "mean"), q10=("gciri", lambda v: v.quantile(0.1)), q25=("gciri", lambda v: v.quantile(0.25)), median=("gciri", "median"), q75=("gciri", lambda v: v.quantile(0.75)), q90=("gciri", lambda v: v.quantile(0.9))).dropna().sort_values("x")
    grid = np.linspace(fan.x.min(), fan.x.max(), 150)
    curves = {col: PchipInterpolator(fan.x, fan[col])(grid) for col in ["q10", "q25", "median", "q75", "q90"]}
    a.fill_between(grid, curves["q10"], curves["q90"], color=P["blue"], alpha=0.12, zorder=2)
    a.fill_between(grid, curves["q25"], curves["q75"], color=P["blue"], alpha=0.20, zorder=2)
    a.plot(grid, curves["median"], color=P["blue"], lw=1.2, zorder=3)
    a.vlines(country.official_giri, country.q25, country.q75, color=country.income_group.map(INCOME_COLORS).fillna("#9BA8B0"), lw=0.45, alpha=0.45, zorder=3)
    a.scatter(country.official_giri, country.weighted_mean, s=5 + 55 * country["pop"] / country["pop"].max(), c=country.income_group.map(INCOME_COLORS).fillna("#9BA8B0"), ec="white", lw=0.35, zorder=4)
    a.set(xlim=(0, 103), ylim=(0, 103), xticks=[0, 50, 100], yticks=[0, 50, 100], xlabel="Official national GIRI", ylabel="City GCIRI")
    setup(a)
    a.xaxis.labelpad = 1.2
    max_pop = float(country["pop"].max())
    pop_handles = [
        Line2D([], [], marker="o", ls="none", mfc="#7B9AB6", mec="white", mew=0.35, ms=np.sqrt(5 + 55 * (p_m * 1e6) / max_pop), label=lbl)
        for p_m, lbl in [(10, "10M"), (100, "100M"), (500, "500M")]
    ]
    a.legend(
        handles=pop_handles,
        title="Urban pop.",
        title_fontsize=4.8,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.015),
        ncol=3,
        frameon=False,
        fontsize=4.7,
        columnspacing=0.45,
        handletextpad=0.2,
    )
    callouts(
        fig,
        a,
        country.official_giri.values,
        country.weighted_mean.values,
        [(r.iso3, r.official_giri, r.weighted_mean, INCOME_COLORS.get(r.income_group, "#9BA8B0")) for r in country[country.iso3.isin(["USA", "BRA", "CHN", "IND", "NGA"])].sort_values("iso3", key=lambda v: v.ne("IND")).itertuples()],
        radius=np.repeat(1.5, len(country)),
    )

    # b: Bivariate Black Marble VIIRS Night-Light Halo x Restorative Capacity S_T (5,862 cities) + High-Exposure Mismatch Rings.
    tag_mm(fig, 52, 220, "b")
    master = pd.read_parquet(ROOT / "_outputs/master_v27_6/master_v28_ucdb.parquet")
    all_ntl = c.merge(master[["ucdb_id", "exp_ntl_city__RAW"]], on="ucdb_id", validate="one_to_one")
    all_ntl["log_ntl"] = np.log1p(all_ntl["exp_ntl_city__RAW"].clip(lower=0))
    all_ntl["norm_ntl"] = (all_ntl["log_ntl"] - all_ntl["log_ntl"].min()) / (all_ntl["log_ntl"].max() - all_ntl["log_ntl"].min())
    all_ntl["glow_area"] = 2.0 + 8.5 * all_ntl["norm_ntl"] ** 1.6
    all_ntl["is_mismatch"] = (all_ntl["norm_ntl"] >= 0.45) & (all_ntl["restorative_strength"] >= 50.0) & (all_ntl["gciri"] < 45.0)
    source("fig6_b_bivariate_nightlight_restorative", all_ntl[["city", "city_name", "iso3", "lon", "lat", "log_ntl", "norm_ntl", "restorative_strength", "gciri", "r_ph_city", "is_mismatch"]])

    viirs_ntl_cmap = LinearSegmentedColormap.from_list("viirs_black_marble", ["#1B2B48", "#3B5978", "#8C5E2A", "#E09426", "#FFE169", "#FFFDF2"], N=1024)
    rest_norm = Normalize(0, 100)
    b = map_mm(fig, [56, 148, 122, 61], c, False)
    b.set_facecolor("white")
    ocean = Rectangle((0, 0), 1, 1, transform=b.transAxes, fc="#0B1320", ec="none", zorder=-10)
    b.add_patch(ocean)
    ocean.set_clip_path(b.patch)
    country_ntl = all_ntl.groupby("iso3").log_ntl.mean()
    country_light = (country_ntl - country_ntl.min()) / (country_ntl.max() - country_ntl.min())
    night_land = LinearSegmentedColormap.from_list("night_land", ["#132033", "#23354C"])
    geo = geography()
    for row in geo.itertuples():
        code = row.ISO_A3_EH if row.ISO_A3_EH in country_light else row.ADM0_A3
        col = night_land(country_light[code]) if code in country_light else "#132033"
        b.add_geometries([row.geometry], ccrs.PlateCarree(), facecolor=col, edgecolor="#3A516B", linewidth=0.32, zorder=2)
    from cartopy.mpl.gridliner import Gridliner

    for artist in b.get_children():
        if isinstance(artist, Gridliner):
            artist.collection_kwargs.update({"color": "#162336", "linewidth": 0.3})
    for text in b.texts:
        if text.get_gid() in ["longitude_label", "latitude_label"]:
            text.set_fontsize(5.8)
        if text.get_gid() == "longitude_label":
            text.set_position((0, -4.5))
            text.set_verticalalignment("top")
            text.set_color("#000000")
            text.set_bbox(None)
    b.spines["geo"].set_edgecolor("#2C3E55")
    b.spines["geo"].set_linewidth(0.6)

    # Layer 1: observed VIIRS night-light glow halo; Layer 2: restorative strength (0-100); Layer 3: high-exposure mismatch rings.
    b.scatter(all_ntl.lon, all_ntl.lat, s=all_ntl["glow_area"], c="#FFD15C", alpha=0.18, lw=0, transform=ccrs.PlateCarree(), zorder=3.5, rasterized=True)
    b.scatter(all_ntl.lon, all_ntl.lat, c=all_ntl["restorative_strength"], s=0.60 + 3.0 * np.sqrt(all_ntl.pop_2025 / all_ntl.pop_2025.max()), alpha=0.92, cmap=viirs_ntl_cmap, norm=rest_norm, ec="none", lw=0, transform=ccrs.PlateCarree(), zorder=4, rasterized=True)
    mis = all_ntl[all_ntl["is_mismatch"]]
    b.scatter(mis.lon, mis.lat, s=11, facecolors="none", edgecolors="#E25B67", lw=0.45, alpha=0.85, transform=ccrs.PlateCarree(), zorder=4.2)

    b.apply_aspect()
    b._offshore = True
    coords = b.projection.transform_points(ccrs.PlateCarree(), all_ntl.lon.to_numpy(), all_ntl.lat.to_numpy())[:, :2]
    aligned_hubs = ["Singapore", "Tokyo", "Shanghai", "São Paulo"]
    mismatch_hubs = ["Mumbai", "Durban"]
    order_b = {nm: idx for idx, nm in enumerate(["Singapore", "Mumbai", "Durban", "São Paulo", "Shanghai", "Tokyo"])}
    selected = all_ntl[all_ntl.city_name.isin(aligned_hubs + mismatch_hubs)].sort_values("pop_2025", ascending=False).drop_duplicates("city_name").copy()
    selected["_ord"] = selected["city_name"].map(order_b)
    selected = selected.sort_values("_ord").drop(columns="_ord")
    labels_b = []
    for r in selected.itertuples():
        q = b.projection.transform_point(r.lon, r.lat, ccrs.PlateCarree())
        is_mis = r.city_name in mismatch_hubs
        col_pill = "#C4646C" if is_mis else "#4C7A99"
        labels_b.append((f"{r.city_name}", q[0], q[1], col_pill))
    sel_al = selected[selected.city_name.isin(aligned_hubs)]
    sel_ms = selected[selected.city_name.isin(mismatch_hubs)]
    b.scatter(sel_al.lon, sel_al.lat, s=17, facecolors="none", edgecolors="#A6D0EA", lw=0.75, transform=ccrs.PlateCarree(), zorder=4.6)
    b.scatter(sel_ms.lon, sel_ms.lat, s=17, facecolors="none", edgecolors="#FF7A85", lw=0.85, transform=ccrs.PlateCarree(), zorder=4.7)
    map_pills = callouts(fig, b, coords[:, 0], coords[:, 1], labels_b, radius=np.repeat(0.6, len(all_ntl)), fontsize=5.5)
    for pill, (_, _, _, pcol) in zip(map_pills, labels_b):
        pill._leader_artist.set_color("#E2ECF5" if pcol == "#4C7A99" else "#FFB3BA")
        pill._leader_artist.set_linewidth(0.65)

    bpos = b.get_position()
    x_mid = 0.5 * (bpos.x0 + bpos.x1) * 183
    cbax = axis_mm(fig, [x_mid - 37, 212.5, 74, 2.0])
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=rest_norm, cmap=viirs_ntl_cmap), cax=cbax, orientation="horizontal", ticks=[0, 50, 100])
    cb.ax.set_xticklabels(["0 (Low)", "50", "100 (High)"])
    cb.ax.tick_params(labelsize=5.0, length=1, pad=1)
    text_mm(fig, x_mid, 217.5, "Restorative capacity (0–100) & VIIRS night-light halo", fontsize=5.3, ha="center")
    leg_b = axis_mm(fig, [56, 207.2, 68, 4.0])
    leg_b.axis("off")
    leg_b.legend(
        handles=[
            Line2D([], [], marker="o", ls="none", mfc="#FFD15C", mec="#4C7A99", ms=3.5, label="High-resilience bright city"),
            Line2D([], [], marker="o", ls="none", mfc="none", mec="#E25B67", ms=3.8, mew=0.8, label="High-exposure bright city"),
        ],
        loc="center left",
        ncol=1,
        frameon=False,
        fontsize=4.6,
        handlelength=0.8,
        handletextpad=0.25,
        labelspacing=0.15,
    )

    # c: 13x4 strictly out-of-anchor correlation matrix (excluding all prompt anchor cities & legacy EIU CSV).
    con = sqlite3.connect(str(GPKG))
    df_soc = pd.read_sql_query('SELECT "\ufeffID_UC_G0" AS ucdb_id, "\ufeffSC_SEC_HDI_2020" AS shdi, "\ufeffSC_GDP_SUM_2020" AS gdp_sum FROM "GHS_UCDB_THEME_SOCIOECONOMIC_GLOBE_R2024A"', con)
    con.close()
    df_soc["ucdb_id"] = pd.to_numeric(df_soc["ucdb_id"], errors="coerce")
    ucdb_non = non_c.merge(df_soc.drop_duplicates("ucdb_id"), on="ucdb_id", how="left")
    ucdb_non["shdi"] = pd.to_numeric(ucdb_non["shdi"], errors="coerce")
    ucdb_non["log_gdp_ucdb"] = np.log1p(pd.to_numeric(ucdb_non["gdp_sum"], errors="coerce").clip(lower=0))

    num_df = load(VALID / "numbeo_qol_2024_matches.csv")
    num_df = num_df[~num_df["city_name"].map(is_anchor)].copy()

    gdp_df = load(VALID / "gdp_city_matches.csv")
    gdp_df = gdp_df[~gdp_df["city_name"].map(is_anchor)].copy()
    gdp_df["log_gdp"] = np.log1p(pd.to_numeric(gdp_df["gdp_sum_2020_ppp"], errors="coerce").clip(lower=0))

    viirs_non = all_ntl[~all_ntl["city_name"].map(is_anchor)].copy()
    viirs_non = viirs_non[viirs_non.groupby("iso3")["city"].transform("count") >= 3].copy()
    for col in ["log_ntl"] + METRICS:
        viirs_non[col] = viirs_non[col] - viirs_non.groupby("iso3")[col].transform("mean")

    fema_df = old("fema_points")
    fema_df = fema_df[~fema_df["city"].map(is_anchor)].copy()

    non_country = non_c.groupby("iso3", as_index=False)[METRICS].mean()

    def wb_merge(fname, vcol):
        wb = load(VALID / fname)
        return non_country.merge(wb[["iso3", vcol]], on="iso3").dropna(subset=[vcol] + METRICS)

    wb_sale = wb_merge("wb_value_lost_pct_sales_ic_elc_country_matches.csv", "wb_value_lost_pct_sales_ic_elc")
    wdi_loss = wb_merge("wb_td_loss_pct_eg_country_matches.csv", "wb_td_loss_pct_eg")
    wb_firm = wb_merge("wb_firms_pct_with_outages_ic_frm_country_matches.csv", "wb_firms_pct_with_outages_ic_frm")
    wb_out = wb_merge("wb_outages_per_month_ic_elc_country_matches.csv", "wb_outages_per_month_ic_elc")

    bench_specs = [
        ("UCDB-HDI", ucdb_non, "shdi"),
        ("UCDB-GDP", ucdb_non, "log_gdp_ucdb"),
        ("Num-QoL", num_df, "qol_index"),
        ("GDP-185", gdp_df, "log_gdp"),
        ("VIIRS-In", viirs_non, "log_ntl"),
        ("FEMA-EAL", fema_df, "EAL_SCORE"),
        ("FEMA-CR", fema_df, "RESL_SCORE"),
        ("FEMA-SoV", fema_df, "SOVI_SCORE"),
        ("WB-Sale", wb_sale, "wb_value_lost_pct_sales_ic_elc"),
        ("WDI-Loss", wdi_loss, "wb_td_loss_pct_eg"),
        ("WB-Firm", wb_firm, "wb_firms_pct_with_outages_ic_frm"),
        ("WB-Out", wb_out, "wb_outages_per_month_ic_elc"),
        ("Num-Pol", num_df, "pollution"),
    ]
    out_c_rows = []
    values = np.zeros((len(bench_specs), len(METRICS)))
    for i, (lbl, df_b, xcol) in enumerate(bench_specs):
        for j, v in enumerate(METRICS):
            sub_b = df_b[[xcol, v]].dropna()
            rho_val = float(spearmanr(sub_b[xcol], sub_b[v])[0])
            pr_val = float(pearsonr(sub_b[xcol], sub_b[v])[0])
            values[i, j] = rho_val
            out_c_rows.append({"benchmark": lbl, "variable": v, "n": len(sub_b), "spearman_rho": rho_val, "pearson_r": pr_val})
    source("fig6_c_out_of_anchor", pd.DataFrame(out_c_rows))
    row_labels = [spec[0] for spec in bench_specs]

    ca = axis_mm(fig, [18, 76, 70, 56])
    tag_mm(fig, 2.5, 138, "c")
    corrmap = LinearSegmentedColormap.from_list("rose_pearl_teal", [(0, "#9E3E48"), (0.206, "#AD4E56"), (0.31, "#EBCDD1"), (0.5, "#FFFFFF"), (0.69, "#D5E6DD"), (0.794, "#386D58"), (1, "#20523F")])
    tile_audits = []
    for i in range(13):
        for j in range(4):
            value = values[i, j]
            tile = FancyBboxPatch((j - 0.46, i - 0.42), 0.92, 0.84, boxstyle="round,pad=0,rounding_size=.07", fc=corrmap(float(np.clip((value + 0.85) / 1.7, 0.0, 1.0))), ec="white", lw=1, zorder=2)
            ca.add_patch(tile)
            txt = ca.text(j, i, f"{value:+.2f}", ha="center", va="center", fontsize=6.4, fontweight="bold", color="white" if abs(value) >= 0.5 else "#162830", gid="white_text" if abs(value) >= 0.5 else "preserve_color", zorder=3)
            tile_audits.append((tile, txt))
    ca.set(xlim=(-0.5, 3.5), ylim=(12.5, -0.5), yticks=range(13), yticklabels=row_labels, xticks=range(4), xticklabels=["Abs.", "Resp.", "Rest.", "GCIRI"])
    ca.xaxis.tick_top()
    ca.tick_params(labelsize=5.8, length=0, pad=1.8)
    [sp.set_visible(False) for sp in ca.spines.values()]
    for lo, hi, col in [(-0.5, 4.5, P["teal"]), (4.5, 7.5, P["plum"]), (7.5, 12.5, P["rose"])]:
        ca.plot([-0.49, -0.49], [lo, hi], color=col, lw=1.5, clip_on=False)
    for boundary in [4.5, 7.5]:
        ca.axhline(boundary, color="#A4AFB7", ls="--", lw=0.5)

    # d: strictly non-anchor scatters + OLS + KDE (left: 111-country outages; right: 5,738-city UCDB subnational HDI).
    tag_mm(fig, 93, 138, "d")
    ucdb_hdi_frame = ucdb_non.dropna(subset=["shdi", "gciri"]).sort_values("pop_2025", ascending=False).copy()
    for ii, (frame, xcol, ycol, col_series, marker_series, box, label, ylabel_2d) in enumerate([
        (wb_out, "wb_outages_per_month_ic_elc", "absorptive_strength", CC[0], "o", [100, 76, 30, 51], "Monthly outages, log(1 + count)", "Absorptive capacity (0–100)"),
        (ucdb_hdi_frame, "shdi", "gciri", "#162830", "D", [144, 76, 30, 51], "UCDB subnational HDI", "Composite GCIRI (0–100)"),
    ]):
        ax = axis_mm(fig, box)
        xx = np.log1p(frame[xcol]).values if ii == 0 else frame[xcol].values
        yy = frame[ycol].values
        density(ax, xx, yy, alpha=0.22)
        if ii == 0:
            ax.scatter(xx, yy, s=9, c=col_series, marker=marker_series, alpha=0.68, ec="white", lw=0.30, zorder=3)
        else:
            ax.scatter(xx, yy, s=3.5, c=col_series, marker="o", alpha=0.18, lw=0, zorder=3, rasterized=True)
        ols(ax, xx, yy, col_series)
        ax.set(ylim=(0, 105), yticks=[0, 50, 100], xlabel=label, xlim=(0, 4) if ii == 0 else (0.22, 1.02), xticks=[0, 2, 4] if ii == 0 else [0.4, 0.7, 1.0])
        setup(ax)
        ax.tick_params(labelsize=5.8)
        ax.set_ylabel(ylabel_2d, fontsize=5.8)
        ax.yaxis.labelpad = 1.0
        if ii == 0:
            ax.legend(
                handles=[
                    Line2D([0], [0], color=CC[0], marker="o", ms=3.4, lw=1.1, label="Absorptive capacity (left)"),
                    Line2D([0], [0], color="#162830", marker="o", ms=3.2, lw=1.1, label="Composite GCIRI (right)"),
                ],
                loc="lower left",
                bbox_to_anchor=(-0.04, 1.07),
                ncol=2,
                frameon=False,
                fontsize=5.1,
                columnspacing=0.8,
                handlelength=1.1,
            )
        top = axis_mm(fig, [box[0], 127.8, box[2], 3.2])
        side = axis_mm(fig, [box[0] + box[2] + 0.8, 76, 2.8, 51])
        grid = np.linspace(xx.min(), xx.max(), 100)
        top.fill_between(grid, gaussian_kde(xx)(grid), color=P["blue"], alpha=0.35)
        top.set_xlim(ax.get_xlim())
        top.axis("off")
        yg = np.linspace(0, 105, 220)
        den = gaussian_kde(yy)(yg)
        side.fill_betweenx(yg, 0, den, color=col_series, alpha=0.22, lw=0)
        side.plot(den, yg, color=col_series, lw=0.95)
        side.set_xlim(0, float(den.max()) * 1.2)
        side.set_ylim(0, 105)
        side.axis("off")
        key = "iso3" if ii == 0 else "city_name"
        names = ["CHN", "NGA", "IND", "CAF", "AFG"] if ii == 0 else ["Tampere", "Chicago", "Guangzhou", "Port Moresby", "Dhaka"]
        sub_f = frame[frame[key].isin(names)]
        chosen = (sub_f.sort_values("pop_2025", ascending=False) if "pop_2025" in sub_f.columns else sub_f).drop_duplicates(key)
        callouts(fig, ax, xx, yy, [(r[key], np.log1p(r[xcol]) if ii == 0 else r[xcol], r[ycol], col_series) for _, r in chosen.iterrows()], radius=np.repeat(1 if ii == 0 else 0.03, len(frame)))

    # e: Left R1-R2 split violins (x0 = 18 mm) + Right 1:1 51-city strictly non-anchor Repeatability Scatter Plot (x1 = 88 mm).
    tag_mm(fig, 2.5, 67.5, "e")
    ea = axis_mm(fig, [18, 13, 33, 48])
    spread = old("e")
    sys.path.insert(0, str(ROOT / "_pipelines/01_baseline_gciri"))
    from step_08_compute_capacities import ABS_6, RESP_6, REC_6

    groups = [("All", None), ("Abs.", ABS_6), ("Resp.", RESP_6), ("Rest.", REC_6)]
    e_dividers = []
    e_pills = []
    for i, (name, inds) in enumerate(groups):
        med = []
        for stage, sgn, col in [("R1", -1, "#D67E7D"), ("R2", 1, "#4C7A99")]:
            vals = spread.loc[spread["round"].eq(stage) & (spread.indicator.isin(inds) if inds else True), "between_model_sd"].values
            grid = np.linspace(0, 45, 160)
            den = gaussian_kde(vals)(grid)
            width = 0.40 * den / den.max()
            ea.fill_betweenx(grid, i, i + sgn * width, color=col, alpha=0.6, lw=0)
            q = np.quantile(vals, [0.25, 0.5, 0.75])
            ea.plot([i + sgn * 0.1] * 2, [q[0], q[2]], color=col, lw=1.8)
            ea.scatter(i + sgn * 0.1, q[1], s=7, color="white", ec=col, lw=0.5, zorder=4)
            med.append(q[1])
        ea.plot([i - 0.1, i + 0.1], med, color="#637984", lw=0.8, zorder=3)
        e_dividers.append(ea.vlines(i, 0, 38, color="#8C969E", lw=0.6))
        e_pills.append(ea.text(i, 41.5, f"−{100 * (1 - med[1] / med[0]):.1f}%", ha="center", va="center", fontsize=5.6, bbox={"boxstyle": "round,pad=.14", "fc": "#F7F9FB", "ec": "none", "lw": 0}))
    ea.set(xlim=(-0.55, 3.55), ylim=(0, 46), xticks=range(4), xticklabels=[n for n, _ in groups], yticks=[0, 15, 30, 45], ylabel="Between-model SD (pts)")
    setup(ea)
    ea.tick_params(labelsize=5.9, pad=1)
    ea.legend(handles=[Rectangle((0, 0), 1, 1, fc="#D67E7D", label="Round 1"), Rectangle((0, 0), 1, 1, fc="#4C7A99", label="Round 2")], loc="lower left", bbox_to_anchor=(-0.05, 1.02), frameon=False, fontsize=5.4, ncol=2, handlelength=1.0, handletextpad=0.3, columnspacing=0.6)

    r60_dir = ROOT / "_figures/gciri_full5862_council_comparison_20261017/variants/repeat60"
    r60_1 = load(r60_dir / "v28_repeat60_rep1_20261018_000209_council_without_kimi-k2.6/step_09_gciri.csv")[["city", "gciri"]]
    r60_2 = load(r60_dir / "v28_repeat60_rep2_20261018_003042_council_without_kimi-k2.6/step_09_gciri.csv")[["city", "gciri"]]
    pair = r60_1.merge(r60_2, on="city", suffixes=("_1", "_2"))
    pair = pair[~pair["city"].map(is_anchor)].copy()
    pair["label"] = pair["city"].str.split(" \\[").str[0]
    source("fig6_e_out_of_anchor_repeat51", pair)
    r_rep51 = float(pearsonr(pair["gciri_1"], pair["gciri_2"])[0])
    mae_rep51 = float((pair["gciri_1"] - pair["gciri_2"]).abs().mean())

    cols_51 = [TIER_COLORS[0] if v < 40 else TIER_COLORS[1] if v < 70 else TIER_COLORS[2] for v in pair["gciri_1"]]
    rep_ax = axis_mm(fig, [59, 13, 29, 48])
    gx = np.linspace(0, 100, 50)
    rep_ax.fill_between(gx, np.maximum(0, gx - 5), np.minimum(100, gx + 5), color="#D9E6F0", alpha=0.65, label="±5-pt band")
    rep_ax.plot([0, 100], [0, 100], color="#4C7A99", lw=0.9, ls="--", label="1:1 line")
    rep_ax.scatter(pair["gciri_1"], pair["gciri_2"], s=11, c=cols_51, ec="white", lw=0.35, zorder=4)
    chosen51 = pair[pair["label"].isin(["Tampere", "Gafsa", "Edirne", "Port Moresby"])]
    callouts(fig, rep_ax, pair["gciri_1"].values, pair["gciri_2"].values, [(r.label, r.gciri_1, r.gciri_2, P["blue"]) for r in chosen51.itertuples()], radius=np.repeat(1.6, len(pair)))
    rep_ax.set(xlim=(0, 100), ylim=(0, 100), xticks=[0, 50, 100], yticks=[0, 50, 100], xlabel="Run 1 score", ylabel="Run 2 score")
    setup(rep_ax)
    rep_ax.legend(loc="upper left", frameon=False, fontsize=5.0, handlelength=1.1, labelspacing=0.15)
    rep_ax.text(0.97, 0.04, f"r = {r_rep51:.4f}\nMAE = {mae_rep51:.2f}", transform=rep_ax.transAxes, ha="right", va="bottom", fontsize=5.1, bbox={"boxstyle": "round,pad=.2", "fc": "white", "ec": "none", "alpha": 0.9})

    # f: phase landscape & simplified deviance envelopes (Repeat MAE removed).
    tag_mm(fig, 93, 67.5, "f")
    table = old("f")
    draw_phase_envelopes(fig, c, table)

    fig._geometry_audit = {"redesigned_epoch40": True, "black_marble_viirs_map_2b": True, "aligned_y_axes": True, "abbreviated_enlarged_2c": True, "removed_2c_margins": True, "removed_2d_diamonds": True, "removed_2f_mae": True, "direct_1to1_50city": True, "ucdb_5861_alignments": True, "strict_out_of_anchor_validation": True}
    shared.normalize_fonts(fig)
    fig.savefig(OUT / "fig6_validation_fpv_v2.png", dpi=600, facecolor="white")
    fig.savefig(OUT / "fig6_validation_fpv_v2.pdf", facecolor="white")
    manifest = {"candidate_id": "fig6_validation_fpv_v2", "revision": 5, "dpi": 600, "palette": P, "layout_units": "millimetres", "panel_count": 6, "geometry_audit": fig._geometry_audit}
    (OUT / "fig6_validation_fpv_v2.source.json").write_text(json.dumps(manifest, indent=2) + "\n")
    plt.close(fig)


if __name__ == "__main__":
    main()

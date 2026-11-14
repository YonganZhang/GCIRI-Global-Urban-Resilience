# Global City Infrastructure Resilience Index (GCIRI) for 5,862 cities

This repository contains the code and derived data behind the manuscript
*Global urban infrastructure resilience deficits and scale-reversed capacity bottlenecks*
(Zhang, Jiang, Guo, Chen and Yan; manuscript in preparation). The study assesses urban
infrastructure resilience for 5,862 cities with at least 100,000 residents in
161 countries. A multi-agent council of eight large language models rates 18
city indicators, and the Global City Infrastructure Resilience Index (GCIRI)
extends the GIRI framework to the city scale by downscaling national physical
risk and combining it with absorptive, response and restorative capacities.

The model code that introduced the council and the downscaling for a 50-city
benchmark is released separately at
<https://github.com/YonganZhang/global-city-resilience-paper1-scs>.

## Contents

| Path | Contents |
|---|---|
| `_pipelines/01_baseline_gciri/` | Assessment pipeline: metadata (step 1), council rounds R1, R2 and Consul (steps 3-5), absorptive factor (6), physical-risk downscaling (7), capacities (8) and GCIRI (9) |
| `_pipelines/.../outputs/v29_full5862_cardona_detaut_20261112/` | Results of the full run: council indicator ratings (`step_05_consul.csv`), intermediate tables and the city results (`analysis/full_gciri_with_meta.csv`) |
| `_code/llm/` | Prompt builders, indicator definitions, rating scale and the gateway client used by the council |
| `_code/giri/` | Physical-risk downscaling and the GIRI performance geometry |
| `_code/plotting_v28_full5862/` | Analyses and figure code for the main, Extended Data and Supplementary figures |
| `_paper/.../`, `_figures/.../source_data/` | Derived analysis tables used by the figures and tables (weakness patterns, sensitivity to thresholds and downscaling settings, reference comparisons) |
| `_outputs/master_v27_6/master_v28_ucdb.parquet` | City input table: urban-centre identifiers, hazard, exposure and national reference values |
| `_data/` | Country metadata, the indicator prompt and council roster workbook, and GIRI calibration coefficients |
| `analysis/mainline_diagnostics.py` | Reproduces the statistics reported in Results and Discussion |
| `source_data/` | Source data for every main and Extended Data figure (Excel, one workbook per figure) |

## Reproducing the results

Start at the repository root with dependencies from requirements.txt already installed.
Steps 6–9 independently reproduce all 5,862 city core fields exactly. The verifier
reattaches the released frozen metadata and ancillary ensemble diagnostics, without
re-estimating those fields, and verifies every column of the reconstructed full table.
Scratch outputs stay under outputs/rerun and never overwrite canonical results.

```bash
cd _pipelines/01_baseline_gciri
mkdir -p outputs/rerun
cp outputs/v29_full5862_cardona_detaut_20261112/step_01_meta.yml outputs/v29_full5862_cardona_detaut_20261112/step_05_consul.csv outputs/rerun/
python3 step_06_compute_f.py --out outputs/rerun
python3 step_07_compute_r_ph_city.py --out outputs/rerun --model-version cardona_v29
python3 step_08_compute_capacities.py --out outputs/rerun
python3 step_09_compute_gciri.py --out outputs/rerun --model-version cardona_v29
cd ../..
python3 analysis/verify_v29_replay.py
python3 analysis/mainline_diagnostics.py
python3 _code/plotting_v28_full5862/external_validation_v29.py
```

Re-running the council (steps 1 and 3-5) requires an OpenAI-compatible gateway
that serves the eight registered models. Set `LLM_BASE_URL`, `LLM_API_KEY` (or
`LLM_API_KEY_POOL`, comma-separated) and `GCIRI_ALLOW_PAID_LLM=1`. No endpoint
or credential is stored in this repository. Model outputs vary over time, so a
new run will not reproduce the released ratings exactly.

Web retrieval of city sources (Stage 1 in Extended Data Fig. 1) is optional and off by
default. Set `LLM_INCLUDE_TAVILY=1` and `TAVILY_API_KEY` (or `TAVILY_API_KEYS`,
comma-separated) to add encyclopaedia, government and international-organization
and academic summaries to the first-round prompts. Cities without cached sources
are searched through the Tavily API and cached under `_data/tavily_cache_clean/`.
The released ratings were produced without retrieval.

## Data

- `analysis/full_gciri_with_meta.csv`: one row per city with UCDB identifier,
  country, coordinates, 2025 population, absorptive loss (`cap_abs`), response
  deficit (`cap_resp`), restorative capacity (`cap_rest`), city physical risk
  (`r_ph_city`), absorptive factor (`f_city`) and GCIRI. Strengths used in the paper are the unmixed indicator means reported as
  `absorptive_strength`, `response_strength`, and `restorative_strength`.
  `cap_abs` is the risk-integrated loss depth and must not be inverted as a pure capacity.
- `step_05_consul.csv`: final rating tier and score for each city and indicator,
  with retained and excluded council models and evidence weights. Consul screening rationales are included; compact R1 and R2 extracts omit
  raw free-text reasoning while retaining structured evidence and marker fields.
- `step_07_r_ph_city.csv`: local hazard (`h_ratio`), exposure (`e_ratio`) and
  vulnerability (`v_ratio`) ratios and the downscaled physical risk;
  `step_07_r_ph_city_full_6275.parquet` holds the same quantities at full precision
  together with the exposure fields of the city input table.
- `_outputs/master_v27_6/master_v28_ucdb.parquet`: city input table. Night-time
  light is the 2025 average of the VIIRS monthly composites; a tile between 10°W
  and 0° and between 40°N and 75°N that is absent from the exported composites is
  filled from the 2024 annual VIIRS Nighttime Lights composite (Supplementary Note 2).
- Extended Data Tables 2 and 3 and Supplementary Tables 1, 2 and 4 are given as
  data in `_figures/.../source_data/` and `_paper/.../downscaling_sensitivity_*/`.
  Structured individual R1 and R2 ratings are included as compressed extracts.
  Older analysis scripts expecting raw uncompressed reasoning dumps require
  adaptation; the verified offline entrypoints above use the compact release.

Not included: raw hazard rasters, population and night-time-light grids, urban
centre polygons, raw multi-turn model logs and API request records. The upstream data are available from their providers: GHSL Urban
Centre Database R2024A, GIRI (UNEP-GRID and CDRI), WorldPop and the VIIRS
night-time light composites of the Earth Observation Group.

## Licences

Code is released under the MIT License (`LICENSE`). Derived data are released
under CC BY 4.0 (`DATA_LICENSE.md`); upstream datasets remain under their own
terms. Please cite the article (see `CITATION.cff`) when using this material.


## v29 offline validation release

The active canonical run is v29_full5862_cardona_detaut_20261112. It contains
5,862 cities in 161 countries, an H-only local hazard adjustment, pure capacity
ratings and the Cardona/GIRI theoretical normalization. Older v28 folders are
historical and must not be mixed with the v29 analysis or mode table.

Run `python3 _code/plotting_v28_full5862/external_validation_v29.py` from the
repository root. Dependencies are pandas, numpy, scipy, PyYAML and pyarrow.
This deterministic offline script uses the vendored `_data/external_validation_v29`
inputs. The primary workspace can refresh these from its read-only sibling;
standalone releases use the vendored copies. No network or model calls occur.

Results and per-source matches are in
`_paper/gciri_full5862_spine_20260704/external_validation_v29_20261114/`.
The suite distinguishes within-country activity/GDP proxies, national WBES
outages and WDI grid losses, city composite benchmarks, and an observational
50-city cross-run comparison. Correlation is not city-level recovery truth.
EIU data are manually transcribed secondary-source values with unverified edition
provenance. Historical retrieval caches do not by themselves attest prompt injection.
P values are scipy descriptive approximations, not exact permutation tests.

Compact `step_03_r1_ratings.csv.gz` and `step_04_r2_ratings.csv.gz` retain all structured
ratings and evidence labels, omitting free-text reasoning. `step_05_consul.csv`
contains screening rationales and structured aggregation fields. Full unredacted
multi-turn transcripts remain archived for reasonable verification requests.
The mode table is in `result4_mode_validation_20261112_211732`, and the restorative
ablation export is in `result4_restorative_boundary_20261112_211732` beneath the
paper directory. Table S1 retains the historical FEMA n=184 entries and adds
explicitly tagged validation scopes. Extended Data Fig. 1 is aligned to the current workflow.
This update is committed locally; it has not been pushed or submitted.

For offline v29 replay, steps 7 and 9 require `--model-version cardona_v29`; the
legacy default remains available for frozen v28 reproduction. Do not rerun the paid council.

Architecture is Extended Data Fig. 1. Empirical source images fig2_fpv_v2.png
through fig5_fpv_v2.png are now main Figs. 1–4; image bytes and panel letters
are unchanged. Existing hazard-development panels are Extended Data Fig. 2.


## Main Figure 5 validation composite

`_figures/gciri_fpv_candidates_20261113/fig6_validation_fpv_v2.png` and the
matching vector PDF are main Fig. 5. The six-panel composite distinguishes
national input anchoring, within-country activity and GDP proxies, city and
county-linked benchmarks, national survey outcomes, deliberation convergence,
and single-model/repeat-run robustness. Panel c uses Spearman consistently;
panel b reports Pearson on country-demeaned residuals. The 50-city inset is a
historical cross-run comparison, not a retrieval-only experiment. Its 1.21-point
summary is mean absolute difference. Moonshot repeat-run results are unavailable.

Run `OPENBLAS_NUM_THREADS=1 python3 _figures/gciri_fpv_candidates_20261113/source/render_fig6.py`
from the repository root. Source tables are `source_data/fig6_*_v2.csv` in the
same figure directory. Compressed numeric R1/R2 releases support the spread
calculation. The extracted FEMA county-linked source points retain the canonical
city keys and complete 184-city metric subset. Times New Roman fonts and the
geospatial dependencies listed for the plotting suite must be installed.
The bilingual sources now include main Figs. 1–5 and architecture Extended Data
Fig. 1, with original image filenames retained for stable provenance.

The additive six-image HTML entrypoint is `source/build_v29_html_6fig.py` in the figure directory; it calls `embed_html_png_6fig.py`. The original five-image scripts retain their frozen bytes. The HTML builder requires the shared bilingual builder at its declared local path.

Fig. 5 uses a 183 × 200 mm canvas, 600 dpi PNG and vector PDF, with Times New Roman typography. Its six archetypes are a full-city density fan with national domestic spread spine, a global country-demeaned VIIRS–restorative OLS residual map with latitude profile and decile matrix, an external Spearman corrgram, joint-density regime grids with marginal distributions, paired split violins with archive-difference stems, and a three-diagnostic council scorecard. Additive source CSVs document every transformation. Residuals describe conditional associations, not truth errors or causal institutional effects. Country-mean anchor correlations are unweighted; the national centroid markers are explicitly population-weighted. The ±5 point comparison corridor is descriptive, not a validated statistical equivalence margin. Southern tilt is relative to Council by construction, not an independent accuracy test.

The supplied Natural Earth 1:10m country layer in `_data/natural_earth/` supports offline Robinson mapping. Cross-run scatter colors use archived 50-city GCIRI tiers from `v28_b50_7council_20260530/step_09_gciri.csv`; these colors do not recalculate the two rating-mean axes. All previous canonical Fig. 5 source CSVs remain unchanged. The self-contained six-figure preview is `_outputs/paper2-bilingual-html/index.html`.

The night-light visual identity uses observed city-aggregate VIIRS log-intensity for monotonically sized amber glow halos and unchanged country-demeaned restorative residuals for luminous cores. It is a styled statistical map, not a NASA Black Marble raster. The added NTL heatmap row is contextual self-correlation (r = 1 by construction); the original 50 standardized capacity/risk matrix cells remain unchanged. Compact benchmark and model labels are expanded in the bilingual Fig. 5 caption. Geometry receipts record aligned panel tags, 87 mm left-column and 178 mm right-column flush edges, plus checks against axes-patch and category-accent occlusion.

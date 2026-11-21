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

Main Fig. 2 validation scripts use strictly out-of-anchor benchmarks,
excluding all 110 prompt anchor city names (103 matched canonical cities),
evaluating 156 unseen countries (5,759 unseen cities) against official GIRI,
UCDB R2024A subnational HDI (`n = 5,738`) and PPP-GDP (`n = 5,759`),
non-anchor WBES outages (`111` countries), WDI grid losses (`136` countries),
within-country VIIRS (`n = 5,720`), Numbeo (`n = 99`), FEMA (`n = 178`), and
out-of-anchor 51-city same-day repeatability (`44` countries). Legacy
secondary EIU transcriptions and historical 50-city archive overlaps are
excluded from main validation. P values are scipy descriptive approximations.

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

Architecture is Extended Data Fig. 1 (`fig1_method_architecture_claude_consul.png`,
with Stage 1 retrieval profiling marked Optional and ChatGPT restored in Stage 2).
Empirical source images `fig2_fpv_v2.png` (Fig. 1), `fig6_validation_fpv_v2.png` (Fig. 2),
`fig3_fpv_v2.png` (Fig. 3), `fig4_fpv_v2.png` (Fig. 4, panel e plotting within-country
demeaned GCIRI across 127 multi-city countries), and `fig5_fpv_v2.png` (Fig. 5) form
the five main figures. Existing hazard-development panels are Extended Data Fig. 2,
and the 161-country full-sample GIRI check is Extended Data Fig. 3.


## Out-of-anchor validation and within-country typology updates

- **Main Fig. 2 (`_figures/gciri_fpv_candidates_20261113/fig6_validation_fpv_v2.png`)**
  presents strictly out-of-anchor validation across 156 unseen countries and 5,759
  unseen cities (panel a), a bivariate night-light halo map paired with unmixed
  restorative strength (panel b), a 13-benchmark strictly non-anchor Spearman
  matrix from UCDB-HDI and UCDB-GDP to Numbeo and World Bank reliability (panel c),
  non-anchor World Bank outage and UCDB subnational HDI scatters (panel d), two-round
  deliberation spread contraction paired with 51-city out-of-anchor same-day
  repeatability (`r = 0.9986, MAE = 0.94`, panel e), and single-model divergence
  profiles (panel f). Re-render via
  `OPENBLAS_NUM_THREADS=1 python3 _figures/gciri_fpv_candidates_20261113/source/render_fig6.py`.
- **Main Fig. 4 (`fig4_fpv_v2.png`)** panel e plots within-country demeaned GCIRI
  trajectories (`GCIRI minus country mean`) across 127 multi-city countries (`n = 5,819`)
  for coastal, inland plains, highland, and riverine lowland cities.
- **Extended Data Note 2 & Discussion** document Round 2 consensus calibration dynamics
  and verify that independent Round 1 unweighted eight-model means reproduce final
  composite GCIRI at `r = 0.9962` (`MAE = 1.74`) across all 5,862 cities.

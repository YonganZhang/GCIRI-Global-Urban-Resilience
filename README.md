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

```bash
pip install -r requirements.txt

# GCIRI from the released council ratings (exactly reproduces analysis/full_gciri_with_meta.csv)
cd _pipelines/01_baseline_gciri
mkdir -p outputs/rerun
cp outputs/v29_full5862_cardona_detaut_20261112/step_01_meta.yml outputs/v29_full5862_cardona_detaut_20261112/step_05_consul.csv outputs/rerun/
for step in step_06_compute_f step_07_compute_r_ph_city step_08_compute_capacities step_09_compute_gciri; do
  python3 $step.py --out outputs/rerun
done
cd ../..

# Statistics reported in the manuscript
python3 analysis/mainline_diagnostics.py

# Sensitivity to the downscaling parameters and exposure bounds (Supplementary Note 3 and Table 4)
python3 _code/plotting_v28_full5862/downscaling_sensitivity.py

# Figures (written to _figures/)
cd _code/plotting_v28_full5862
python3 fig2_redesign_candidates.py              # Fig. 2
python3 storyline_figures.py                     # Figs. 3-5
python3 extended_data_hazard_development.py      # Extended Data Fig. 1
python3 supplementary_figures_redesign.py        # Extended Data Figs. 2-7 and Supplementary Fig. 1
```

Re-running the council (steps 1 and 3-5) requires an OpenAI-compatible gateway
that serves the eight registered models. Set `LLM_BASE_URL`, `LLM_API_KEY` (or
`LLM_API_KEY_POOL`, comma-separated) and `GCIRI_ALLOW_PAID_LLM=1`. No endpoint
or credential is stored in this repository. Model outputs vary over time, so a
new run will not reproduce the released ratings exactly.

Web retrieval of city sources (Stage 1 in Fig. 1) is optional and off by
default. Set `LLM_INCLUDE_TAVILY=1` and `TAVILY_API_KEY` (or `TAVILY_API_KEYS`,
comma-separated) to add encyclopaedia, government and international-organization
and academic summaries to the first-round prompts. Cities without cached sources
are searched through the Tavily API and cached under `_data/tavily_cache_clean/`.
The released ratings were produced without retrieval.

## Data

- `analysis/full_gciri_with_meta.csv`: one row per city with UCDB identifier,
  country, coordinates, 2025 population, absorptive loss (`cap_abs`), response
  deficit (`cap_resp`), restorative capacity (`cap_rest`), city physical risk
  (`r_ph_city`), absorptive factor (`f_city`) and GCIRI. Strengths used in the
  paper are `100 - cap_abs`, `100 - cap_resp` and `cap_rest`.
- `step_05_consul.csv`: final rating tier and score for each city and indicator,
  with retained and excluded council models and evidence weights. The free-text
  reasoning of the models is not released.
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
  The first row of Extended Data Table 3 and the council comparison of
  Supplementary Note 4 use the first-round ratings of the individual models,
  which are not included, so `supplementary_tables.py` runs only on the complete
  run directory.

Not included: raw hazard rasters, population and night-time-light grids, urban
centre polygons, model logs, first-round ratings of the individual models and
API records. The upstream data are available from their providers: GHSL Urban
Centre Database R2024A, GIRI (UNEP-GRID and CDRI), WorldPop and the VIIRS
night-time light composites of the Earth Observation Group.

## Licences

Code is released under the MIT License (`LICENSE`). Derived data are released
under CC BY 4.0 (`DATA_LICENSE.md`); upstream datasets remain under their own
terms. Please cite the article (see `CITATION.cff`) when using this material.


## v29 offline validation release

The active canonical run is v29_full5862_cardona_detaut_20261112. It contains
5,862 cities in161 countries, an H-only local hazard adjustment, pure capacity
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
explicitly tagged validation scopes. Figure1 is aligned to the current workflow.
This update is committed locally; it has not been pushed or submitted.

For offline v29 replay, steps7 and9 require `--model-version cardona_v29`; the
legacy default remains available for frozen v28 reproduction. Do not rerun the paid council.

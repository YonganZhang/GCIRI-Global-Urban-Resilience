<h1 align="center">GCIRI: Global Urban Infrastructure Resilience Deficits and Capacity Bottlenecks</h1>

<p align="center">
  <a href="https://www.nature.com/natsustain/"><img alt="Target Journal: Nature Sustainability" src="https://img.shields.io/badge/Manuscript-Nature%20Sustainability-1B5E20?style=for-the-badge&logo=springer&logoColor=white"></a>
  <img alt="Global Cities" src="https://img.shields.io/badge/Global%20Cities-5%2C862%20(161%20Countries)-0E7490?style=for-the-badge">
  <img alt="Offline Verification" src="https://img.shields.io/badge/Offline%20Verification-5%2F5%20Suites%20PASS-137333?style=for-the-badge">
</p>

<p align="center">
  <a href="DATA_CARD.md"><img alt="Data Card" src="https://img.shields.io/badge/Data%20Card-v29%20Canonical-0284C7?style=flat-square"></a>
  <a href="DATA_LICENSE.md"><img alt="Derived Data: CC BY 4.0" src="https://img.shields.io/badge/Derived%20Data-CC%20BY%204.0-0284C7?style=flat-square"></a>
  <a href="LICENSE"><img alt="Code License: MIT" src="https://img.shields.io/badge/Code%20License-MIT-6E6E73?style=flat-square"></a>
  <a href="environment.yml"><img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square"></a>
  <a href="SHA256SUMS.txt"><img alt="Integrity: SHA-256 Verified" src="https://img.shields.io/badge/Integrity-SHA--256%20Manifest-4B5563?style=flat-square"></a>
</p>

<p align="center">
  <a href="#abstract">Abstract</a> &nbsp;·&nbsp;
  <a href="#key-findings">Key Findings</a> &nbsp;·&nbsp;
  <a href="#framework">Framework</a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start &amp; Offline Verification</a> &nbsp;·&nbsp;
  <a href="#repository-structure">Repository Structure</a> &nbsp;·&nbsp;
  <a href="#source-data">Figure Source Data</a> &nbsp;·&nbsp;
  <a href="#citation">Citation</a>
</p>

---

<a id="abstract"></a>
## Abstract

Urban infrastructure resilience determines whether cities absorb shocks, sustain services and recover under climate extremes, making global city-scale assessment vital for adaptation investment. Yet fragmented modelling scales, municipal data scarcity and inadequate capability representation leave global spatial patterns, resilience deficits and capacity bottlenecks unresolved. Here we develop the **Global City Infrastructure Resilience Index (GCIRI)**, integrating a heterogeneous multi-agent large language model framework with global multi-hazard and urban data for global city-scale assessment across **5,862 urban centres** ($\ge 100{,}000$ residents in 2025, housing ~3.3 billion residents across 161 countries). We find widespread urban resilience deficits, with nearly half of assessed cities (**47.0%**, 1.20 billion residents) in low resilience and Global South cities averaging barely half of Global North levels. For capacity bottlenecks, post-disaster recovery is the primary weakness in **60.6%** of cities globally, whereas shock absorption dominates in **94.3%** of megacities (33 of 35). By uncovering developmental and urban-scale resilience patterns and establishing six rule-based archetypes (**P1–P6**), this study informs customized global resilience strategies across development stages and city sizes.

---

<a id="key-findings"></a>
## Key Findings

| Dimension | Headline Result (Canonical v29) |
| --- | --- |
| **Global Spatial Patterns** | **47.0%** of assessed cities (1.20 billion residents) fall into low resilience ($\mathrm{GCIRI} < 40$) versus **16.5%** in high resilience ($\ge 70$), with persistent North–South divides inside matched latitude/longitude bands and metropolitan masking across regions |
| **Multi-Source Validation** | Strictly excluding all 109 identifier-matched benchmark cities (5,753 cities, 156 countries), national aggregates align closely with official GIRI ($r = 0.977$, $\rho = 0.961$); all three capacities rank top three on World Bank monthly outages after income control; withholding city names in a 40-city blinded control cuts within-country dispersion by **74.7%** |
| **Resilience Deficits** | Equal-city Global South averages reach **51.4%** of Global North levels (**55.7%** population-weighted), dropping **47.3%** into lower-middle-income economies with post-disaster recovery forming the deepest capability shortfall (**48.2%** of Northern levels) |
| **Capacity Bottlenecks & Scale Reversal** | Post-disaster recovery is weakest in **60.6%** of cities globally, yet reverses monotonically with city size to shock absorption in **94.3%** of megacities ($\ge 10$ million residents), driven by recovery scaling nearly twice as steeply (+98.7%) as physical absorption (+39.4%) |
| **Six Archetypes (P1–P6)** | High-resilience archetypes (P1, P2) cover **81.0%** of Northern versus **6.0%** of Southern cities; risk-buffered **P2** hubs trail capacity-backed **P1** hubs by **27%–29%** across every underlying capacity despite mild hazard baselines |

---

<a id="framework"></a>
## Methodology & Visual Highlights

### Multi-Agent Collaborative Assessment Framework (Extended Data Fig. 1)
<p align="center">
  <img src="docs/assets/framework_edfig1.png" width="96%" alt="Multi-agent collaborative framework for global urban infrastructure resilience assessment"/>
</p>

### Global Spatial Distribution & Scale-Driven Bottleneck Reversal (Figs. 1 & 4)
<p align="center">
  <img src="docs/assets/fig1_global_map.png" width="96%" alt="Global spatial distribution of urban infrastructure resilience"/>
</p>
<p align="center">
  <img src="docs/assets/fig4_bottleneck_reversal.png" width="96%" alt="Global urban capacity bottlenecks and scale-driven reversal"/>
</p>

### Customized Global Urban Resilience Strategies Across Six Archetypes (Fig. 5)
<p align="center">
  <img src="docs/assets/fig5_six_archetypes.png" width="96%" alt="Customized global urban resilience strategies across six archetypes"/>
</p>

---

<a id="quick-start"></a>
## Quick Start & One-Command Offline Verification

All headline results, external benchmarks, masked city-name controls, rescue-ballot reconciliation, strict leave-one-model-out stability checks, and US BRIC county-clustered audits reproduce deterministically offline on standard CPU hardware with **zero paid LLM API calls** and **zero network downloads**.

### 1. Environment Setup

```bash
# Option A: Conda
conda env create -f environment.yml
conda activate gciri-resilience

# Option B: pip
pip install -r requirements.txt
```

### 2. Run the Full Offline Verification Suite (5 Suites + 13 Source-Data Workbooks)

```bash
python3 analysis/verify_all_open_science.py
```

This single command verifies:
1. **Canonical v29 mainline diagnostics** across all 5,862 cities (`analysis/mainline_diagnostics.py`)
2. **Offline v29 external benchmark validation** (`_code/plotting_v28_full5862/external_validation_v29.py`)
3. **B1 masked city-name control** across 40 independent cities in 10 countries / 3,576 balanced pairs (`analysis/v29_verification/b1_masked_control/verify_b1_masked_control.py`)
4. **T10 rescue ballot ledger & strict leave-one-model-out replay** across 105,516 city–indicator evaluations (`analysis/v29_verification/t10_rescue_and_loo/verify_t10_rescue_and_loo.py`)
5. **US BRIC 28-pair county-clustered audit** across 180 matched cities / 143 counties (`analysis/v29_verification/bric_28pairs/verify_bric_28pairs.py`)

### 3. Independently Replay Core Steps 6–9 (Hazard Adjustment, Capacities & Analytical GIRI Trapezoid Normalization)

```bash
cd _pipelines/01_baseline_gciri
mkdir -p outputs/rerun
cp outputs/v29_full5862_cardona_detaut_20261112/step_01_meta.yml \
   outputs/v29_full5862_cardona_detaut_20261112/step_05_consul.csv outputs/rerun/
python3 step_06_compute_f.py --out outputs/rerun
python3 step_07_compute_r_ph_city.py --out outputs/rerun --model-version cardona_v29
python3 step_08_compute_capacities.py --out outputs/rerun
python3 step_09_compute_gciri.py --out outputs/rerun --model-version cardona_v29
cd ../..
python3 analysis/verify_v29_replay.py
```

> **Note on re-running the live 8-model council (Steps 1 & 3–5)**: Requires an OpenAI-compatible gateway (`LLM_BASE_URL`, `LLM_API_KEY` or `LLM_API_KEY_POOL`, and `GCIRI_ALLOW_PAID_LLM=1`). No credentials or endpoints are stored in this repository. Optional live web retrieval (`LLM_INCLUDE_TAVILY=1`) remained disabled throughout the baseline cross-sectional assessment.

---

<a id="repository-structure"></a>
## Repository Structure

| Path | Description |
| --- | --- |
| `_pipelines/01_baseline_gciri/` | End-to-end assessment pipeline (Steps 1–9), including canonical v29 outputs (`analysis/full_gciri_with_meta.csv`, `step_05_consul.csv`, compressed structured R1/R2 ratings) |
| `_code/llm/` | Standardized 18-indicator prompt builders, 21-tier rating rubric, fixed benchmark city tables, and council client |
| `_code/giri/` | Pure-hazard comparative local physical-risk adjustment ($\alpha_H = 0.8$) and parameter-free $250/9$ analytical GIRI trapezoid geometry |
| `_code/plotting_v28_full5862/` | Offline external validation (`external_validation_v29.py`) and figure-generation code |
| `analysis/` | `verify_all_open_science.py`, `verify_v29_replay.py`, `mainline_diagnostics.py`, and `v29_verification/` (`b1_masked_control/`, `t10_rescue_and_loo/`, `bric_28pairs/`) |
| `source_data/` | Canonical v29 Excel workbooks for **Main Figs. 1–5**, **Extended Data Figs. 1–7**, and **Extended Data Tables 1–3** |
| `_outputs/master_v27_6/master_v28_ucdb.parquet` | Harmonized 5,862-city input table (UCDB boundaries, 2025 population, multi-hazard layers, VIIRS night-time lights, national GIRI) |
| `_data/` | Indicator rubric & council roster workbook, national GIRI calibration metadata, and vendored offline external benchmark inputs |
| `DATA_CARD.md` | Detailed variable schema, provenance notes, and scientific boundary documentation |
| `SHA256SUMS.txt` | Cryptographic integrity manifest for canonical v29 outputs, source data, and verification suites |

---

<a id="source-data"></a>
## Canonical v29 Figure & Table Source Data

All 13 panel-aligned Excel workbooks are archived in [`source_data/`](source_data/):

- **Main Figures**: `Fig_1_source_data.xlsx`, `Fig_2_source_data.xlsx`, `Fig_3_source_data.xlsx`, `Fig_4_source_data.xlsx`, `Fig_5_source_data.xlsx`
- **Extended Data Figures**: `Extended_Data_Fig_1_source_data.xlsx` through `Extended_Data_Fig_7_source_data.xlsx`
- **Extended Data Tables**: `Extended_Data_Tables_source_data.xlsx` (Tables 1–3)

Full variable definitions and upstream dataset attribution (GHS-UCDB R2024A, GIRI/CDRI, WorldPop 2020, NOAA/EOG VIIRS, World Bank WBES & WDI, FEMA NRI, BRIC) are documented in [`DATA_CARD.md`](DATA_CARD.md).

---

## Licences

- **Source code**: [MIT License](LICENSE)
- **Derived datasets & source data**: [Creative Commons Attribution 4.0 International (CC BY 4.0)](DATA_LICENSE.md)
- **Upstream datasets**: Remain subject to their original providers' terms.

---

<a id="citation"></a>
## Citation

If you use this codebase, dataset, or verification suite, please cite:

```bibtex
@article{Zhang2026GCIRI,
  title   = {Global urban infrastructure resilience deficits and capacity bottlenecks},
  author  = {Zhang, Yongan and Jiang, Yujie and Guo, Zhiling and Chen, Yuntian and Yan, Jinyue},
  journal = {Nature Sustainability},
  year    = {2026},
  note    = {Manuscript submitted; code and data at https://github.com/YonganZhang/GCIRI-Global-Urban-Resilience}
}
```

See also [`CITATION.cff`](CITATION.cff). For correspondence regarding the manuscript or dataset, please contact Zhiling Guo (`zhiling.guo@polyu.edu.hk`), Yuntian Chen (`ychen@eitech.edu.cn`), or Jinyue Yan (`j-jerry.yan@polyu.edu.hk`).

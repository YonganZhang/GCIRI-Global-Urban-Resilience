<!-- id:title -->
# Global urban infrastructure resilience deficits and scale-reversed capacity bottlenecks

<!-- id:authors -->
Yongan Zhang (1,2,3), Yujie Jiang (1,2), Zhiling Guo (1,2, corresponding author), Yuntian Chen (3,4, corresponding author) and Jinyue Yan (1,2, corresponding author)

<!-- id:affiliations -->
1. State Key Laboratory of Climate Resilience for Coastal Cities, Department of Building Environment and Energy Engineering, The Hong Kong Polytechnic University, Hong Kong SAR, China. 2. International Centre of Urban Energy Nexus, The Hong Kong Polytechnic University, Hong Kong SAR, China. 3. Zhejiang Key Laboratory of Industrial Intelligence and Digital Twin, Eastern Institute of Technology, Ningbo, Zhejiang, China. 4. Ningbo Institute of Digital Twin, Eastern Institute of Technology, Ningbo, Zhejiang, China. Correspondence zhiling.guo@polyu.edu.hk, ychen@eitech.edu.cn, jinyue.yan@polyu.edu.hk.

<!-- id:sec-abstract -->
## Abstract

<!-- id:abstract-p1 -->
Urban infrastructure resilience enables energy, water, transport and communication lifelines to absorb shocks, sustain services and restore functions, protecting sustainable urbanization against escalating climate losses. National indices and record-intensive local models leave unresolved how urban capacity bottlenecks vary across development and population scales. The Global City Infrastructure Resilience Index overcomes sparse municipal records and the limits of national aggregation by coupling eight-layer comparative hazard baselines, a rubric-anchored and cross-checked eight-model Delphi council assessing 18 indicators, and GIRI trapezoid geometry with parameter-free normalization, separating hazards from three unmixed capacities across 5,862 cities in 161 countries housing approximately 3.3 billion residents. A global resilience deficit affects 47.0% of cities, comprising 2,757 cities and 1.20 billion residents, Southern scores average 51.4% of Northern levels, and a 27.7-point middle-income resilience cliff separates adjacent development tiers. This study reveals that an infrastructure recovery blind spot leaves restoration weakest in 60.6% of cities, whereas a scale-capacity mismatch makes absorption the bottleneck in 94.3% of megacities, with six archetypal modes separating hazard-buffered from capacity-backed resilience to guide national ministries, municipal planners and climate finance towards customized development strategies.


<!-- id:sec-intro -->
## Introduction

<!-- id:intro-p1 -->
Urban infrastructure resilience is the capacity of interconnected energy, water, transport and communication lifelines to absorb shocks, sustain essential services during emergencies and restore full function after disruption[thacker2019_infrastructure,hallegatte2019_lifelines]. Interdependence allows failures to cascade between networks, amplifying damage into prolonged service crises[rinaldi2001_interdependencies] even in wealthy cities. The January 2025 Los Angeles wildfires caused preliminary economic losses exceeding 250 billion US dollars[qiu2025_la_wui_fires] and were followed by roughly 440 excess deaths[paglino2025_la_wildfires]. The April 2025 Iberian blackout affected over 50 million residents, cost an estimated 1.6 billion euros and preceded 167 excess deaths within two days[konstantinoudis2026_iberian_blackout]. These catastrophic affluent-city losses coexist with storm mortality 8.2 times higher in low-human-development regions than in regions of very high human development[teber2026_human_development]. Resolving infrastructure resilience at city scale worldwide is therefore necessary to distinguish failures of protection in affluent systems from the deeper capacity deficits concentrating losses in poorer regions.


<!-- id:intro-p2 -->
Global comparability and city-scale diagnosis remain divided across three research streams, synthesized in Extended Data Note 1 and Extended Data Table 4. Global indices evolved from cross-national disaster-risk comparisons in DRI[Peduzzi2009DRI] to exposure–vulnerability integration in WorldRiskIndex[welle2015_worldrisk] and humanitarian risk screening in INFORM[MarinFerrer2017INFORM]. Development-linked vulnerability estimates[formetta2019_vulnerability] and flood-poverty overlays[rentschler2022_flood_poverty] refined this geography, while UNDRR GIRI brought multi-hazard risk together with absorptive, response and restorative capacities[CardonaGIRI2023]. Their national socioeconomic inputs still conceal urban variation within countries[acuto2018_global_urban_science]. Engineering diagnostics resolve local disruption through resilience triangles[bruneau2003_framework] and performance-loss integrals[cimellaro2010_framework], extending to three-stage lifeline models[ouyang2012_three_stage] and formal resilience metrics[francis2014_metric]. US county scorecards[cutter2010_disaster_resilience] and Spanish municipal assessments[Suarez2016Spain] broadened local comparison, while satellite tracking of post-Maria restoration[roman2019_maria] and microgrid simulations[ottenburger2024_microgrids] connected diagnosis to service recovery. Such detail depends on utility and census records unavailable across many Southern cities[nagendra2018_urban_south,montfort2025_stocktake]. Emerging language-model synthesis offers access to scattered building and energy information[gu2025_ceca,xiao2024_building_llm_agents]. Yet isolated scoring remains vulnerable to prompt sensitivity[mizrahi2024_multiprompt], hallucination[ji2023_hallucination,farquhar2024_semantic_entropy] and geographic bias against poorer locations[manvi2024_geographic_bias]. Global indices thus offer comparability at coarse resolution, local diagnostics offer detail with limited record-scarce scalability, and isolated language models add coverage without resolving uncalibrated judgement.


<!-- id:intro-p3 -->
These approaches leave three connected gaps in the geography of urban protection. National averages conceal city-score spreads of up to 59.5 points, so favourable country rankings can coexist with poorly protected municipalities. The absence of comparable city-level absorptive, response and restorative diagnostics leaves unresolved how bottlenecks differ across development tiers and population scales. Composite indicators also combine benign hazard baselines with municipal readiness[Cariolet2019Review], allowing similar scores to conceal different investment needs. The central scientific question is which capacity bottlenecks distinguish cities across development tiers and urban scales once hazard buffering is separated from municipal capability, and which differentiated governance pathways follow.


<!-- id:intro-p4 -->
When favourable hazard conditions are mistaken for municipal readiness, infrastructure finance can favour visible assets while overlooking the institutions needed to restore essential services. Settlement expansion into flood zones is already outpacing expansion into safer terrain in many regions[rentschler2023_flood_zones], increasing the urgency of locating these gaps before disruption. National averages leave ministries unable to distinguish secondary cities needing recovery institutions from megacities needing absorption and redundancy. A common city-scale diagnosis can direct investment towards the binding capacity deficit, connecting pre-disaster infrastructure priorities to Sustainable Development Goal 11 and the Sendai Framework.


<!-- id:intro-p5 -->
The Global City Infrastructure Resilience Index (GCIRI) makes urban capacity differences comparable across data-rich and data-scarce settings by separating hazard buffering from municipal capability. A rubric-anchored and cross-checked eight-model Delphi council assesses 18 indicators, drawing on consensus principles[dalkey1963_delphi], diverse judgement aggregation[schoenegger2024_silicon] and structured cross-examination[Khan2024Persuasive]. Coupled with eight-layer comparative spatial hazard baselines and theoretical GIRI trapezoid geometry with parameter-free normalization, this approach resolves composite resilience alongside unmixed absorptive, response and restorative capacities across 5,862 cities in 161 countries housing approximately 3.3 billion residents (Extended Data Fig. 1). The resulting city-scale comparison locates the global resilience deficit (Fig. 1), establishes multi-source agreement and council repeatability (Fig. 2), identifies developmental divides (Fig. 3), reveals the recovery blind spot and megacity reversal (Fig. 4), and distinguishes six archetypal modes for customized development strategies (Fig. 5).


<!-- id:sec-results -->
## Results

<!-- id:res1-h -->
### Global urban infrastructure resilience distribution and the global resilience deficit

<!-- id:res1-p1 -->
Nearly half of the 5,862 assessed cities across 161 countries fall below the 40-point low-resilience threshold in the council framework (Fig. 1a,e). These 2,757 cities, or 47.0%, house 1.20 billion residents and 36.4% of the approximately 3.3 billion assessed urban population, revealing a global resilience deficit concealed by national averages. Scores from 40 to below 70 define transition, and scores of 70 or above define high resilience. High-scoring cities concentrate in Western Europe, North America and parts of developed East Asia, alongside low-score concentrations in sub-Saharan Africa and South Asia. National ministries therefore need city-resolved screening before selecting infrastructure priorities.

<!-- id:res1-p2 -->
Developmental advantages persist even when cities share comparable geographical bands (Fig. 1b,c). High-income cities outscore low-income and middle-income cities in 15 of 16 comparable longitude bands, with an average gap of 35.4 points, and in 13 of 14 latitude bands, with a gap of 27.9 points. Developmental separation extends along both coordinates, linking low resilience to capacity conditions across distant geographical settings. Developmental capacity gaps therefore persist across comparable geographical settings.

<!-- id:res1-p3 -->
Resident-weighted regional rankings can hide the fragility of the typical city (Fig. 1d). Oceania leads the population-weighted means at 82.3, ahead of Europe at 77.3, whereas equal-city means reverse this order to 72.7 and 76.0. Africa and South, Central and West Asia have equal-city means of 32.5 and 32.1, with 70.8% and 79.0% low-resilience cities. Monitoring both cities and residents prevents metropolitan success from obscuring secondary-city needs.

<!-- id:res1-p4 -->
The global city system separates into resilience regimes that a single mean cannot represent (Fig. 1e). The city-weighted mean is 46.5 and the population-weighted mean is 50.9, while the city-score interquartile range is 27.5 to 64.4. Density estimates show a low-score peak near 29, a transitional peak near 64, and a high-score shoulder near 82, with 18.8% of cities between 50 and 65. Population-weighted means are 81.2 in the Global North and 45.2 in the Global South, with city-score interquartile ranges of 73 to 89 and 26 to 58, respectively. Low-score concentrations coexist with a smaller high-resilience group, making the needs of the typical city more severe than the resident-weighted global score suggests. A resilience strategy must track the distribution of city conditions as well as population coverage.

@fig _figures/gciri_fpv_candidates_20261113/fig2_fpv_v2.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/fig2.txt | 图 1 | 全球城市空间分异格局与全球韧性赤字 (Fig. 1 | Global spatial differentiation regimes and the global resilience deficit)

<!-- id:res1-p5 -->
Strong national structure coexists with domestic differences large enough to change investment priorities. Between-country differences account for 88.0% of variance, leaving 12.0% within countries and a median city-score range of 23.0 points across 127 countries with at least three cities. Of these, 116 (91.3%) contain at least two weakest-capacity bottleneck types and 87 (68.5%) span at least two P1–P6 modes. Local hazard adjustment is larger in poorer settings, with modelled score-adjustment gaps between top and bottom hazard-ratio quartiles of 9.0 points in high-income countries versus 22.0 in low-income countries (Extended Data Fig. 2a,b). Low-income cities above one million residents average 20.5, versus 23.0 below 300,000 (Extended Data Fig. 2c), consistent with developmental differences in disaster vulnerability[formetta2019_vulnerability,teber2026_human_development]. Domestic gradients make a city-level capacity diagnosis necessary even where national rankings appear informative.

<!-- id:resval-h -->
### Multi-source empirical validation and council robustness

<!-- id:resval-p1 -->
National agreement and within-country activity gradients jointly support city-scale differentiation. Across 161 countries, unweighted country-mean GCIRI agrees with official GIRI at Pearson r = 0.979 and Spearman ρ = 0.965, compared with ρ = 0.89 across cities (Fig. 2a and Extended Data Fig. 3). Among 5,819 cities in 127 countries with at least three assessed cities, country-demeaned observed logged VIIRS intensity correlates with similarly demeaned pure capacities at Pearson 0.309–0.412 and GCIRI at 0.224, against -0.042 for comparative risk (Fig. 2b). The standardized restorative-on-nightlight OLS slope is 0.412. Country-demeaned pure-capacity GDP correlations at Pearson r = 0.350–0.476 in the 120-city within-country subset of 199 coordinate-matched cities, requiring at least three GDP matches per country, reinforce this differentiation. Together, national coherence and domestic activity associations support a common scale for comparing municipal capacities beyond national averages.


<!-- id:resval-p2 -->
Stronger capacities align with more reliable services and greater urban security across multiple reference systems. Country-mean GCIRI correlates with World Bank monthly outages at Spearman -0.713 across 113 countries and grid losses at -0.563 across 141 countries, while country-mean absorption correlates with outages at -0.785 (Fig. 2c,d). Across 57 EIU cities, total security correlates with GCIRI at Spearman 0.764 and absorption at Pearson 0.925, whereas infrastructure security gives 0.714 and 0.903. Numbeo quality of life correlates with GCIRI at Spearman 0.683 across 175 cities, and pollution with absorption at Pearson -0.727. FEMA comparisons across 184 US cities show negative social-vulnerability association alongside county–city differences (Extended Data Table 2). Convergence across service reliability, security and environmental conditions gives the capacity assessment empirical relevance for infrastructure screening.


<!-- id:resval-p3 -->
Structured two-round deliberation more than halves inter-model disagreement and improves same-day repeatability over every available individual model. Median inter-model spread falls from 13.1 to 5.8 points, and the historical 50-city comparison of 18-indicator city-mean ratings across two council runs yields Pearson r = 0.9983 and MAE = 1.21 points (Fig. 2e). Same-day repeats across 60 cities in 49 countries give council MAE of 0.6 points, below the 0.7 to 1.7 points of available individual models, while leave-one-member-out tier retention reaches 99.6%. Council national-indicator Spearman agreement is 0.706, tying DS-V4 at the top of the 0.627–0.706 single-model range. Individual model-minus-council Southern tilts span -4.3 to +10.7 points (Fig. 2f). Combining diverse judgements therefore reduces dependence on a single model's geographical tilt while maintaining high national agreement and stable comparative city classifications.

@fig _figures/gciri_fpv_candidates_20261113/fig6_validation_fpv_v2.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/fig6.txt | 图 2 | 多源实证与多智能体会审稳健性验证 (Fig. 2 | Multi-source empirical validation and multi-agent council robustness)


<!-- id:res2-h -->
### The global North–South divide and the middle-income resilience cliff

<!-- id:res2-p1 -->
A high national composite score can coexist with municipal capacities that remain modest. North and South denote development groups rather than hemispheres[haug2021_global_south]. Among 5,818 income-classified cities, 821 are Northern (14.1%) and 4,997 Southern (85.9%), with 44 unclassified. The 18 most populous multi-city countries cover 70.6% of assessed residents (Fig. 3a). Population-weighted national means are 80.4 in Brazil versus 80.1 in the United States, with 88.4% and 90.8% high-resilience cities. Brazil's favourable multi-hazard baseline buffers moderate pure capacities, with 86.6% risk-buffered P2 cities (Fig. 5a,d). China averages 65.1 with 90.0% transitional cities, whereas India averages 34.1 with 92.5% low-resilience cities. Bangladesh and DR Congo average 20.4 and 17.3, with 100.0% and 95.1% low-resilience cities. Composite country rankings therefore require a separate reading of local hazard buffering and municipal capability.

<!-- id:res2-p2 -->
The steepest resilience loss occurs within the middle-income ladder rather than at its poorest end (Fig. 3b). Southern cities average 41.0, or 51.4% of the Northern mean 79.9. High-resilience shares are 81.0% in the North and 6.0% in the South, while low-resilience shares are 0.6% and 54.9%. A randomly selected Northern city outscores a Southern city with 95.2% pairwise probability. The South contains 1.19 billion residents of low-resilience cities, representing 43.4% of its assessed population. Across income tiers, mean GCIRI descends from 79.9 to 58.6, then by 27.7 points to 30.9, and finally to 22.6. The 27.7-point separation concentrates the developmental divide within the middle-income city system, making lower-middle-income municipalities a priority for infrastructure and institutional finance.

<!-- id:res2-p3 -->
The largest North–South capacity gap lies in restoration rather than physical absorption. Northern absorptive, response, and restorative means are 71.5, 71.0, and 68.8, compared with 37.2, 36.4, and 33.1 in the South. Southern strengths reach 52.0%, 51.2%, and 48.2% of Northern levels, and the gaps widen from 34.3 to 34.6 and 35.6 points. Low-income means fall to 13.0, 12.1, and 11.3. Because these six-indicator means exclude hazard inputs, they distinguish capacity differences from the Southern comparative risk baseline, which averages 2.3 times the Northern level. Alongside income-group composite means of 79.9, 58.6, 30.9 and 22.6 (Fig. 3c), these unmixed capacities show that developmental disadvantage extends beyond hazard exposure into every stage of service resilience. Protection programmes should pair physical upgrades with the recovery systems that exhibit the larger deficit.

<!-- id:res2-p4 -->
Regional averages conceal lower-middle-income groups whose low-resilience burden approaches universality (Fig. 3d). High-income region groups have 0.0% low-score cities across Europe, Oceania, East and Southeast Asia, and South, Central and West Asia, compared with 2.0% in the Americas. Population-weighted share increases from 0.2% in high-income cities to 7.0% in upper-middle-income cities, 65.4% in lower-middle-income cities, and 94.4% in low-income cities. Lower-middle-income equal-city group shares range from 59.4% to 94.6%, while low-income shares reach 96.8% in Africa and 100.0% in South, Central and West Asia. Regional population-weighted burdens range from 3.9% in Oceania and 4.7% in Europe to 63.3% in Africa and 64.9% in South, Central and West Asia. Region-by-income targeting identifies concentrated deficits that continent-wide averages would dilute.

@fig _figures/gciri_fpv_candidates_20261113/fig3_fpv_v2.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/fig3.txt | 图 3 | 全球南北鸿沟与中等收入韧性断崖 (Fig. 3 | The global North–South divide and the middle-income resilience cliff)

<!-- id:res3-h -->
### Infrastructure recovery blind spot and scale-capacity mismatch in megacities

<!-- id:res3-p1 -->
Restoration is the most widespread unmixed-capacity bottleneck, revealing an infrastructure recovery blind spot (Fig. 4a). Absorptive, response, and restorative strengths fall below 40 in 48.5%, 48.6%, and 55.3% of cities. Within-city comparisons identify restoration as the minimum in 3,551 cities, or 60.6%, compared with 1,190 cities, or 20.3%, for absorption and 1,121 cities, or 19.1%, for response. Fractional allocation of minima within the 0.011-point tolerance raises the restorative share to 63.1%, accounting for 437 near-tied cities. Restorative minima recur across resilience tiers (Extended Data Table 1), placing service recovery alongside physical protection as a widespread municipal planning need.

<!-- id:res3-p2 -->
The global recovery diagnosis holds across five regions, but the Americas follow a different balance (Fig. 4b). Restorative weakness accounts for 80.0% of cities in East and Southeast Asia, 60.1% in South, Central and West Asia, 55.3% in Africa, 53.8% in Oceania, and 48.6% in Europe, where response accounts for 37.1%. The Americas instead show nearly balanced absorptive and restorative shares of 42.4% and 38.3%, converging to 40.4% and 40.9% under fractional tie allocation. The near balance in the Americas points towards joint absorptive and recovery investment, whereas restoration leads the regional agenda elsewhere.

<!-- id:res3-p3 -->
Megacities reverse the dominant global bottleneck from restoration to absorption (Fig. 4c). Restorative weakness accounts for 68.1% of cities with 0.1 to 0.3 million residents and 53.1% with 0.3 to 1 million, declining to 26.0% at 1 to 5 million and 7.7% at 5 to 10 million. Absorptive weakness rises across the same classes from 13.2% and 26.6% to 52.4% and 78.8%. Among 35 cities with at least 10 million residents, 33, or 94.3%, are absorptive-weakest. The small-city restorative to large-city absorptive shift persists within all four income strata. Removing research and technology indicators lowers the global restorative-weakest share to 29.6%, and additionally removing economic complexity lowers it to 21.2%, while the 94.3% megacity absorptive share remains unchanged (Methods). Physical absorption remains the dominant megacity bottleneck across restorative definitions, making metropolitan protection a consistent priority within this scale-capacity mismatch despite changes in global restorative prevalence.

<!-- id:res3-p4 -->
Larger city classes show greater restorative than absorptive advantages (Fig. 4d). From the smallest class to megacities, population-weighted restoration rises by 31.9 points using unrounded values (35.2 to 67.2 when rounded), response by 25.9 (38.8 to 64.7), and absorption by 14.6 (40.3 to 54.9). Restoration exceeds absorption by 12.3 points in megacities, whose mean GCIRI is 55.1 versus 45.2 in the smallest class. Across this cross-sectional size gradient, the restorative advantage is more than twice the absorptive advantage. Larger cities therefore retain a relative physical-protection deficit even where response and recovery capacities are stronger.

<!-- id:res3-p5 -->
Affluent megacities share relative absorption deficits with large Southern centres (Fig. 4e). Of 35 megacities, 30 have strictly positive gaps, defined as the lower of response and restoration minus absorption, three have exact zero-point ties, and two have negative gaps. Deterministic labels assign 33 to absorption, two to response, and none to restoration. The 14 largest positive gaps range from London at 8.8 points to São Paulo at 23.3, including Mumbai at 21.2 (Fig. 4e). London combines absorption 77.5 with response 86.3, whereas São Paulo combines absorption 44.2 with response 67.5 and restoration 72.5. London and São Paulo thus share the direction of imbalance but differ markedly in absolute protection, requiring investment priorities calibrated to both the bottleneck and the underlying capability level.

@fig _figures/gciri_fpv_candidates_20261113/fig4_fpv_v2.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/fig4.txt | 图 4 | 基础设施恢复盲区与超大城市规模能力错位 (Fig. 4 | Infrastructure recovery blind spot and scale-capacity mismatch in megacities)

<!-- id:res4-h -->
### Six archetypal modes and customized development strategies

<!-- id:res4-p1 -->
A shared composite rank can place cities on opposing investment pathways. Six archetypal modes translate these diagnoses into differentiated national programmes (Fig. 5a and Methods). Compound-low P5 and mixed-transition P3 comprise 42.8% and 29.1% of cities. Among 127 countries with at least three cities, 118 have a leading mode at least ten percentage points ahead of the runner-up. Germany is predominantly P1 (92.5%), Brazil P2 (86.6%), and India P5 (81.1%), while the United States, China, and Japan retain substantial secondary cohorts. Across 81 threshold settings, median adjusted Rand index is 0.843 (interquartile range 0.796 to 0.901, minimum 0.744), and median label retention is 91.5% (minimum 86.5%). The persistence of national portfolios across threshold settings supports programmes organized around dominant needs, with separate tracks for secondary city cohorts.

<!-- id:res4-p2 -->
A common absorptive bottleneck spans megacities with sharply different composite resilience (Fig. 5b). The 22 absorptive-minimum megacities in the designated ternary window span widely separated composite scores, including Manila at 34.8, New Delhi at 35.4, Jakarta at 44.5 and São Paulo at 83.2. Similar relative capacity composition thus coexists with large differences in hazard-adjusted scores. The P5-to-P3 and P2-to-P1 centroid benchmarks distinguish coordinated capacity rebuilding from correction of residual imbalance. Project selection needs both the absolute level of municipal capability and the capacity that lags within each city.


<!-- id:res4-p3 -->
Compound weakness dominates Southern portfolios while high-score Northern cities split between balanced and buffered modes (Fig. 5c). P5 and P6 together comprise 47.0% globally, 0.6% in the North, and 54.9% in the South. Northern cities predominantly fall in P1 (60.0%) and P2 (21.0%), whereas Southern cities predominantly fall in P5 (50.0%) and P3 (31.0%). Low-income cities are 95.8% P5. Regional P5 and P6 burdens range from 7.5% in Europe to 79.0% in South, Central and West Asia. Southern portfolios consequently require coordinated foundational investment at a scale quite different from the targeted correction of residual weaknesses in many Northern cities.

<!-- id:res4-p4 -->
Nearly equal headline scores can hide capacity gaps exceeding twenty points (Fig. 5d). P1 and P2 average 84.0 and 80.0 in GCIRI, yet P1 has absorptive, response, and restorative means of 74.2, 74.0, and 72.9, compared with 53.9, 54.0, and 51.7 in P2. The restorative gap is 21.2 points despite their shared high-score tier, consistent with favourable risk baselines buffering constrained capacities. P3 and P4 likewise average 56.2 and 57.5, while P5 and P6 average 25.9 and 29.0, but their mixed and concentrated deficits imply different investment priorities. Capacity-backed and hazard-buffered high scores therefore imply different reserves for sustaining services, while the balance of deficits distinguishes coordinated investment from targeted repair in lower tiers.

<!-- id:res4-p5 -->
Uniform infrastructure programmes obscure the distinction between repairing one bottleneck and rebuilding several capacities. P5 cities need coordinated institutional, fiscal and lifeline investment towards the more developed P3 capacity profile. P3 cities require multi-capacity improvement, whereas P4 cities call for concentrated bottleneck repair. P2 cities need stronger capacities beneath their high composite scores, and absorptive-weakest megacities warrant drainage, network redundancy and physical protection adapted to local conditions. P5-to-P3 and P2-to-P1 benchmarks translate these contrasts into different planning objectives. Matching the scope of investment to mixed or concentrated deficits provides a practical basis for customized development strategies.

@fig _figures/gciri_fpv_candidates_20261113/fig5_fpv_v2.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/fig5.txt | 图 5 | 六类典型模式与因地制宜的定制化发展策略 (Fig. 5 | Six archetypal modes and customized development strategies)


<!-- id:sec-discussion -->
## Discussion

<!-- id:disc1-h -->
### Interpreting the disaster paradox through developmental buffering of urban hazards

<!-- id:disc1-p1 -->
Catastrophic losses in affluent cities and disproportionate mortality in poorer regions reflect two different dimensions of infrastructure resilience. The Los Angeles fires and Iberian blackout expose how intense hazards and cascading lifeline failures can overwhelm wealthy urban systems[qiu2025_la_wui_fires,konstantinoudis2026_iberian_blackout], while storm mortality is 8.2-fold higher in low-human-development regions[teber2026_human_development]. Separating hazard buffering from municipal capability clarifies this apparent paradox. High composite scores can coexist with absorption deficits, whereas poorer cities face both adverse hazard conditions and weaker capacities to sustain and restore services. The 1.19 billion Southern residents in low-resilience cities and the 27.7-point middle-income gap locate the urban systems where these burdens converge[fankhauser2014_adaptation_deficit].


<!-- id:disc1-p2 -->
Investment must build the institutions that turn physical protection into sustained service continuity. The concentration of deficits in lower-middle-income cities makes recovery planning, utility coordination and fiscal preparedness relevant alongside asset construction[fankhauser2014_adaptation_deficit]. As settlement expansion into flood zones outpaces expansion into safer terrain[rentschler2023_flood_zones], financing drainage without the capacity to operate, repair and restore networks leaves a substantial share of urban vulnerability unresolved. Coordinating these functions connects the developmental resilience divide to the service and inclusion objectives of Sustainable Development Goal 11[un2015_agenda2030].


<!-- id:disc2-h -->
### Institutional dimensions of the recovery blind spot and scale-capacity mismatch in megacities

<!-- id:disc2-p1 -->
The recovery blind spot is consistent with uneven institutional and technical capacity across the urban hierarchy, while the megacity bottleneck lies in physical absorption. Under the full six-indicator construct, restoration is weakest in 60.6% of cities. The share falls to 29.6% when research and technology are removed, and to 21.2% when economic complexity is also excluded. This sensitivity is consistent with a concentration of higher-order innovation and complex-economy capabilities in metropolitan hubs, while more than one-fifth of cities remain recovery-constrained when the construct retains education, government effectiveness and human development (Methods). In contrast, 94.3% of megacities remain absorptive-weakest across both restorative ablations, and the small-city recovery to metropolitan absorption gradient persists within every income stratum. The contrasting diagnoses distinguish broad recovery institution-building from the physical-protection needs of metropolitan systems.


<!-- id:disc2-p2 -->
Metropolitan concentration can support recovery readiness while leaving dense urban systems physically exposed. National administrative functions, fiscal backstops and technical expertise tend to concentrate in major centres, offering plausible support for higher restorative ratings. Coastal and delta density, informal settlement pressure and ecological strain can simultaneously outpace drainage, housing protection and network redundancy. Absorptive gaps in Mumbai, Jakarta, Manila, Lagos and Dhaka (Fig. 4e) illustrate the resulting planning concern across large Southern centres, alongside the broader size-class distribution in Extended Data Fig. 2d. Megacity utilities therefore need to strengthen protection and redundancy even where administrative response and recovery systems are comparatively developed.


<!-- id:disc2-p3 -->
Pre-disaster recovery readiness provides an investment window before broader development conditions mature. Lifeline repair plans[hallegatte2019_lifelines], microgrids sustaining hospitals and pumps[ottenburger2024_microgrids], contingency funds, spare parts and district-level restoration monitoring offer concrete priorities. Puerto Rico's prolonged restoration after Maria underscores the value of preparing these arrangements before disruption[roman2019_maria], consistent with Sendai's build-back-better priority[undrr2015_sendai]. Risk-buffered P2 cities can establish recovery arrangements before rare extremes, expanding P3 and P4 cities can embed them in new networks, and P5 and P6 cities require foundational water, power and health-service finance.


<!-- id:disc3-h -->
### Multi-scale governance pathways from six archetypal modes to customized development strategies

<!-- id:disc3-p1 -->
Six archetypal modes convert similar resilience scores into different investment objectives. Capacity-backed P1 and risk-buffered P2 cities need different levels of reinforcement beneath their high scores. Within transition and low-resilience tiers, P3 versus P4 and P5 versus P6 distinguish broadly mixed deficits from concentrated bottlenecks. This distinction gives finance ministries and utilities a basis for choosing coordinated programmes where several capacities lag together and targeted intervention where one dimension binds. The policy contribution lies in connecting comparative city diagnosis to the scope and sequence of investment.


<!-- id:disc3-p2 -->
Developmental context determines when these differentiated programmes can be implemented. In the Global North, aging lifelines and climate extremes place renewed pressure on P2 and transition P3 cities, as the 2025 Iberian blackout illustrated[konstantinoudis2026_iberian_blackout], strengthening the case for faster recovery protocols and grid stress-testing beyond historical hazard norms[wang2026_green_grid]. In upper-middle-income Southern countries led by P3, P4 and P2, rapid construction offers a window to embed balanced capacities before infrastructure imbalances become entrenched[elmqvist2019_urban_century]. In lower-middle- and low-income countries dominated by P5, foundational engineering needs to be paired with inclusive growth and international finance[fankhauser2014_adaptation_deficit,un2015_agenda2030]. Customized development strategies therefore require both capacity-specific priorities and financing schedules matched to municipal resources.


<!-- id:disc3-p3 -->
National portfolios provide a common planning scale while preserving differences among cities. In 118 of 127 multi-city countries, leading modes can anchor national programmes, with secondary tracks for other cohorts in countries such as the United States, China and Japan. Municipal capacity profiles then identify the projects relevant within each track. These pre-disaster baselines complement Sustainable Development Goal 11 targets 11.5 and 11.b, which emphasize disaster losses and risk-reduction policies[un2015_agenda2030,un2017_sdg_indicators]. Repeated city assessment can connect national finance allocation with municipal implementation and provide a comparative benchmark for SDG and Sendai monitoring.


<!-- id:disc4-h -->
### Assessment boundaries and future research directions

<!-- id:disc4-p1 -->
GCIRI provides macro-scale pre-disaster screening that complements site-specific probabilistic asset-loss engineering. Rubric-anchored multi-agent deliberation estimates relative cross-sectional capacity structure against frozen global priors (Supplementary Note 1), making longitudinal outage and night-light recovery trajectories a natural next reference for observed service performance. The inherited GIRI trapezoid perimeter geometry also produces minor inverse score sensitivity in the low-loss regime. Isolating this composite sensitivity retains 99.2% of low-tier, 99.5% of high-tier and 98.7% of mode assignments, while unmixed capacities keep actionable bottleneck diagnosis separate from composite trapezoid integration. Together, these distinctions define how global screening can inform the selection of cities and capacities for detailed engineering and service-recovery assessment.


<!-- id:disc4-p2 -->
Three research directions can connect this global screening capability to infrastructure decisions. Multi-year night-time light recovery and outage records can link city profiles to observed restoration and changing bottlenecks. High-resolution asset inventories and cascade models can refine local network diagnosis in data-scarce Southern cities[montfort2025_stocktake]. Municipal co-evaluation of investment packages through AI-enabled Sustainable Development Goal planning can then test which combinations improve services under local financial and institutional constraints[vinuesa2020_ai_sdgs]. Connecting these directions would bring comparative urban baselines closer to the service outcomes sought by Sustainable Development Goal 11 and the Sendai Framework.


<!-- id:sec-methods -->
## Methods

<!-- id:meth1-h -->
### Global city data and study design

<!-- id:meth1-p1 -->
The assessment combines urban centre boundaries, official national GIRI baselines[CardonaGIRI2023], multi-hazard and population grids, and multi-agent city estimates (Extended Data Fig. 1). City polygons link hazard and population grids. The council estimates 18 absorptive, response and restorative indicators. Independent of ratings, local multi-hazard intensity relative to population-weighted national rasters adjusts national physical risk. Risk and council capacities determine GCIRI via Moncho's equation and theoretical GIRI trapezoid geometry. Unmixed six-indicator capacities support spatial, bottleneck and pattern analyses.

@fig _paper/gciri_full5862_spine_20260704/figure1_author_revised_20261017/fig1_method_architecture_claude_consul.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/fig1.txt | 扩展数据图 1 | 全球城市基础设施韧性评估的多智能体架构 (Extended Data Fig. 1 | Multi-agent architecture for global city infrastructure resilience assessment)

<!-- id:meth1-p2 -->
The study covers urban centres[dijkstra2021_degurba] with at least 100,000 residents in the 2025 population field, using the Global Human Settlement Layer Urban Centre Database (UCDB) boundaries[melchiorri2024_ucdb,ecjrc2025_ucdb_r2024a] and population data[pesaresi2024_ghsl]. Of 5,944 UCDB urban centres meeting the population threshold, 83 in territories without an official national GIRI baseline are excluded, leaving 5,861 UCDB centres plus administrative Shenzhen (added because UCDB merges the Pearl River Delta across municipal borders), yielding 5,862 cities in 161 countries. The Shenzhen record carries the same coordinates, country metadata, population, and hazard fields as the other cities. Boundary sensitivity compares administrative Shenzhen (17.60 million residents, GCIRI 73.2) alongside the merged Pearl River Delta polygon (Guangzhou UCDB 10933, 42.99 million, GCIRI 68.0) with excluding Shenzhen or deducting its population from the parent polygon. Population-weighted means change by at most 0.24 points in China (65.08 versus 64.84 or 65.00), 0.25 in East and Southeast Asia (59.01 versus 58.76 or 58.85), and 0.12 globally (50.93 versus 50.81 or 50.84).

<!-- id:meth2-h -->
### Multi-agent estimation of city indicators

<!-- id:meth2-p1 -->
Eighteen resilience indicators are organized into three groups of six following the GIRI framework[CardonaGIRI2023]. Absorptive indicators represent building safety, ecosystem conditions, income equity, social safety, housing conditions, and infrastructure quality. Response indicators represent mobile connectivity, public integrity[kaufmann2011_wgi], financial buffers, logistics, economic stability, and governance stability. Restorative indicators represent education, economic complexity[hidalgo2009_complexity], government effectiveness[kaufmann2011_wgi], human development, research and development, and technological achievement. City-specific definitions adapt the national constructs to the urban scale. Full indicator names and the 21-tier numerical conversion scale (spanning 2.5 to 97.5 in five-point increments except A- = 80.0 between B+ = 77.5 and A = 82.5) are given in Supplementary Note 1.

<!-- id:meth2-p2 -->
The eight council models are DeepSeek V4 Flash, GPT-5 nano, Gemini 2.5 Flash-Lite, Llama 4 Scout, Doubao Seed 2.0 Mini, GLM-4 Flash, Qwen Flash, and Moonshot v1 128k, with Gemini 2.5 Flash-Lite also serving as the Consul. In the first round, each model receives the city and country identifiers, the indicator definition, anchor-city benchmarks, and the 21-tier rating scale (Extended Data Fig. 1). Each model returns a tier, rationale, and strong, medium or weak confidence. In the second round, models review anonymized first-round peer opinions and either retain or revise their ratings with a justification[dalkey1963_delphi,Khan2024Persuasive]. Indicator-level coverage varies across eight members, whereas complete-profile single-model baselines exclude Moonshot (Methods comparison). The Consul normalizes model aliases before excluding unsupported extremes. External web search was disabled across all 5,862 baseline assessments. Uniform prompts use the 18 rubrics and 20 anchors frozen before assessment, plus peer deliberation.

<!-- id:meth2-p3 -->
Retained second-round tiers are converted to prescribed numerical values and averaged with confidence weights of 1.5, 1.0, and 0.5 for strong, medium, and weak support[schoenegger2024_silicon]. The weighted mean is mapped to the nearest permitted tier, which provides the final indicator score. If the Consul excludes every rating of a city indicator, all valid second-round ratings are averaged. Across all 105,516 city-indicator evaluations, 0.92% of cells that encountered content-filter blocks or gateway timeouts during initial aggregation underwent automated prompt-neutralization rescue, and the remaining 0.27% without a Consul decision used the unweighted arithmetic mean of valid round tier midpoints. A conservative lexical city-evidence marker heuristic flags 88.7% of R1 and 90.3% of R2 evaluations as lacking explicit city-named statute or project tokens. Evidence-strength proportions are 74.0% weak, 25.6% medium, and 0.42% strong in R1, versus 36.1%, 63.6%, and 0.27% in R2. The literal regex matches four-digit years, percentages, and listed Chinese or English infrastructure and governance tokens. Anti-hallucination prompts require lower confidence without explicit evidence. These flags do not independently verify evidence. Replacing confidence weights with equal averaging across retained R2 models yields Pearson correlations of 0.9997, 0.9996, and 0.9991 for absorptive, response, and restorative strengths across all 5,862 cities, respectively (0.9993, 0.9993, and 0.9986 after tier quantization).

<!-- id:meth2-p4 -->
All rated indicators are oriented so that larger values indicate better conditions. Their six-item arithmetic means on the common 0–100 rubric scale define unmixed absorptive indicator strength $S_A=100f$ (where $f\in[0,1]$ is the absorptive resilience factor), response strength $S_R$, and restorative strength $S_T$. Every city capacity map, cross-capacity bottleneck comparison, and six-pattern classification uses these three unmixed six-indicator strengths $(S_A, S_R, S_T)$ directly, avoiding conflation between indicator capacities and physical hazard risk. The vulnerability aggravation factor entering Moncho's equation is $F=1-f$, and the response deficit entering the trapezoid geometry is $D_R=100-S_R$.

<!-- id:meth3-h -->
### Comparative hazard-adjusted city physical-risk baseline

<!-- id:meth3-p1 -->
To differentiate subnational hazard environments without claiming city-level probabilistic catastrophe accounting of exposed capital stock, national physical risk $R_n$ from GIRI[CardonaGIRI2023] is adjusted solely by a comparative local multi-hazard ratio $H$[cardona2012_ipcc_determinants,Peduzzi2009DRI]. Neither population-times-nightlight proxies nor absorptive indicator vulnerability ratios are multiplied into $R_c$, eliminating both exposure-proxy distortion against national capital stock and double-counting of $F$ between risk construction and Moncho's equation. Hazard ratios use eight GIRI multi-hazard layers, earthquake, flood, tropical cyclone, drought, earthquake-induced landslide, rainfall-induced landslide, tsunami, and storm surge[giri2023_platform]. For the six gridded inland and atmospheric hazards, each city's polygon mean is divided by the population-weighted national mean computed across all valid 30-arcsecond WorldPop 2020 grid cells[tatem2017_worldpop,stevens2015_rf] within the corresponding Natural Earth 10m national boundary across all 161 countries. For coastal tsunami and storm-surge point datasets, city means within a 25 km coastal buffer are compared against unweighted national means of all coastal points in the same country. Because the national denominator is computed over full national territory rather than over sampled cities, $H$ is strictly invariant to city selection and non-degenerate across all 25 sole-city countries in the dataset. Missing or nationally zero hazard layers are omitted from a city's arithmetic mean $H$, whereas valid zero local hazard values (such as zero flood intensity in elevated cities where national flood hazard is positive) are retained. Data sources and spatial rules are detailed in Supplementary Note 2.

<!-- id:meth3-p2 -->
Comparative city physical risk is computed directly as a sublinear power-law shrinkage of $H$ with smooth upper-tail saturation, $$R_c=\mathcal{S}\!\left(R_n H^{\alpha_H}\right),\qquad \mathcal{S}(x)=x\ (0\le x\le 0.95),\quad \mathcal{S}(x)=0.95+0.05[1-\exp(-(x-0.95)/0.05)]\ (x>0.95),$$ with baseline elasticity $\alpha_H=0.8$ (sensitivity across $\alpha_H\in[0.4,1.0]$, pure national risk $\alpha_H=0$, and the national GIRI null model in Supplementary Note 3 and Supplementary Table 4). Sublinear shrinkage ($\alpha_H<1$) regularizes noisy single-pixel hazard extremes toward the national baseline while preserving within-country hazard ordering, and $\mathcal{S}$ smoothly bounds the top 17.7% of cities where $R_n H^{0.8}>0.95$ within $[0,1]$ without hard clipping. Here $R_c$ represents a dimensionless comparative hazard-adjusted risk index rather than city-scale expected annual loss.

<!-- id:meth4-h -->
### GCIRI construction via Moncho's equation and theoretical GIRI trapezoid normalization

<!-- id:meth4-p1 -->
GCIRI follows the published GIRI performance-trapezoid geometry and Moncho's total-risk equation[CardonaGIRI2023]. Given absorptive aggravation $F=1-f\in[0,1]$, response deficit $D_R=100-S_R\in[0,100]$, restorative strength $S_T\in[0,100]$, and comparative risk $R_c\in[0,1]$, loss depth at physical risk $r\in[0,1]$ is governed by Moncho's equation $R_T=R_{\mathrm{Ph}}(1+F)$ scaled to the 0–100 performance axis, $$L(r)=50r(1+F),\qquad \theta=(10+0.7S_T)\frac{\pi}{180},\qquad q(r)=\frac{L(r)}{\tan\theta}.$$ Here $L(r)\in[0,100]$ is loss depth, $\theta\in[10^\circ,80^\circ]$ is recovery slope angle, and $q(r)$ is horizontal recovery duration[bruneau2003_framework,cimellaro2010_framework].

<!-- id:meth4-p2 -->
The disruption trapezoid has area and perimeter $$A(r)=\frac{1}{2}[2D_R+q(r)]L(r),\qquad P(r)=2D_R+q(r)+L(r)+\sqrt{L(r)^2+q(r)^2},$$ with $A(0)/P(0)=0$ in the zero-shock limit. Over the theoretical domain $r\in[0,1]$, $F\in[0,1]$, $D_R\in[0,100]$, and $\theta\in[10^\circ,80^\circ]$, setting worst-case loss and response deficit ($L=100$, $D_R=100$) and $x=q/L=\cot\theta$ yields $$A/P=\frac{50(2+x)}{3+x+\sqrt{1+x^2}},\qquad \sup \frac{A}{P}=\frac{250}{9}\approx 27.778\quad\text{at }x=\frac{4}{3}\ \bigl(\theta=\arctan(3/4)\approx 36.87^\circ\bigr)$$ (whereas at $\theta=10^\circ$ the ratio is $50(2+\cot 10^\circ)/(3+\cot 5^\circ)\approx 26.581$). Using this exact analytical supremum $250/9$ gives the parameter-free normalization $$\mathrm{GCIRI}=\mathrm{clip}\!\left(100\left(1-\frac{A(R_c)/P(R_c)}{250/9}\right),\,0,\,100\right),$$ evaluated directly in closed form at $R_c$. This parameter-free theoretical normalization uses zero fitted regression coefficients, guarantees $\mathrm{GCIRI}=100$ when $R_c=0$, reproduces official 170-country GIRI rankings at Spearman $\rho=0.994$, and correlates at $\rho=1.0000$ (median rank shift 0) with empirical min-max scaling across the 5,862 cities (Supplementary Note 1 and Supplementary Table 4). This closed-form theoretical normalization replaces legacy 170-country empirical shrinkage scaling. Extended Data Fig. 6 visualizes the relationship induced by comparative risk and the composite score.

<!-- id:meth4-p3 -->
Because $P(r)$ contains the hypotenuse $\sqrt{L^2+q^2}$ alongside $2D_R+q+L$, differentiating $-A/P$ with respect to $q$ at fixed $y=L(R_c)>0$ shows that increasing $S_T$ (decreasing $q$) lowers $A/P$ when $y\sqrt{y^2+q^2}+y^2 > 2D_R q$ (large loss depth relative to response deficit) but slightly raises $A/P$ when $y\sqrt{y^2+q^2}+y^2 < 2D_R q$ (small loss depth coupled with wide $D_R$, where perimeter shrinks proportionally faster than area). In the 5,862-city dataset, 67.0% of cities lie in this small-loss regime at baseline ($59.4\%$ decrease by more than 0.01 points under a ten-point $S_T$ increase, Extended Data Table 3, Supplementary Fig. 1, and Supplementary Table 2). Rather than altering the published GIRI area-to-perimeter formula, this geometric boundary is disclosed explicitly and paired with unmixed reporting of $(R_c, L(R_c), S_A, S_R, S_T)$ alongside composite GCIRI. Among the 3,480 cities (59.4%) whose GCIRI falls by more than 0.01 points under a ten-point restorative-strength increase, the median score change is -0.36 points (interquartile range -0.84 to -0.15, maximum drop -2.50). Isolating this composite change retains 99.2% of low-resilience classifications (5,813 of 5,862), 99.5% of high-resilience classifications (5,834), and 98.7% of P1–P6 labels (5,785). Weakest-capacity diagnostics use unmixed strengths before trapezoid integration.

<!-- id:meth5-h -->
### Income-defined North–South classification

<!-- id:meth5-p1 -->
Country income and region labels are assigned at the ISO3 country level following World Bank income groups and six UN M49 macro-regions. For the North–South comparison, cities in high-income countries form the Global North, and cities in upper-middle-, lower-middle- and low-income countries form the Global South[haug2021_global_south]. This grouping covers 5,818 cities. 44 cities in territories without World Bank income assignments are excluded only from grouped income summaries.

<!-- id:meth5-p2 -->
Display profiles in Fig. 1b, c use Gaussian kernel smoothing[nadaraya1964_regression] with bandwidths of 4.5 degrees latitude and 6.5 degrees longitude. Global means and kernel-weighted 25th to 75th percentile city-score bands are shown alongside Northern and Southern trends, with trends omitted where effective weighted sample size is below 10. The percentile bands describe local score distributions rather than confidence intervals for a mean. Source data retain 16 bandwidth sensitivity profiles spanning 2.5 to 7.5 degrees and separate standard-error diagnostics using six degrees longitude and four degrees latitude.

<!-- id:meth6-h -->
### Statistical analysis

<!-- id:meth6-p1 -->
City-wide statistics describe all 5,862 assessed cities, while external benchmark correlations report scope-specific p values. Peaks of the global GCIRI distribution are located on a Gaussian kernel density estimate with Scott's bandwidth. Comparisons use 10-degree longitude and 5-degree latitude bands with at least five Northern and five Southern cities. The probability that a Global North city outscores a Global South city is calculated over all pairs of cities from the two groups with exact ties weighted at 0.5, a common-language effect size related to Cliff's delta[cliff1993_dominance]. Within each income group, cities are ranked by the local hazard ratio $H$, and the modelled score adjustment $\mathrm{GCIRI}(R_c)-\mathrm{GCIRI}(R_n)$ (as well as raw GCIRI) is compared between top and bottom quartiles (Extended Data Fig. 2a,b). City-size classes use the 2025 population field with breaks at 0.3, 1, 5 and 10 million residents (Extended Data Fig. 2c,d). Between-country variance share is the city-weighted variance of country mean GCIRI divided by total variance, and within-country ranges are calculated across the 127 countries with at least three assessed cities. Each city receives equal weight, and population totals sum 2025 urban-centre populations. Every statistic is reproducible from the deposited city table and code. Figure 4d uses 300 within-bin city-resampling bootstrap replicates, seed 20261113, weighted by 2025 population across five size classes, displaying 24 curves while retaining 2.5th to 97.5th percentile intervals in Source Data.

<!-- id:meth7-h -->
### Weakness diagnosis and development priorities

<!-- id:meth7-p1 -->
The relative lowest-scoring capacity is the minimum of the three unmixed six-indicator strengths $S_A$, $S_R$, and $S_T$. Because all three strengths are arithmetic means of six indicators rated on the identical 21-tier 0–100 rubric scale, direct comparison is scale-consistent and free of hazard-baseline confounding. Restorative strength lies below response strength in 71.4% of cities. The within-city capacity spread is $\max(S_A,S_R,S_T)-\min(S_A,S_R,S_T)$. Expressing each strength as a deficit from 100, the deficit gap equals the largest minus second-largest deficit. Direct floating-point minima are exactly tied in 362 rows of the canonical and mode tables. Rounding strengths to two decimals yields 437 ties, also the count within 0.011 points plus a numerical tolerance of one billionth. Deterministic labels resolve ties in absorptive, response, then restorative order, and tie-neutral fractional shares split minima within 0.011 points equally across tied dimensions. Within-income comparisons contrast cities below 0.3 million residents with those of at least 5 million. Restorative-weakest shares in the smaller group and absorptive-weakest shares in the larger group are 70.5% (539 cities) and 86.7% (15) in high-income countries, 74.3% (1,294) and 89.7% (29) in upper-middle-income countries, 68.4% (1,749) and 84.2% (38) in lower-middle-income countries, and 46.9% (369) and 60.0% (5) in low-income countries. Removing Research and Development and Technological Achievement, then additionally Economic Complexity, leaves four- and three-indicator restorative constructs. The latter retains education, government effectiveness, and human development. Global restorative-weakest shares fall from 60.1% before storage rounding (60.6% afterward) to 29.6% and 21.2%, respectively (31.2% and 23.8% under fractional ties). Both variants retain 94.3% absorptive-weakest megacities (33 of 35). Additional plotted absorptive gaps are 9.2 points in Lima, 20.8 in Bengaluru, and 21.7 in both Manila and Lagos.

<!-- id:meth7-p2 -->
Transition includes 40 but excludes 70. The six resilience weakness patterns combine GCIRI score tiers ($\ge 70$ high, $40\text{–}70$ transition, $<40$ low) with pure capacity structure. Within the high-resilience tier ($\mathrm{GCIRI}\ge 70$), cities satisfying $\min(S_A,S_R,S_T)\ge 60$ and capacity spread $<10$ points are classed as P1 (balanced high resilience), while the remaining high-GCIRI cities ($\min(S_A,S_R,S_T)<60$ or spread $\ge 10$) are classed as P2 (risk-buffered or imbalanced high resilience). Here 60 marks the rubric B-tier threshold separating strong (A and B) from moderate or weak (C to F) capacities, and 10 points corresponds to two five-point rubric tiers. Within the transition and low-resilience bands, a deficit gap below 8 points defines mixed weakness (P3 mixed-deficit transition, P5 compound low resilience) and a deficit gap of at least 8 points defines concentrated single-capacity weakness (P4 single-bottleneck transition, P6 single-deficit low resilience).

<!-- id:meth7-p3 -->
Pattern shares are calculated globally, for the Global North and Global South, across income groups, and across six macro-regions. Country portfolios report percentages across P1–P6 alongside country mean GCIRI. Development priorities correspond to maintaining broad strengths (P1), improving residual weaknesses (P2), coordinating capacity improvement (P3), targeting a dominant weakness (P4), building foundational capacities (P5), and strengthening a severe single deficit (P6).

<!-- id:meth7-p4 -->
The country map in Fig. 5a displays a dominant pattern where at least three cities are assessed and the leading pattern exceeds the runner-up by at least ten percentage points. Other eligible countries are marked as mixed. The ternary display in Fig. 5b closes the three unmixed strengths to unit sum and uses an equilateral sub-simplex with lower composition bounds of 0.19 for absorption, 0.19 for response, and 0.16 for restoration. Its centroid inset shows descriptive covariance ellipses scaled to 0.1 standard deviations, and its separate megacity inset retains 22 cities within the specified window. Pattern classification uses the untransformed strengths. Eligible countries cover 99.3% of cities (5,819 of 5,862), representing 99.0% of assessed population.

<!-- id:meth7-p5 -->
Focused threshold sensitivity varies the low GCIRI boundary across $\{38,40,42\}$, the high boundary across $\{68,70,72\}$, the deficit-gap threshold across $\{6,8,10\}$, and the coupled high-tier balance criteria $(\text{floor},\text{spread})$ across $\{(58,8),(60,10),(62,12)\}$ across 81 factorial settings[saisana2005_sa,tate2012_sovi], reporting adjusted Rand agreement[hubert1985_ari] and city-label retention relative to baseline. Complementarily, standardized $(\mathrm{GCIRI},S_A,S_R,S_T)$ vectors are clustered via K-means[lloyd1982_kmeans] for $k=4\text{–}8$[rousseeuw1987_silhouette], with $k=6$ stability evaluated across 60 bootstrap resamples of 4,690 cities (80% sample size)[hennig2007_stability]. The factorial grid yields adjusted Rand median 0.843, interquartile range 0.796 to 0.901 and minimum 0.744, with median city-label retention 91.5% and minimum 86.5%. Supplementary Note 3 details clustering and robustness. Cluster-count diagnostics and bootstrap distributions are shown in Extended Data Figs. 4 and 5.

<!-- id:meth8-h -->
### Formula sensitivity and robustness

<!-- id:meth8-p1 -->
Extended Data Fig. 7 and Supplementary Fig. 1 recalculate GCIRI under one-at-a-time perturbations (a 0.1 increase in $f$, $-10$ points in $D_R$, or $+10$ points in $S_T$, clipped to valid bounds with $R_c$ fixed). Extended Data Fig. 8 compares regional quartile benchmarks separately for capacities (raising modifiable capacities to favourable regional quartiles) and comparative risk (reducing $R_c$ to the favourable regional quartile), retaining negative changes in full distributions and truncating at zero when summarizing positive headroom. Baseline recalculation reproduces reported GCIRI to within 0.01 points.

<!-- id:meth9-h -->
### Council and single-model comparison

<!-- id:meth9-p1 -->
Baselines comprise seven R1 models with at least five indicators per capacity, unweighted R1 means, and leave-one-member-out councils. Eight members supply three to eight valid R2 ratings per city–indicator cell, all eight in 21,550 of 105,516 cells. Moonshot lacks 25.7% of R1 cells across four restorative indicators. Valid R2 ratings cover 20.6% of cells, without complete city profiles. Leave-one-member-out councils retain 99.6% of tiers with headline changes below one percentage point. Spread is cellwise rating standard deviation. National agreement averages indicator Spearman correlations between country-mean ratings and official national GIRI indicators, using countries with at least three cities. Southern tilt subtracts Northern from Southern mean model-minus-council deviations. Two same-day runs cover 60 cities in 49 countries. Single-model score ranges have median 12.4 (interquartile range 8.0 to 17.2). South-to-North ratios span 49.1% to 58.9%, recovery-weakest shares 38.8% to 64.8%, and Southern tilt -4.3 to 10.7 points. Diagnostics (Fig. 2e,f) are detailed in Supplementary Table 3, Supplementary Fig. 2 and Supplementary Note 4. Repeat MAEs for Council, DS-V4, Llama-4, Doubao, Gem-FL, Qwen-FL, GPT-5n and GLM-4F are 0.6, 1.2, 1.3, 1.2, 0.9, 1.2, 1.7 and 0.7 points, respectively, with Moonshot unavailable. The phase-plane tilt uses indicator ratings, whereas the paired deviation envelopes use model-minus-council city GCIRI. Their interquartile ranges are descriptive, and the council envelope pools eight leave-one-member-out variants. Phase shading and curved links are qualitative reference guides.

<!-- id:meth10-h -->
### Reference comparisons and score properties

<!-- id:meth10-p1 -->
Comparisons cover official national GIRI ($\rho=0.89$), population ($\rho=0.10$), night-time lights ($\rho=0.63$), and population-times-nightlight density ($\rho=0.53$) across 5,862 cities, and four county-level FEMA National Risk Index metrics[fema_nri_counties_2025,zuzak2022_nri] across 184 US cities (Extended Data Table 2). FEMA associations are negative for social vulnerability ($\rho=-0.26$), positive for expected annual loss ($\rho=0.22$) and composite risk ($\rho=0.15$), and negative for civic community resilience ($\rho=-0.20$). County social capital and urban physical-institutional lifelines measure different dimensions. Extended Data Table 3 records R1-mean agreement, lower-bound clipping (0 cities at $\mathrm{GCIRI}=0$) and the $+10$-point restorative sensitivity boundary. Fig. 2a–d summarizes comparisons. The ledger reports 199 coordinate-matched GDP cities, including the 120-city within-country subset with at least three GDP matches per country. WBES and WDI match unweighted country-mean city scores to latest non-missing observations. VIIRS uses log of one plus activity, standardizing country-demeaned logged lights and city scores. The ledger retains scope-tagged correlations and p values. EIU is secondary-source transcription with unverified edition provenance, and Numbeo includes perceptions. Two historical 50-city council runs yield rating-cell r = 0.9652 and 18-indicator city-mean r = 0.9983, with mean absolute differences of 4.55 and 1.21 points on the 0–100 rubric. Strong valid R2 evidence labels are 63.45% in the archive and 0.27% globally. Historical runs differ in dates, council coverage and pipeline corrections. Caches do not confirm retrieval insertion. Coordinate-matched total PPP-GDP across 199 cities correlates with GCIRI at Spearman 0.593. Within-country composite GCIRI correlations are weaker, with Pearson 0.202 for total PPP-GDP and 0.126 for average PPP-GDP. Singapore is a geographic locator only and is excluded from the within-country VIIRS sample. The historical difference plot uses archive mean scores on the horizontal axis, a mean-bias line, 95% limits of agreement, and a descriptive ±5-point corridor. The unweighted country-anchor Pearson comparison has p value 4.15 × 10⁻¹¹², and the maximum within-country city-score range is 59.49 points.

<!-- id:meth11-h -->
### Ethics and use of large language models

<!-- id:meth11-p1 -->
This study uses aggregate geospatial, public and model-derived city-level data and no individual-level human-subject records. Large language models are used as indicator assessors within the council described above.

<!-- id:sec-availability -->
## Data and code availability and declarations

<!-- id:data-avail -->
Data availability. The city results for all 5,862 cities, the council indicator ratings, intermediate tables, analysis tables and the source data for every main and Extended Data figure are available at https://github.com/YonganZhang/global-city-resilience-paper2 under a CC BY 4.0 licence. The upstream datasets, namely the GHSL Urban Centre Database R2024A, the Global Infrastructure Risk Model and Resilience Index, the WorldPop 2020 population grid, Natural Earth 10m administrative boundaries, and the VIIRS night-time light composites of the Earth Observation Group, are available from their providers (Supplementary Note 2). The public repository also archives the complete 105,516-cell structured provenance ledger tables covering per-cell first- and second-round model tiers, confidence weights, evidence-quality flags, retained and dropped model identifiers, unweighted and weighted means, and Consul screening rationales. Raw unredacted multi-turn model transcripts are archived for verification upon reasonable request.

<!-- id:code-avail -->
Code availability. The code for the assessment, including the council prompts, comparative hazard-baseline construction, GCIRI calculation, analyses and figures, is available at https://github.com/YonganZhang/global-city-resilience-paper2 under the MIT licence. It reproduces the city GCIRI values and all figures from the released data. A versioned archive with a DOI will be created upon publication.

<!-- id:ack-p1 -->
Acknowledgements. The authors thank UNDRR, the GIRI team, JRC, USGS, NASA and INGV for the open hazard data used to construct comparative city hazard baselines, and the maintainers of GHS-UCDB R2024A for the urban centre boundaries. This work was supported by MOST (grant number 2024YFE0208700), RISUD (grant number P0052733), the International Centre of Urban Energy Nexus of The Hong Kong Polytechnic University (grant number P0047700), IPT4U (grant number P0056532) and the National Natural Science Foundation of China (grant number 12572266). The funders had no role in study design, data collection, analysis or interpretation, writing of the report or the decision to submit the article for publication. Computational resources were provided by the High Performance Computing Centers at the Eastern Institute of Technology, Ningbo, and the Ningbo Institute of Digital Twin.

<!-- id:contrib-p1 -->
Author contributions and competing interests. Y.Z. contributed conceptualization, methodology, software, data curation, investigation, formal analysis, visualization and writing of the original draft. Y.J. contributed investigation and validation. Z.G. contributed methodology, validation, supervision, review and editing, and funding acquisition. Y.C. contributed methodology, software, validation, and review and editing. J.Y. contributed conceptualization, supervision, review and editing, resources and funding acquisition. The authors declare no competing interests.

<!-- id:sec-ed-data -->
## Extended Data Figures and Tables

<!-- id:ed-fig2 -->
@fig _figures/gciri_full5862_extended_hazard_development_20261112_210044/edfig_hazard_development_city_size.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig2.txt | 扩展数据图 2 | 灾害基线、发展层级与城市规模 (Extended Data Fig. 2 | Hazard baselines, development and city size)

<!-- id:ed-fig3 -->
@fig _figures/gciri_full5862_supplementary_v29_20261112_205438/figs1_country_mean_gciri_official_anchor.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig3.txt | 扩展数据图 3 | 国家锚定与城市均值差异 (Extended Data Fig. 3 | National anchoring and city-mean differentiation)

<!-- id:ed-fig4 -->
@fig _figures/gciri_full5862_mode_validation_v29_20261112_211912/figs3_cluster_count_validation.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig4.txt | 扩展数据图 4 | 聚类数量诊断 (Extended Data Fig. 4 | Cluster-count diagnostics)

<!-- id:ed-fig5 -->
@fig _figures/gciri_full5862_mode_validation_v29_20261112_211912/figs4_bootstrap_stability.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig5.txt | 扩展数据图 5 | 六类结构的抽样稳定性 (Extended Data Fig. 5 | Bootstrap stability of six clusters)

<!-- id:ed-fig6 -->
@fig _figures/gciri_full5862_supplementary_v29_20261112_205438/figs2_physical_risk_and_gciri.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig6.txt | 扩展数据图 6 | 比较风险与综合韧性 (Extended Data Fig. 6 | Comparative risk and composite resilience)

<!-- id:ed-fig7 -->
@fig _figures/gciri_full5862_supplementary_v29_20261112_205438/figs5_capacity_intervention_distributions.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig7.txt | 扩展数据图 7 | 能力扰动的评分响应 (Extended Data Fig. 7 | Score responses to capacity perturbations)

<!-- id:ed-fig8 -->
@fig _figures/gciri_full5862_supplementary_v29_20261112_205438/figs7_policy_pathway_landscape.png | _paper/gciri_full5862_spine_20260704/bilingual_draft/captions/edfig8.txt | 扩展数据图 8 | 灾害负担与能力提升空间 (Extended Data Fig. 8 | Hazard burden and capacity headroom)

<!-- id:ed-tbl1-h -->
### Extended Data Table 1 Lowest-scoring capacity by resilience level

<!-- id:ed-tbl1 -->
| Resilience level | Cities | Lowest absorption % | Lowest response % | Lowest restoration % | Mean absorption | Mean response | Mean restoration |
| --- | --- | --- | --- | --- | --- | --- | --- |
| High | 967 | 30.5 | 18.6 | 50.9 | 65.3 | 65.3 | 63.5 |
| Transition | 2,138 | 15.4 | 16.7 | 68.0 | 50.0 | 48.3 | 44.3 |
| Low | 2,757 | 20.5 | 21.2 | 58.3 | 27.4 | 27.0 | 24.2 |
| All | 5,862 | 20.3 | 19.1 | 60.6 | 41.9 | 41.1 | 38.0 |

<!-- id:ed-tbl1-note -->
High scores are at least 70, transition scores are 40 to below 70 and low scores are below 40. Strengths are unmixed six-indicator means. Deterministic ties follow absorption, response and restoration order. Fractional ties are reported in Methods.

<!-- id:ed-tbl2-h -->
### Extended Data Table 2 Correlation of city GCIRI with reference variables

<!-- id:ed-tbl2 -->
| Reference | Cities | Spearman ρ | Comparison scope |
| --- | --- | --- | --- |
| Official national GIRI | 5,862 | 0.89 | Inherited national reference |
| City population | 5,862 | 0.10 | City characteristic |
| VIIRS night-time lights | 5,862 | 0.63 | Night-time activity |
| Population × night-time lights | 5,862 | 0.53 | Density and activity |
| FEMA community resilience | 184 | −0.20 | County index |
| FEMA social vulnerability | 184 | −0.26 | County index |
| FEMA expected annual loss | 184 | 0.22 | County index |
| FEMA risk index | 184 | 0.15 | County index |

<!-- id:ed-tbl2-note -->
National-reference correlation here uses city-assigned national scores. VIIRS correlations use the full 5862-city table rather than the country-demeaned 5819-city subset in Fig. 2b. FEMA indices describe the county containing each matched US city.

<!-- id:ed-tbl3-h -->
### Extended Data Table 3 Rating aggregation and properties of the GCIRI score

<!-- id:ed-tbl3 -->
| Analysis | Scope | Result |
| --- | --- | --- |
| Unweighted eight-model R1 mean versus council ratings | 105,516 city indicators | Pearson r 0.957 and mean absolute difference 5.74 points |
| Cities at the GCIRI lower bound | 5,862 cities | 0 cities at GCIRI 0 |
| Ten-point increase in restorative strength at fixed comparative risk | 5,862 cities | GCIRI decreases by more than 0.01 points in 3,480 cities or 59.4% |

<!-- id:ed-tbl3-note -->
The first row compares the same indicator cells before and after council processing. The restorative scenario preserves allowed bounds and retains negative score changes from the inherited small-loss geometry.

<!-- id:ed-tbl4-h -->
### Extended Data Table 4 Comparative synthesis of global and urban resilience studies

<!-- id:ed-tbl4 -->
| Research stream | Representative studies | Coverage and resolution | Capacity decomposition | Data-scarce applicability |
| --- | --- | --- | --- | --- |
| Global and national indices | DRI[Peduzzi2009DRI], WorldRiskIndex[welle2015_worldrisk], INFORM[MarinFerrer2017INFORM], GIRI[CardonaGIRI2023] | Global coverage with country-level social indicators | GIRI separates absorption, response and restoration at national scale | Broad coverage but limited domestic city resolution |
| City and lifeline diagnostics | Resilience triangle[bruneau2003_framework], lifeline models[ouyang2012_three_stage], municipal scorecards[cutter2010_disaster_resilience,Suarez2016Spain] | Cities, counties and local networks | Process-dependent or locally defined capacities | Utility and census records restrict transfer to data-scarce cities |
| Language-model evidence synthesis | Urban extraction[gu2025_ceca,xiao2024_building_llm_agents], ensemble deliberation[schoenegger2024_silicon,Khan2024Persuasive] | Potentially broad coverage from dispersed records | Requires explicit domain rubrics and cross-calibration | Addresses sparse records but requires checks for factual and geographic bias |

<!-- id:ed-tbl4-note -->
The adjacent Extended Data Note 1 develops this synthesis across spatial coverage, resolution, capacity decomposition and applicability to data-scarce cities.

<!-- id:sec-ed-lit -->
## Extended Data Note 1 Synthesis of prior global and urban resilience assessment literature

<!-- id:ed-lit-p1 -->
To support the high-level synthesis of prior research routes in the Introduction, this section reviews representative studies across three research streams in disaster risk and urban infrastructure resilience assessment (corresponding to the comparative framework in Extended Data Table 4), examining their spatial coverage, spatial resolution, capacity dimension decomposition (absorptive, response and restorative capacities) and applicability to data-scarce regions.

<!-- id:ed-lit-p2 -->
The first stream builds global or national composite indices of disaster risk and resilience. Early milestones include the Disaster Risk Index (DRI, Peduzzi et al., 2009)[Peduzzi2009DRI], the WorldRiskIndex (Welle and Birkmann, 2015)[welle2015_worldrisk] and the INFORM Risk Index (Marin-Ferrer et al., 2017)[MarinFerrer2017INFORM], which established the paradigm of combining hazard, exposure and national socioeconomic vulnerability. Recent work has extended this paradigm to global infrastructure assets and gridded exposure, quantifying income-driven declines in vulnerability (Formetta and Feyen, 2019)[formetta2019_vulnerability] and global flood exposure and settlement expansion (Rentschler et al., 2022, 2023)[rentschler2022_flood_poverty,rentschler2023_flood_zones]. Cardona et al. (2023) developed the Global Infrastructure Risk Model and Resilience Index (GIRI) under UNDRR, quantifying multi-hazard physical risk alongside 18 national absorptive, response and restorative indicators across more than 170 countries[CardonaGIRI2023]. Yet because response and restorative assessments rely on national statistics such as the Worldwide Governance Indicators[kaufmann2011_wgi] and economic complexity[hidalgo2009_complexity], these global indices cannot resolve inter-city differences within countries.

<!-- id:ed-lit-p3 -->
The second stream focuses on fine-resolution resilience modelling and indicator systems for individual cities, counties or lifeline networks. Engineering and process studies established the resilience triangle and performance-loss integral (Bruneau et al., 2003, Cimellaro et al., 2010)[bruneau2003_framework,cimellaro2010_framework], formalized the three-stage absorptive, adaptive or response, and restorative framework (Ouyang et al., 2012, 2014, Francis and Bekera, 2014)[ouyang2012_three_stage,ouyang2014_review,francis2014_metric], and tracked city-scale power restoration via satellite night-time lights and microgrid simulations (Román et al., 2019, Ottenburger et al., 2024)[roman2019_maria,ottenburger2024_microgrids]. Indicator studies constructed county- and city-level frameworks in the United States (Cutter et al., 2010)[cutter2010_disaster_resilience] and Spain (Suárez et al., 2016)[Suarez2016Spain]. As systematic reviews highlight (Sharifi, 2016, Asadzadeh et al., 2017, Cariolet et al., 2019)[Sharifi2016Community,asadzadeh2017_composite,Cariolet2019Review], these models depend on local census and utility records tailored to specific jurisdictions, preventing cross-national transfer and leaving cities of the Global South severely under-represented[bai2018_six_priorities,acuto2018_global_urban_science,lamb2019_case_studies,montfort2025_stocktake].

<!-- id:ed-lit-p4 -->
The third stream explores large language models (LLMs) and multi-agent collaboration to convert unstructured text into quantitative indicators, as demonstrated in building carbon accounting (Gu et al., 2025)[gu2025_ceca] and energy management (Xiao et al., 2024)[xiao2024_building_llm_agents]. However, direct single-model assessment faces prompt sensitivity (Mizrahi et al., 2024)[mizrahi2024_multiprompt], hallucination (Ji et al., 2023, Farquhar et al., 2024)[ji2023_hallucination,farquhar2024_semantic_entropy] and geographic bias against lower-income regions (Manvi et al., 2024)[manvi2024_geographic_bias]. Drawing on Delphi consensus principles (Dalkey and Helmer, 1963)[dalkey1963_delphi], recent studies show that aggregating diverse model judgements (Schoenegger et al., 2024)[schoenegger2024_silicon] and structured cross-examination (Khan et al., 2024)[Khan2024Persuasive] improve accuracy and calibration. By coupling rubric-anchored multi-agent deliberation with comparative spatial hazard baselines and theoretical GIRI trapezoid geometry, the present study bridges global coverage and city-scale three-capacity diagnosis across 5,862 cities.


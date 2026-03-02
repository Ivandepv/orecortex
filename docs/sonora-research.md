# Sonora lithium clay project: complete quantitative intelligence dossier

**The Sonora Lithium Project in Bacadehuachi, Mexico represents one of the world's largest lithium clay deposits at ~8.8 Mt LCE total resource, but its development is indefinitely frozen.** Ganfeng Lithium's 100%-owned project uses a distinctive Na₂SO₄ sulfation roasting process — not sulfuric acid leaching — to extract lithium from polylithionite-bearing clays at grades of **3,000–4,300 ppm Li**, achieving **69.8% overall recovery** and producing battery-grade Li₂CO₃ at a projected **US$3,910/t LCE**. Following Mexico's April 2022 lithium nationalization law and the August 2023 cancellation of all nine mining concessions, the project entered ICSID arbitration (Case ARB/24/21) with no construction started on the US$800M production complex. This report provides exhaustive quantitative variables across every stage of the clay lithium value chain for AI model training and validation.

---

## 1. Geology and ore characterization at Bacadehuachi

### Deposit classification and setting

The Sonora deposit is a **volcano-sedimentary (VS) lithium clay deposit** hosted in volcaniclastic sedimentary rocks deposited in half-graben basin environments within the Oligocene–Miocene Sierra Madre Occidental volcanic complex. The deposit lies at approximately **900 m above sea level** across nine concessions totaling ~**10,000 hectares**. Two distinct lithium-bearing clay horizons — the Upper Clay Unit and the Lower Clay Unit — are separated by an ignimbrite sheet, capped by Miocene basalt flows, and underlain by volcanic/sedimentary basement.

### Lithium-bearing clay mineralogy

The primary positively identified lithium host mineral is **polylithionite** (KLi₂AlSi₄O₁₀F₂), a trioctahedral mica of the zinnwaldite-polylithionite series. **Hectorite** [Na₀.₃(Mg,Li)₃Si₄O₁₀(OH)₂], a swelling smectite-group mineral, is also referenced as a secondary host. Both are phyllosilicates with 2:1 layered crystal structures (two tetrahedral sheets flanking one octahedral sheet). Lithium substitutes in **octahedral sites** in both minerals — replacing Mg in hectorite and occupying dedicated Li positions in polylithionite. The mineral-level Li concentration in polylithionite ranges **2.9–4.2 wt% Li**.

This mineralogy has critical processing implications: polylithionite (mica) is significantly more refractory than hectorite (smectite) under acid leaching, which is why the Sonora flowsheet abandoned conventional H₂SO₄ leaching in favor of **high-temperature sulfation roasting** at ~950°C to decompose the mica lattice and convert lithium to water-soluble Li₂SO₄.

### Gangue mineralogy and acid consumption impact

Key gangue minerals include **calcite** (major — requires rejection via reverse flotation during beneficiation), **quartz/cristobalite** (silica bands and crystal shards, rejected during scrubbing and screening at +6 mm), **feldspar crystal fragments**, and **lithic fragments**. Interbedded reddish terrigenous sand and silt occur locally. In analogous VS lithium deposits, dolomite, K-feldspar, and zeolites are also common gangue phases. Calcite and dolomite are the primary acid consumers — the beneficiation circuit specifically targets their removal to minimize downstream reagent consumption.

### Lithium grade distribution by zone

The Lower Clay Unit consistently carries **2,500–4,300 ppm Li**, while the Upper Clay Unit grades **1,900–2,800 ppm Li**. The highest grades occur in the **Fleur concession** (4,300 ppm Li in Lower Clay). A high-grade core extends from mid-La Ventana southward across Fleur into northern El Sauz at >3,000 ppm Li. Higher lithium grades correlate with elevated Ca, Cs, Mg, K, Rb, and Sr.

**Indicated Resource by concession and unit (PFS 2016, SRK Consulting):**

| Concession | Unit | Tonnes (Mt) | Li (ppm) | K (%) | LCE (kt) |
|---|---|---|---|---|---|
| La Ventana | Lower Clay | 64 | 3,700 | 1.7 | 1,252 |
| La Ventana | Upper Clay | 32 | 2,100 | 0.9 | 363 |
| El Sauz | Lower Clay | 58 | 3,000 | 1.3 | 928 |
| El Sauz | Upper Clay | 14 | 2,100 | 0.8 | 151 |
| Fleur | Lower Clay | 60 | 4,300 | 1.8 | 1,363 |
| Fleur | Upper Clay | 27 | 2,200 | 0.9 | 316 |
| El Sauz 1 | Lower/Upper | 5 | 3,600 | 1.5 | 90 |
| **Indicated Total** | | **259** | **3,200** | **1.4** | **4,463** |

**Inferred Resource:** 160 Mt at 3,200 ppm Li containing 2,740 kt LCE across all concessions.

### Total resource and reserve tonnage (FS 2018)

**Mineral Resource (1,000 ppm Li cut-off within optimistic pit shell):**

| Category | Tonnes (Mt) | Li (ppm) | K (%) | LCE (Mt) |
|---|---|---|---|---|
| Measured | 103 | 3,480 | 1.5 | 1.91 |
| Indicated | 188 | 3,120 | 1.3 | 3.13 |
| **M+I** | **291** | **3,250** | **1.4** | **5.04** |
| Inferred | 268 | 2,650 | 1.2 | 3.78 |
| **Total** | **559** | | | **~8.8** |

**Mineral Reserve (FS 2018):**

| Category | Tonnes (Mt) | Li (ppm) | K (%) | LCE (Mt) |
|---|---|---|---|---|
| Proven | 80.1 | 3,905 | 1.64 | 1.67 |
| Probable | 163.7 | 3,271 | 1.36 | 2.85 |
| **P+P** | **243.8** | **3,480** | **1.45** | **4.52** |

The **LCE conversion factor** used is 1 ppm Li = 5.323 ppm Li₂CO₃. At **35,000 tpa** production, the 8.8 Mt LCE total resource represents a theoretical **~250-year resource life**.

### Mining parameters

- **Strip ratio (FS):** 3.42:1 (waste:ore); PFS reported 4.90:1 average (North Pit 4.73:1; South Pit 5.29:1)
- **LOM ore mined:** 37.1 Mt at 4,151 ppm Li (diluted mine feed) over 19 years
- **Total material moved:** 163.7 Mt (37.1 Mt ore + 126.7 Mt waste)
- **Mining method:** Open pit, free-digging soft clay — no drilling or blasting required
- **Bench height:** 10 m; pit slope 42° inter-ramp angle (hanging wall)
- **Mining dilution:** 10% at 0% Li grade; ore recovery 100%
- **Deposit depth:** Surface/outcropping in deeply incised valleys — minimal overburden
- **Bond Work Index:** Not reported; clay ore is naturally friable and does not require conventional comminution

---

## 2. Ore processing: Na₂SO₄ roasting, not acid leaching

### Critical process distinction

**The Sonora project does NOT use sulfuric acid leaching.** It employs a proprietary **Na₂SO₄ (sodium sulfate) sulfation roasting + water leaching** process. Sodium sulfate is internally recycled as Glauber's salt (Na₂SO₄·10H₂O) from downstream crystallization, eliminating the need to purchase expensive H₂SO₄. An earlier gypsum (CaSO₄) roast was considered but abandoned in August 2017 in favor of the Na₂SO₄ route.

### Beneficiation (no grinding required)

The ore is naturally fine-grained soft clay that disaggregates in water without grinding. There is **no conventional crushing, grinding, or P80 target** — the process uses:

- **Screening** to reject coarse (+6 mm) silica gangue
- **Attrition scrubbing** for particle-to-particle disaggregation
- **Hydrocyclone classification** to concentrate lithium-bearing clay fines (<20 μm)
- **Reverse flotation** of the −300 μm/+20 μm fraction to reject calcite
- **Thickening/dewatering** to produce concentrate slurry
- **Beneficiation plant availability:** 90% (7,884 h/y)

### Roasting and water leach parameters

| Parameter | Value |
|---|---|
| Process type | Na₂SO₄ sulfation roasting + water leaching |
| Pre-roast drying temperature | ~200°C |
| Roasting temperature | ~950°C (FS design) |
| Roasting residence time | ~1 hour |
| Roasting equipment | Gas-fired rotary kiln |
| Sulfate source | Recycled Na₂SO₄ (Glauber's salt from downstream) |
| Chemical reaction product | Water-soluble Li₂SO₄ (and LiKSO₄) |
| Leach medium | Water (atmospheric, not acid) |
| Leach type | Atmospheric water leaching of calcine |

During roasting, polylithionite reacts with Na₂SO₄ to form water-soluble lithium sulfate while the aluminosilicate framework decomposes. The calcine is then leached with plain water to dissolve Li₂SO₄.

### Recovery rates

| Metric | Value | Source |
|---|---|---|
| Overall Li recovery (ROM to product) | **69.8%** | PFS 2016 |
| Beneficiation recovery | ~85% | PFS 2016 (calc.) |
| Extraction step recovery | **82.0%** | PFS 2016 |
| Pilot plant product purity | **99.9% Li₂CO₃** | Bacanora 2020 update |
| FS design target purity | >99.5% battery-grade Li₂CO₃ | FS 2018 |

The Na₂SO₄ roast route produces significantly lower Al and Fe dissolution compared to H₂SO₄ acid leaching, which simplifies downstream purification.

### Full purification flowsheet

1. **Screening → Scrubbing → Hydrocyclone Classification → Reverse Flotation** (beneficiation)
2. **Drying at ~200°C** → concentrate dried
3. **Rotary kiln roasting at ~950°C** with recycled Na₂SO₄ (1 hour)
4. **Water leaching** of calcine to dissolve Li₂SO₄
5. **Multi-effect evaporation** (Veolia HPD® technology) — concentrates Li from ~3 g/L to ~16 g/L; recovers Glauber's salt
6. **Double crystallization** — recovers K₂SO₄ (SOP) by-product and Na₂SO₄ for recycling
7. **Ion exchange** — removes Mn, Ca residual impurities
8. **Li₂CO₃ precipitation** with Na₂CO₃ at **90–95°C**
9. **Bicarbonation** with CO₂ → soluble LiHCO₃ → filtration → heating to recrystallize high-purity Li₂CO₃
10. **Centrifugal separation, drying, packaging** → battery-grade Li₂CO₃

### Reagent consumption

| Reagent | Role | Notes |
|---|---|---|
| Na₂SO₄ | Roasting sulfation agent | **Recycled internally** — ~42,000 t/y produced in Stage 1, returned to roaster |
| Na₂CO₃ (soda ash) | Li₂CO₃ precipitation at 90–95°C | Stoichiometric ratio; exact kg/t not publicly disclosed |
| CO₂ | Bicarbonation purification | Not quantified publicly |
| Natural gas | Kiln fuel + power generation | Major energy input: **25 MW Stage 1; 50 MW Stage 2** |
| H₂SO₄ | **Not used** | Major cost advantage vs acid-leach clay projects |

### Process throughput and product outputs

| Parameter | Stage 1 | Stage 2 |
|---|---|---|
| ROM ore feed | ~1.1 Mt/y | ~2.2 Mt/y |
| Feed grade (Li) | 0.39% (3,900 ppm) | 0.35% (3,500 ppm) |
| Feed grade (K) | 1.68% | 1.49% |
| Li₂CO₃ production | **17,500 tpa** | **35,000 tpa** |
| K₂SO₄ co-product | ~14,400 tpa | ~28,800 tpa |
| Na₂SO₄ recycled | ~42,000 t/y | ~84,000 t/y |
| Extraction plant availability | 83% | 83% |
| Total filtered tailings (LOM) | 25.3 Mt | (included) |

### Tailings and water

Tailings consist of depleted aluminosilicate residue from roasting/leaching, filtered and **dry-stacked** in a lined Tailings Storage Facility (TMF). Process water is heavily recycled: condensate from evaporation is recovered as process water. Two existing water wells are located 7 km north of the plant site, with a third planned for Stage 2. Specific water consumption in m³/t ore was not publicly disclosed.

---

## 3. Cost modeling and economic variables from the 2018 feasibility study

### Capital expenditure breakdown

**Phase 1 CAPEX: US$419.6M | Phase 2 CAPEX: US$380.3M | Combined: ~US$800M**

| Category | Stage 1 (US$000) | Stage 2 (US$000) |
|---|---|---|
| Mining equipment/development | 17,611 | 17,614 |
| Beneficiation plant | 18,483 | 18,483 |
| **Lithium processing plant** | **158,288** | **158,285** |
| Plant services | 55,334 | 55,334 |
| Infrastructure (roads, power, water) | 58,841 | 23,581 |
| EPCM / Owner's cost / Indirect | 72,912 | 72,393 |
| Contingency | 38,147 | 34,569 |
| **Total** | **419,616** | **380,262** |

**Sustaining CAPEX (LOM):** US$140.6M. CAPEX intensity: **~US$24,000 per tonne of annual LCE capacity** (Stage 1) — among the lowest in the clay lithium sector.

### Operating cost breakdown

| Category | Stage 1 ($/t LCE) | Stage 2 ($/t LCE) | LOM Average ($/t LCE) |
|---|---|---|---|
| Mining | 295 | 499 | **490** |
| Processing | 3,093 | 3,266 | **3,198** |
| G&A | 263 | 209 | **222** |
| **Total cash cost** | **3,651** | **3,974** | **3,910** |
| **Net of K₂SO₄ credits** | — | — | **3,418** |

Approximate mining cost: **~US$7/t ore processed** (derived from $490/t LCE × 525 kt LCE ÷ 37.1 Mt ore mined). Energy is supplied via natural gas pipeline from Agua Prieta (US border) powering an on-site gas turbine combined-cycle plant.

### Project economics

| Metric | FS 2018 Value |
|---|---|
| **Pre-tax NPV₈%** | **US$1,253.0M** |
| **Post-tax NPV₈%** | **US$802.5M** |
| **Pre-tax IRR** | **26.1%** |
| **Post-tax IRR** | **21.2%** |
| Payback period | 4 years (Stage 1) |
| LOM revenue | US$6.9B |
| LOM EBITDA | US$4.4B |
| Avg annual EBITDA | US$229M |
| Li₂CO₃ price assumption | US$11,000/t (flat, LOM) |
| LOM Li₂CO₃ production | 600,900 t |
| LOM K₂SO₄ production | 537,100 t |
| Mine life | 19 years (mine plan) |

**Sensitivity to Li₂CO₃ selling price:**

| Price ($/t) | Pre-Tax NPV (US$M) | Pre-Tax IRR |
|---|---|---|
| $8,800 (−20%) | 638.6 | 18.1% |
| $9,900 (−10%) | 945.8 | 22.2% |
| **$11,000 (base)** | **1,253.0** | **26.1%** |
| $12,100 (+10%) | 1,560.2 | 29.8% |
| $13,200 (+20%) | 1,876.5 | 33.2% |

### NPV sensitivity to discount rate

| Discount Rate | Pre-Tax NPV (US$M) | Post-Tax NPV (US$M) |
|---|---|---|
| 0% | 3,425 | 2,371 |
| 4% | 2,054 | 1,382 |
| 6% | 1,602 | 1,055 |
| **8%** | **1,253** | **803** |

### Fiscal regime and offtake

Mexican mining royalties stood at **7.5% of EBITDA** at the time of the FS (increased to **8.5% effective January 2025**). Corporate income tax is **30%**. Offtake agreements cover 100% of Stage 1 production: **Hanwa Co.** (Japan) holds offtake for up to 100% of Stage 1 Li₂CO₃ output, while **Ganfeng** secured exclusive offtake for 50% of all lithium products during Stage 1, with an option to increase to 75% during Stage 2, at FOB market pricing.

### Current lithium market prices

Li₂CO₃ battery-grade prices have been volatile: 2022 peak above **US$80,000/t**, 2023 average ~US$40,579/t, 2024 average **~US$12,374–14,000/t**, dropping to lows of ~US$8,259/t in mid-2025 before recovering to above **US$20,000/t** by early 2026. The FS base-case assumption of US$11,000/t remains conservative relative to long-term consensus.

---

## 4. Variables governing lithium recovery from clay

### All key recovery-affecting variables

The table below compiles every variable that influences lithium extraction from clay minerals, with quantitative ranges drawn from Sonora-specific data and global academic literature.

| Variable | Sonora Specific | Industry Range / Sensitivity |
|---|---|---|
| **Clay mineralogy** | Polylithionite (mica) — requires roast; hectorite (smectite) — more acid-amenable | Smectite: <30% atmospheric acid leach; Illite: ~86% with H₂SO₄; Polylithionite: 82% via roast |
| **Li grade of feed** | Reserve avg 3,480 ppm; Lower Clay 2,500–4,300 ppm; Upper Clay 1,900–2,800 ppm | Higher grade → better economics; recovery % relatively stable above cut-off |
| **Roast temperature** | ~950°C (FS design); 850°C cited in some references | 800°C: partial decomposition; 850–950°C: optimal; >1,000°C: sintering risk inhibits leaching |
| **Roast residence time** | ~1 hour | Standard for Na₂SO₄ roasting of lithium micas |
| **Sulfation agent ratio** | Na₂SO₄ recycled internally (~42,000 t/y Stage 1) | Stoichiometric excess typically 10–20% above theoretical for complete sulfation |
| **Water leach L/S ratio** | Not publicly disclosed | Academic (lepidolite roast): 5:1 to 15:1; optimal ~15:1 at 85°C → 90.4% extraction |
| **Water leach temperature** | Ambient to moderate (water leaching) | Higher temperature improves Li₂SO₄ dissolution kinetics |
| **Beneficiation recovery** | ~85% (clay concentrate recovery) | Hydrocyclone cut size, flotation selectivity for calcite rejection |
| **Competing ions (Mg/Ca)** | Ca removed via ion exchange; Mg less problematic in Na₂SO₄ route | Mg/Ca increase reagent consumption in purification; Ca interferes with Li₂CO₃ precipitation |
| **Extraction step recovery** | 82.0% | Na₂SO₄ roast of lepidolite: 84–90.4% in academic literature |
| **Overall recovery** | 69.8% (PFS; FS may be higher) | Industry clay range: 60–85% overall |
| **Product purity** | 99.9% Li₂CO₃ (pilot); >99.5% (design) | Battery-grade spec: >99.5% with <100 ppm each Na, K, Ca, Mg, Fe, Al |

### Recovery comparison by leaching approach (academic/industry data)

| Approach | Conditions | Li Recovery | Application |
|---|---|---|---|
| Na₂SO₄ roast + water leach | 950°C, 1 hr roast | **82%** extraction | Sonora (polylithionite) |
| Na₂SO₄ roast + water leach | 85°C water, 3 hr, L/S 15:1 | **90.4%** | Academic (lepidolite) |
| H₂SO₄ atmospheric leach | 75–90°C, 1 hr, 490 kg/t H₂SO₄ | **~86%** | Thacker Pass (illite/smectite) |
| H₂SO₄ atmospheric leach | Ambient, 24 hr | **<30%** | Mexican montmorillonite |
| H₂SO₄ pressure leach | 8M, 80°C | **~64%** | Mexican montmorillonite |
| H₂SO₄ high-temp | 7 mol/L, 250°C | **~90%** | Egyptian bentonite |
| HCl + DLE | Proprietary | **~83%** | Century Lithium (Angel Island) |
| H₂SO₄ vat leach | Dilute ~100 g/L, 60°C | **>90%** | ioneer Rhyolite Ridge |

---

## 5. Grade/tonnage resource model variables

### Estimation methodology

**Geostatistical method:** Ordinary Kriging (OK) for Li and K grade interpolation, with Inverse Distance Weighting (IDW) as a validation check. SRK Consulting employed a hybrid approach: **2D modeling** (thickness and grade maps) of the tabular/stratiform clay layers, then construction of a **3D block model** for mine planning.

**Compositing:** Unit-thickness composites weighted by clay unit thickness, appropriate for the flat-lying stratiform geometry.

### Key model parameters

| Parameter | Value |
|---|---|
| **Resource cut-off grade** | 1,000 ppm Li (within optimistic pit shell) |
| **Reserve cut-off grade** | 1,200 ppm Li (PFS); variable 1,500–1,800 ppm (FS mine schedule optimization) |
| **Reserve cut-off (FS mine plan, early years)** | 1,800 ppm Li (Years 1–7); 1,500 ppm Li (Years 8–21) |
| **Pit optimization Li₂CO₃ price** | US$14,300/t (30% premium above $11,000/t reserve price) |
| **Kriging domains (KZONE)** | Fault-block and geological-unit coded: KZONES 101, 201, 401, 501 (Lower Clay); 103, 203, 404, 503 (Upper Clay low-grade); 403 (Upper Clay high-grade) |
| **Total drilling** | >14,000 m of NQ core drilling (as of PFS 2016) |
| **2016 infill drilling** | 16 holes / 3,934 m (completed Oct 2015) — upgraded Inferred to Indicated |
| **Block model extent** | ~10 km long × 5 km wide (La Ventana north to Fleur–El Sauz south) |
| **Mining dilution applied** | 10% at 0% Li grade; ore recovery 100% |

### Variography

Semi-variogram models were fitted for Li grade per geological domain. The FS notes **parabolic behavior (drift)** in some domains, indicating strong spatial trends. Variogram parameter tables (nugget, sill, range per KZONE) exist in FS Table 14.10.1 and PFS Table 14.4 but are contained within the locked body text of the NI 43-101 PDF filing on SEDAR.

### Resource classification criteria

**Measured** material required closely spaced drilling providing high confidence in geological and grade continuity. **Indicated** material required drill spacing allowing confident interpolation sufficient for feasibility-level studies. **Inferred** material was assigned where wider drill spacing, extrapolation beyond drilling, or uncertainty around fault locations existed. Of total metal content, **93%** of Measured, **75%** of Indicated, and **85%** of Inferred resources are attributable to Bacanora/Ganfeng.

### Grade–mineralogy correlation

The FS recommended further mineralogical studies to quantitatively link lithium grade to specific XRD-determined clay mineral weight percentages. While Li correlates strongly with K, Cs, Rb, and Sr, the quantitative relationship between Li assay and XRD clay wt% was not formally established in the published reports. The FS Table 13.3.1 contains composite head XRD results but these remain locked in the PDF body text.

---

## 6. Ganfeng's acquisition and the Mexican nationalization crisis

### Acquisition timeline

| Date | Event | Ownership |
|---|---|---|
| Oct 2019 | Strategic investment: £21.96M for 29.99% BCN + 22.5% SLL JV | BCN: 29.99% |
| Feb 2021 | Participated in US$65M placing (45p/share); increased BCN to 28.88% | BCN: 28.88% |
| Feb 2021 | Exercised option to increase SLL from 22.5% to 50% for £21.9M | SLL: 50% |
| May 2021 | Initial offer for remaining BCN shares at 67.5p/share | Offer pending |
| Aug 2021 | Sweetened final offer accepted: 73.6p cash + Zinnwald shares | Accepted |
| **Dec 17, 2021** | **Takeover effective — 100% ownership; BCN delisted from AIM** | **100%** |

Total consideration: approximately **£260–285M (US$253–391M)**. Ganfeng's stated rationale was upstream integration for its new energy vehicle supply chain, targeting **200,000 tpa LCE** global production capacity.

### Post-acquisition: product change and Mexico's nationalization

Ganfeng revised Phase 1 output from **17,500 tpa Li₂CO₃** to **20,000 tpa lithium hydroxide (LiOH)**, reflecting higher-value product demand and Ganfeng's conversion expertise. The company was finalizing FEED engineering and sourcing equipment from Chinese suppliers through 2022.

Then Mexico nationalized lithium. On **April 20, 2022**, the Mining Law was amended to declare lithium a "strategic mineral" — property of the Nation — with all exploration and exploitation reserved exclusively to the state entity **LitioMx**. In **August 2023**, Mexico's General Directorate of Mines notified Ganfeng that **all nine concessions were cancelled**, citing failure to meet minimum investment obligations during 2017–2021. The Ministry of Economy ratified the cancellation in November 2023.

### ICSID arbitration and current status

**Project status as of early 2026: halted indefinitely. No construction has started.**

Ganfeng/Bacanora filed ICSID arbitration (Case **ARB/24/21**) on June 21, 2024, invoking the China-Mexico BIT (2008) and UK-Mexico BIT (2006). The tribunal is chaired by Eduardo Zuleta Jaramillo, with Procedural Order No. 1 issued March 28, 2025. Cadence Minerals (30% JV partner in several concessions) filed a separate claim under the UK-Mexico BIT.

CEO Peter Secker stated: "If the matter is not resolved through the courts or through the creation of a new partnership, the project could end up being sold. No one is going to invest a billion dollars unless they have some kind of security." Ganfeng has expressed willingness to form a JV with Mexican authorities, but no agreement has been reached. **Mexico has zero commercial lithium production as of 2025.**

---

## 7. Industry benchmarks: Sonora versus global clay lithium peers

### Head-to-head project comparison

| Parameter | Sonora | Thacker Pass | Century Lithium (Angel Island) | Falchani (Peru) | Rhyolite Ridge |
|---|---|---|---|---|---|
| **Grade (ppm Li)** | 3,480 (reserve) | 2,540 (reserve) | 1,149 (reserve) | 2,327 (M&I) | 1,797 |
| **Resource (Mt LCE)** | 8.8 (M&I+Inf) | 44.5 (M&I) | 5.85 (M&I) | 5.53 (M&I) | 3.97 |
| **Reserve (Mt LCE)** | 4.52 (P&P) | 14.3 (P&P) | 1.76 (P&P) | N/A (PEA) | N/A (DFS) |
| **Process** | Na₂SO₄ roast + H₂O leach | H₂SO₄ acid leach | HCl + DLE + chlor-alkali | H₂SO₄ acid leach | H₂SO₄ vat leach |
| **Overall recovery** | 69.8% | ~73.5% | 83% | ~80% (est.) | >90% |
| **Phase 1 CAPEX** | US$420M | US$2,930M | US$997M | US$681M (PEA) | ~US$1,100M (est.) |
| **CAPEX intensity** | ~$24,000/tpa | ~$73,250/tpa | ~$76,700/tpa | ~$29,400/tpa | ~$44,900/tpa |
| **OPEX ($/t LCE)** | $3,910 (gross) | $6,238 (Yrs 1–25) | $4,389 | $5,093 (PEA) | $4,628 (net of boron) |
| **OPEX net of credits** | $3,418 | $6,238 | Net positive after NaOH | $5,093 | $4,628 |
| **Phase 1 capacity (tpa)** | 17,500 | 40,000 | ~13,000 | ~23,145 | ~24,500 |
| **Ultimate capacity (tpa)** | 35,000 | 160,000 | ~26,500 | ~72,624 | ~24,500 |
| **Study level** | Feasibility (2018) | Updated TR (2025) | Feasibility (2026) | PEA (2024) | DFS (2020) + Updated TRS (2025) |
| **Construction status** | **Halted** | **Underway (Phase 1)** | Permitting | PFS stage | DOE loan closed; construction imminent |
| **Target first production** | Indefinite | Late 2027 | Years away | Years away | ~2027–2028 |
| **Mine life** | 19 yrs (plan); 250 yrs (resource) | 85 years | >60 years | 43 years | 26–82 years |

### Clay lithium versus brine versus spodumene

| Parameter | Clay (Sedimentary) | Brine (Solar Evap) | Brine (DLE) | Spodumene (Hard Rock) |
|---|---|---|---|---|
| **Typical grade** | 900–4,300 ppm Li | 200–1,500 ppm Li | 100–400 ppm Li | 1.0–3.0% Li₂O |
| **OPEX ($/t LCE)** | $3,400–8,000 | $3,300–4,900 | $5,000–8,700 | $4,000–7,000 (mine + conversion) |
| **Recovery** | 60–85% | 40–60% | 80–93% | 65–80% (mine); 85–95% (conversion) |
| **CAPEX intensity** | $24,000–77,000/tpa | $15,000–35,000/tpa | $50,000–80,000/tpa | $15,000–30,000/tpa |
| **Processing time** | Hours to days | 12–24 months | Hours to days | Hours to days |
| **Water intensity** | Moderate–high | Very high | Moderate | Moderate |
| **Commercial maturity** | Pre-commercial (Thacker Pass first) | Proven at scale | Emerging | Proven at scale |
| **Key advantage** | Huge deposits; consistent grade; weather-independent | Low OPEX; simple tech | Higher recovery; smaller footprint | Highest grades; fastest to production |
| **Key challenge** | Novel processing at scale; acid/energy consumption; higher CAPEX | Long lead times; low recovery; climate dependent | Unproven at scale; high CAPEX | Energy-intensive; CO₂-heavy; needs conversion |

### Sonora's competitive position

Sonora's **grade advantage is substantial** — at 3,480 ppm Li average reserve grade, it outperforms every major clay peer except the illite-rich zones at Thacker Pass (which average higher grades at 4,000–9,000 ppm but are blended with lower-grade smectite). The **OPEX of US$3,418/t LCE net of K₂SO₄ credits** would position Sonora as the lowest-cost clay lithium producer globally and competitive with Tier 1 South American brine operations. CAPEX intensity at **~US$24,000/tpa** is remarkably low — roughly one-third of Thacker Pass ($73,250/tpa).

However, the Na₂SO₄ roasting process at 950°C is energy-intensive and has never been proven at commercial scale for lithium clays. The overall **69.8% recovery trails** most acid-leach peers (73–90%). And critically, the project faces an existential regulatory barrier: the Mexican lithium nationalization renders all economic projections moot until the ICSID arbitration or a negotiated settlement restores development rights.

---

## Conclusion: what OreCortex should model

The Sonora dataset provides a unique case study for AI modeling of lithium clay extraction: a high-grade polylithionite deposit processed via sulfation roasting rather than conventional acid leaching. The three most critical modeling variables are **roasting temperature** (950°C optimum, with sintering risk above 1,000°C and incomplete decomposition below 850°C), **Na₂SO₄ stoichiometric excess** (driving the 82% extraction step recovery), and **beneficiation efficiency** (calcite rejection via reverse flotation, which determines gangue carryover to the kiln). The 69.8% overall recovery is a composite of beneficiation losses (~15%) and extraction losses (~18%), suggesting the greatest improvement opportunity lies in beneficiation optimization. Ganfeng's unpublished FEED work likely advanced these parameters beyond the 2018 FS figures.

For benchmarking, the model should treat Sonora as a distinct processing archetype from H₂SO₄-based clay projects like Thacker Pass. The acid consumption variable (490 kg/t at Thacker Pass) is replaced by energy intensity (natural gas for 950°C kiln operation) and Na₂SO₄ recycle efficiency. The K₂SO₄ by-product credit of ~US$492/t LCE is a meaningful economic lever absent from most competitor flowsheets. Regulatory risk — currently the binding constraint — should be modeled as a binary gate: the 8.8 Mt LCE resource and US$3,418/t net OPEX only activate upon resolution of ICSID Case ARB/24/21.
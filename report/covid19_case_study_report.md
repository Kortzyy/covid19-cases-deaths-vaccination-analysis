# COVID-19 Cases, Deaths and Vaccination Worldwide, 2020–2023

**A data analysis case study**

By: Kurt Russel

| | |
|---|---|
| **Data** | Our World in Data COVID-19 dataset (final release, August 2024), cross-checked against Johns Hopkins University CSSE |
| **Scope** | 234 countries and territories, 1 January 2020 – 31 December 2023 |
| **Method** | Python (pandas, SciPy, statsmodels); full code in `covid19_case_study.ipynb` |
| **Date** | December 2026 |

---

## Summary

From January 2020 to December 2023, countries reported about **774 million COVID-19 cases and 7.0 million COVID-19 deaths** to the World Health Organization. This case study combines those reports with data on vaccination, testing, hospital occupancy, government restrictions, age and income to answer six questions about how the pandemic unfolded and what shaped its toll.

![Six research questions, six answers](../outputs/figures/08_insights_at_a_glance.png)
*Figure 1. The six answers at a glance. Each panel's title states the finding; the chart is the evidence for it.*

**Key findings**

1. **The toll differed enormously by region, and so did its timing.** By the end of 2023, South America, Europe and North America had reported 2,700–3,100 deaths per million people, against 350 in Asia and 180 in Africa: 8 to 17 times more. Each continent's deadliest week came at a different time, from January 2021 in Europe and North America to January 2023 in Oceania.
2. **Vaccination lowered the case fatality rate within countries.** Compared across countries, the more-vaccinated ones reported *more* deaths afterwards, because their populations were older. Comparing each country with itself over time, every 10 percentage points of full vaccination coverage went with a case fatality rate about 9% lower.
3. **Stricter restrictions were followed by slower case growth.** A 10-point rise in the stringency index went with weekly case growth about 4–4.5% lower one to four weeks later, although part of this may reflect voluntary behaviour that changed at the same time.
4. **Age explains most of the difference between countries.** Median age alone accounts for 58% of the cross-country variation in reported deaths per million; adding GDP per capita raises this to 68%. At the same median age, middle-income countries reported the most deaths.
5. **Limited testing inflated case fatality rates.** Once age and income are held fixed, each extra 10 percentage points of test positivity went with a 1.5 times higher reported case fatality rate, consistent with many undetected mild cases.
6. **Hospital and ICU occupancy tracked deaths closely,** with a median weekly correlation of about 0.9 in the 35–38 countries, most of them European, that reported it. After Omicron arrived, each ICU patient-week came with more deaths than before.

The lesson that runs through all six: **age structure and reporting capacity shape the reported numbers as much as the virus does.** Comparisons that ignore them can point in the wrong direction.

---

## 1. Introduction

### 1.1 Background

The World Health Organization declared COVID-19 a pandemic on 11 March 2020 and ended the global health emergency on 5 May 2023. In between, countries counted cases and deaths in very different ways, vaccinated at very different speeds and imposed restrictions of very different strictness. That variation makes the pandemic a natural, if messy, setting for comparing countries. It is also a cautionary tale about how much reported statistics depend on who is counting, and how.

### 1.2 Purpose and research questions

The aim is to describe how the pandemic unfolded worldwide from 2020 to 2023 and to answer six questions, set before any analysis was run:

| # | Theme | Question |
|---|---|---|
| Q1 | Regional trajectories | How did the timing and size of case and death waves differ across continents? |
| Q2 | Vaccines and mortality | Did countries with higher full-vaccination coverage by mid-2022 see lower death rates afterwards? |
| Q3 | Lockdown stringency | Was a higher stringency index associated with slower case growth 2–4 weeks later? |
| Q4 | Demographics and wealth | How much of the cross-country gap in deaths per million is explained by median age and GDP per capita? |
| Q5 | Testing and reported cases | Did countries with high test-positivity rates likely undercount cases, distorting case fatality rates? |
| Q6 | Hospital burden | Where hospital data exists, how closely did ICU and hospital occupancy track deaths? |

### 1.3 Scope

* **Geography:** every country and territory in the dataset (234 after cleaning). Statistical tests use the 194 countries left after setting aside 38 territories with fewer than 100,000 people and two countries that reported almost no cases (North Korea and Turkmenistan).
* **Period:** 1 January 2020 to 31 December 2023. Data from early 2024 was held back and used only once, to test a forecast.
* **Measures:** reported (laboratory-confirmed) cases and deaths, vaccination coverage, testing, hospital and ICU occupancy, the Oxford stringency index, median age and GDP per capita.

---

## 2. Data and methodology

### 2.1 Data sources

| Source | What it provides | Notes |
|---|---|---|
| Our World in Data (OWID) COVID-19 dataset | Cases and deaths (from WHO), vaccinations, tests and test positivity, hospital and ICU patients, Oxford COVID-19 Government Response Tracker stringency index, population, median age, GDP per capita (PPP) | Final release; OWID stopped updating it in August 2024. 19 of its 67 columns were used. |
| Johns Hopkins University CSSE COVID-19 time series | Confirmed cases and deaths by country | Archived in March 2023; used only as an independent cross-check |
| Natural Earth, Admin 0 countries (1:110m) | Country boundaries | Used to draw the maps |

### 2.2 Preparing the data

The raw file has 429,435 rows. Cleaning followed seven steps:

1. Kept dates from 1 January 2020 to 31 December 2023.
2. Removed aggregate rows (continents, income groups, World) and the UK's four nations, which would otherwise double-count.
3. Merged duplicated country-date rows (East Timor, Faroe Islands).
4. Dropped five locations with no case or death series at all (Hong Kong, Macao, Northern Cyprus, Taiwan, Western Sahara).
5. Flagged rather than deleted two implausible reporters (North Korea and Turkmenistan, which reported almost no cases for four years) and 38 territories with fewer than 100,000 people, whose per-capita rates swing wildly.
6. Capped full-vaccination coverage at 100%. Gibraltar, Qatar, Tokelau and the United Arab Emirates exceeded it because non-residents were vaccinated but only residents count in the population.
7. Carried cumulative totals forward across gaps inside a series, but never past a country's last report.

**Reporting grain.** OWID's case and death figures come from the WHO, which publishes weekly totals. In the "daily" file they appear as one weekly total every Sunday and zeros on the other six days: every non-zero value falls on a Sunday. All time-series analysis was therefore done on **weekly** data. A conventional 7-day rolling average on this file only produces a staircase.

**Backlog repair.** Some countries paused reporting and then filed several weeks of deaths at once. China's 47,687 deaths in the week of 5 February 2023 is the largest example. Where a large value followed a run of up to eight zero weeks, it was spread evenly back over those weeks. This moved 0.73% of deaths and 0.05% of cases to earlier weeks and left every total unchanged. Lumps that followed small non-zero weeks were left alone; the largest is India's 1,254 deaths in the week of 22 October 2023, when it usually reported one to three a week.

**Validation.**

* The cleaned countries add up to OWID's own World totals within 0.06% (773.9 million cases and 7.02 million deaths by the end of 2023).
* Against Johns Hopkins (data to March 2023), world deaths agree within 0.3%, and 179 of the 195 matched countries are within ±5%. World cases differ by 13.7%, mostly because the two sources counted China's 2022–23 wave differently.

### 2.3 Analysis approach

Each question got the method that fits its data. Country-level rates are heavily skewed (deaths per million range from 1 to 6,587, with a mean 1.4 times the median), so the analysis uses rank-based tests and log scales throughout.

| Question | Main measures | Method | Why this method |
|---|---|---|---|
| Q1 | Deaths per million by continent; weekly waves | Kruskal–Wallis test, then pairwise Mann–Whitney tests with Holm correction; share of deaths by pandemic phase; log-linear growth rates | Rank-based tests suit skewed rates; Holm keeps 15 pairwise tests from producing false positives |
| Q2 | % fully vaccinated; deaths per million after mid-2022; quarterly case fatality rate (CFR) | (A) Cross-country correlation and regression with age and GDP controls. (B) Two-way fixed effects: country and quarter effects, standard errors clustered by country | Design B compares each country with itself, removing everything stable about a country |
| Q3 | Stringency index in week *t*; weekly case growth in weeks *t*−2 to *t*+7 | Two-way fixed effects (country and week), standard errors clustered by country, with "placebo" weeks before the stringency reading | Removes country averages and global shocks; the placebo weeks test for reverse timing |
| Q4 | log deaths per million; median age; GDP per capita | Ladder of regression models; variance inflation factors; standardised coefficients; squared GDP term | Measures how much each factor explains and tests for an inverted U |
| Q5 | Mean test positivity to June 2022; CFR | Spearman correlation, Mann–Whitney by testing level, regression with age and GDP controls | Tests for a confounder that hides the effect |
| Q6 | Weekly ICU and hospital patients; weekly deaths | Per-country Spearman correlations at lags of −2 to +4 weeks; Wilcoxon signed-rank test before and after Omicron | Within-country time series; paired test because each country is compared with itself |

**Trend modelling** used rolling averages, log-linear regression for doubling and halving times, and three forecasting methods for global weekly deaths: naive, log-linear trend and Holt's damped trend. The forecasts were judged by a rolling-origin backtest (4,296 forecasts from 179 starting weeks, 1–8 weeks ahead, scored by median absolute percentage error) and by one true out-of-sample test on January–February 2024.

Effects are reported with 95% confidence intervals; the significance level is 5%.

### 2.4 Tools

Python 3.13 with pandas, NumPy, SciPy, statsmodels, matplotlib, seaborn and Plotly, in a single Jupyter notebook that runs from raw data to every figure and table in about six minutes.

---

## 3. Findings

### 3.1 The pandemic at a glance

| Year | Reported cases | Reported deaths | Share of all deaths | Reported CFR |
|---|---|---|---|---|
| 2020 | 80.3 million | 1.90 million | 27% | 2.36% |
| 2021 | 200.2 million | 3.55 million | 51% | 1.77% |
| 2022 | 423.7 million | 1.25 million | 18% | 0.29% |
| 2023 | 69.2 million | 0.32 million | 5% | 0.47% |

More than half of all reported cases came in 2022, the year of Omicron, but 78% of deaths came in 2020 and 2021, before most people were vaccinated. The world was 49% fully vaccinated by the end of 2021, 60% by mid-2022 and 65% by the end of 2023, with Africa far behind (18% by mid-2022, 32% by the end of 2023). The reported CFR fell eightfold from 2020 to 2022. Its small rise in 2023 reflects less testing: fewer mild cases were being counted.

![Weekly reported cases and deaths, world](../outputs/figures/05a_global_weekly_cases_deaths.png)
*Figure 2. Weekly reported cases and deaths worldwide (as reported, before backlog repair). The deadliest week was 24 January 2021, with about 104,000 deaths. The case spike of December 2022 is China's exit from zero-COVID; the death spike of February 2023 is China reporting a backlog in a single week.*

### 3.2 Q1 · Regional trajectories

**Answer: very differently, in both size and timing.** By the end of 2023 the Americas and Europe had reported 8 to 17 times more deaths per million than Asia and Africa, and each continent's deadliest wave came at a different time.

| Continent | Deaths per million, end-2023 | Median country | Deadliest week (deaths) | Share of deaths after June 2022 |
|---|---|---|---|---|
| South America | 3,105 | 2,253 | 18 Apr 2021 | 4% |
| Europe | 2,802 | 2,668 | 24 Jan 2021 | 10% |
| North America | 2,734 | 1,832 | 24 Jan 2021 | 11% |
| Oceania | 699 | 580 | 1 Jan 2023 | 52% |
| Asia | 349 | 481 | 23 May 2021 | 12% |
| Africa | 182 | 102 | 8 Aug 2021 | 1% |

*Continent figures are totals divided by continent population; "median country" is the middle country's own rate.*

**Size.** The differences are far too large for chance (Kruskal–Wallis H = 112.5, p < 0.001). The effect size ε² = 0.58 means continent accounts for more than half of the rank variation in deaths per million. After Holm correction, 12 of the 15 continent pairs differ; the exceptions are Europe and South America, North America and South America, and Asia and Oceania.

![Reported COVID-19 deaths per million, cumulative to end of 2023](../outputs/figures/05f_map_deaths_per_million.png)
*Figure 3. Reported deaths per million by the end of 2023. Of the 194 countries analysed, Peru has the highest rate (6,587 per million), followed by Bulgaria, North Macedonia, Bosnia and Herzegovina and Hungary.*

**Timing.** Cases peaked in January 2022 almost everywhere, in the Omicron BA.1 wave; Asia's case peak came in December 2022, when China ended its zero-COVID policy. Deaths peaked earlier and at different times: in the Alpha winter of January 2021 in Europe and North America, the Gamma wave of April 2021 in South America, and the Delta waves of mid-2021 in Asia and Africa. Oceania is the outlier: its deadliest week came in January 2023, and more than half of its deaths came after mid-2022, when 62% of its people were already fully vaccinated.

![COVID-19 waves by continent](../outputs/figures/05c_continent_waves_small_multiples.png)
*Figure 4. Weekly cases and deaths per million by continent (blue), against the other five continents (grey), with the same scale in every row of a column.*

![Share of deaths by pandemic phase](../outputs/figures/06a_q1_death_share_by_phase.png)
*Figure 5. When each continent recorded its deaths. South America recorded 74% of its deaths before July 2021; Oceania recorded 52% after June 2022.*

**Speed.** Omicron also spread far faster than earlier variants. Fitting a straight line to log weekly cases over the four weeks before each peak, cases doubled every 5 days in South Africa's Omicron wave (95% CI 3 to 17 days), against about 17 days for Alpha in the UK and Delta in India, and 14 days for Omicron worldwide (Figure 11).

**Confidence: strong** for reported deaths. **Caveat:** these are reported deaths, not excess deaths. Under-counting is worst where death registration is weakest, in Africa and parts of Asia, so the true gap between continents is smaller than the reported one. Oceania's late and smaller toll is consistent with delay buying time for vaccination, but this analysis does not test that.

### 3.3 Q2 · Vaccines and mortality

**Answer: not across countries, but yes within them.** More-vaccinated countries reported more deaths afterwards, mostly because they were older; with age and GDP held fixed, the difference disappears. Within each country, the case fatality rate fell as coverage rose.

**Design A: comparing countries.** For the 114 countries that kept reporting deaths through March 2023, coverage on 30 June 2022 was compared with deaths per million from July 2022 to March 2023.

| Model | Change in later deaths per million per +10 pp coverage | 95% CI | R² |
|---|---|---|---|
| Vaccination only | +45% | +28% to +65% | 0.25 |
| + median age | +1% | −9% to +13% | 0.69 |
| + median age + GDP | −3% | −13% to +9% | 0.70 |

![Q2 design A](../outputs/figures/06b_q2_vaccination_raw_vs_adjusted.png)
*Figure 6. Left: across countries, higher coverage goes with more later deaths (Spearman ρ = +0.48). Right: after removing what age and GDP predict, no link is left (partial ρ = −0.01).*

This is **confounding** in its clearest form. Older, richer countries both vaccinated more and had more people at high risk of dying, so a cross-country comparison mostly measures age.

**Design B: comparing each country with itself.** For 188 countries, each quarter from July 2020 to December 2022 with at least 1,000 cases and 10 deaths gives one observation (1,298 country-quarters). The outcome is the quarterly CFR. Country effects remove everything stable about a country (age structure, health system, reporting habits); quarter effects remove changes common to all countries in the same quarter.

| Model | Change in CFR per +10 pp coverage | 95% CI |
|---|---|---|
| Pooled, no controls | −18.9% | −21.1% to −16.7% |
| + quarter effects | −18.4% | −22.3% to −14.4% |
| **+ country effects (two-way fixed effects, main)** | **−9.3%** | **−13.3% to −5.2%** |
| Same, coverage at the end of the quarter | −7.9% | −11.7% to −3.9% |
| Same, coverage in the previous quarter | −9.2% | −13.6% to −4.6% |

Within countries, each 10 percentage points of coverage went with a CFR about 9% lower (p < 0.001). The estimate holds whether coverage is measured during, at the end of, or before the quarter. A rollout from 0% to 70% implies roughly half the CFR. That agrees with what clinical trials showed for individuals, which raises confidence in the direction of the effect.

**Confidence: moderate.** **Caveats:** the CFR also moves with testing, so a quarter with more testing has a lower CFR whatever the vaccination level. Variants and immunity from prior infection changed within countries at the same time as vaccination, and quarter effects only remove the part that was common to all countries.

### 3.4 Q3 · Lockdown stringency

**Answer: yes.** Weeks with stricter measures were followed by slower case growth, most strongly one to two weeks later and still clearly four weeks later, after removing each country's average and each calendar week's global trend.

The analysis covers March 2020 to December 2021 (before Omicron, while stringency data is dense), about 12,000 country-weeks. The outcome is the week-on-week change in log cases, *h* weeks after the stringency reading.

![Stringency effect by week](../outputs/figures/06c_q3_stringency_effect_by_week.png)
*Figure 7. Change in weekly case growth per 10 extra stringency points, by weeks after the stringency reading, with 95% confidence band.*

* A 10-point higher stringency index went with weekly case growth 4.6 log-points lower two weeks later (95% CI: 3.7 to 5.5 lower), meaning cases grew about 4.5% less per week. The effect was −4.3 at three weeks and −3.9 at four weeks, and it faded slowly to −3.0 by seven weeks.
* The raw correlation is only −0.07. Governments tightened exactly when cases were surging, which hides the slowing effect until country and week effects are removed.
* The placebo two weeks *before* the reading is close to zero (−0.6, 95% CI −1.5 to +0.3), as it should be.

**Confidence: moderate.** **Caveats:** the coefficient one week before the reading (−2.0) is not zero. That hints at anticipation (people changing behaviour before rules were formalised) or at restrictions persisting from week to week. Policy and voluntary behaviour moved together, so this is the effect of the whole package rather than of the rules alone. The stringency index also measures policies on paper, not compliance.

### 3.5 Q4 · Demographics and wealth

**Answer: most of it.** Median age alone explains 58% of the cross-country variation in log deaths per million; age plus an inverted-U effect of GDP explains 68% (180 countries).

| Model | R² | Adjusted R² |
|---|---|---|
| Median age | 0.58 | 0.57 |
| log GDP per capita | 0.51 | 0.50 |
| Median age + log GDP | 0.60 | 0.60 |
| Median age + log GDP + (log GDP)² | 0.68 | 0.68 |

![Age and wealth](../outputs/figures/06d_q4_age_and_wealth.png)
*Figure 8. Left: deaths per million rise steeply with median age. Right: at equal median age, the toll peaks among middle-income countries.*

* **Age dominates.** Each extra 10 years of median age multiplies deaths per million by about 2.9 at the same GDP. In standardised terms, age's effect (β = 0.54) is twice GDP's (β = 0.27).
* **Age and GDP overlap** (their rank correlation is 0.84), but not so much that the model cannot separate them: the variance inflation factor is 3.1, under the usual warning level of 5.
* **GDP works as an inverted U.** At the same median age, reported deaths per million peak at a GDP per capita of about $15,000 and fall on both sides.
* **Testing adds information.** Adding test positivity to age and GDP raises R² from 0.62 to 0.73 in the 154 countries with testing data.
* **Outliers have stories.** Peru (median age 29) reported the highest toll in the world, while Japan, with the oldest population, reported a low one.

**Confidence: strong**, as a description. **Caveats:** GDP mixes real protection (better health care) with better death registration, which is why the poorest countries sit low on the curve. Country averages say nothing about individuals.

### 3.6 Q5 · Testing and reported cases

**Answer: yes, once age and income are held fixed.** High-positivity countries very likely missed many cases, which inflated their case fatality rates.

| Testing level (mean positivity to June 2022) | Countries | Median CFR |
|---|---|---|
| Adequate (under 5%) | 40 | 1.19% |
| Middling (5–10%) | 57 | 1.13% |
| Limited (over 10%) | 63 | 1.28% |

In the raw data, the CFR barely differs by testing level (Spearman ρ = +0.07, p = 0.36; Mann–Whitney adequate vs limited, p = 0.43). That is a **masking** confounder at work. Low-testing countries are also younger, which pushes their CFR *down*, while their missed mild cases push it *up*, and the two cancel out.

![Testing and CFR](../outputs/figures/06e_q5_testing_vs_cfr.png)
*Figure 9. Left: raw positivity and CFR, almost no link. Right: both with the part predicted by age and GDP removed; the link appears.*

With age and GDP in the model (154 countries), each extra 10 percentage points of positivity goes with a **1.51 times higher CFR** (95% CI 1.15 to 1.99, p = 0.003).

**Confidence: moderate.** **Caveats:** the result rests on one model specification. Positivity is a single average up to June 2022 and is available for 160 of the 194 countries.

### 3.7 Q6 · Hospital burden

**Answer: very closely, where data exists.** Weekly occupancy and weekly deaths rose and fell together, usually in the same week or with deaths one week behind.

| Measure | Countries (European) | Median same-week Spearman ρ | Best lag of 0 or 1 week |
|---|---|---|---|
| Hospital patients | 35 (26) | 0.92 | 74% of countries |
| ICU patients | 38 (26) | 0.87 | 66% of countries |

![ICU occupancy and deaths](../outputs/figures/06f_q6_icu_vs_deaths.png)
*Figure 10. ICU patients and weekly deaths, each indexed to its own peak, in the four most populous countries with ICU data.*

One relationship changed with Omicron. Deaths per ICU patient-week rose from a median of **0.79 before mid-December 2021 to 1.13 afterwards** (Wilcoxon signed-rank p < 0.001, 37 countries), so ICU occupancy understated the death toll more than before. Plausible reasons include older, frailer patients for whom intensive care was not appropriate, shorter ICU stays, and more deaths *with* rather than *from* COVID-19; the data cannot tell these apart.

**Confidence: strong for these countries, limited beyond them.** **Caveat:** 26 of the 38 countries with ICU data are European, so this says little about Africa, Asia or Latin America.

### 3.8 Trends and forecasting

**Smoothing.** On weekly data, a rolling mean over a few weeks replaces the 7-day average. A *trailing* window, the kind a live dashboard can compute, lags the truth: a trailing 3-week mean put the deadliest week at 31 January 2021, one week after the real peak on 24 January. A *centred* window has no lag but needs future data, so it only works for looking back.

**Growth rates.** Log-linear regression on the four weeks before and after each peak gives the rates below. With only five weekly points per fit, the intervals are wide.

| Wave | Doubling time (95% CI) | Halving time |
|---|---|---|
| Alpha, United Kingdom | 17 days (13–28) | 16 days |
| Delta, India | 17 days (10–43) | 18 days |
| Omicron BA.1, South Africa | 5 days (3–17) | 13 days |
| Omicron BA.1, world | 14 days (10–28) | 30 days |

![Doubling times](../outputs/figures/07b_wave_doubling_times.png)
*Figure 11. Log-linear fits to four waves. On a log scale, constant exponential growth or decline is a straight line.*

**Forecasting.** Three methods forecast global weekly deaths 1–8 weeks ahead in a rolling-origin backtest:

| Method | 1 week | 4 weeks | 8 weeks |
|---|---|---|---|
| Holt's damped trend | 5.5% | 20.9% | 36.4% |
| Naive (next week = this week) | 6.6% | 22.1% | 34.8% |
| Log-linear trend (6 weeks) | 9.7% | 31.0% | 57.5% |

*Median absolute percentage error; lower is better.*

Holt's method was best for one to six weeks ahead, the naive forecast was hard to beat and won at seven to eight weeks, and extending the trend was worst at every horizon, because waves turn. In the true out-of-sample test, all three methods were within 10% for the first two weeks of 2024. Deaths then peaked in the week of 7 January and fell by more than half by late February, a turn none of the methods could see. Average errors over the eight weeks were 51% for naive, 59% for Holt and 107% for the trend, and Holt's 80% prediction interval contained only five of the eight weeks.

![Forecast vs held-out 2024 data](../outputs/figures/07d_forecast_2024_out_of_sample.png)
*Figure 12. Forecasts made on 31 December 2023 against what was later reported. The October 2023 spike is India's backlog of 1,254 deaths.*

### 3.9 Data quality

Data quality turned out to be a finding in its own right:

* **Reporting faded out.** The number of countries reporting at least one death per quarter peaked at 189 in early 2022 and fell to 65 by the end of 2023 (Figure 13). Late "world" totals cover a shrinking set of countries.
* **Backlogs create fake peaks.** Without repair, China's February 2023 backlog would appear as one of the deadliest weeks of the pandemic.
* **Sources disagree on cases, not deaths.** WHO and Johns Hopkins agree on world deaths within 0.3% but differ on cases by 13.7%.
* **Testing changes what a "case" is.** That is the whole of Q5.

![Reporting decay](../outputs/figures/04d_reporting_decay.png)
*Figure 13. Countries reporting at least one COVID-19 death in each quarter, out of 194.*

---

## 4. Discussion: insights across the questions

1. **Age is the master variable.** It explains most of the cross-country gap (Q4), creates a false link between vaccination and deaths (Q2) and hides the testing effect (Q5). Any comparison of COVID-19 outcomes between countries that ignores age structure is suspect.
2. **Reported data measure the surveillance system as well as the virus.** Testing levels change the CFR, reporting faded after 2022, backlogs create fake peaks and sources disagree on case counts. Every number in this report is a *reported* number.
3. **Within-country comparisons beat between-country comparisons.** The two questions answered by comparing countries with themselves over time (Q2 and Q3) gave the most credible estimates of what vaccines and policies did. The cross-country comparisons mostly measured which populations were old and which countries counted well.
4. **The pandemic changed character in 2022.** The reported CFR fell from 2.4% in 2020 to 0.3% in 2022, Omicron spread about three times faster than earlier variants, and ICU occupancy understated deaths more after it arrived. An indicator calibrated on one phase of an epidemic needs re-checking in the next.
5. **Forecasts work for weeks, not turning points.** Simple methods forecast global deaths one to four weeks ahead with median errors of 5–21%, but none of them could anticipate the turn of January 2024.

---

## 5. Limitations

* **Reported deaths are not the true death toll.** This analysis uses confirmed COVID-19 deaths. The WHO estimated about 14.9 million excess deaths associated with the pandemic in 2020 and 2021, nearly three times the 5.4 million COVID-19 deaths reported in those two years. The gap is largest where death registration is weakest, which would narrow the differences between continents in Q1.
* **Country averages, not individuals.** All data are country or country-week aggregates. An association between countries is not an effect on individuals (the *ecological fallacy*).
* **Observational data.** Nothing here is a randomised experiment. Fixed effects remove stable differences between countries and shocks common to all of them, but not changes inside a country that happened at the same time, such as new variants, waning immunity, boosters or behaviour.
* **Missing variables.** The dataset has no information on variants, prior infection, vaccination by age group, boosters, treatments, comorbidities or mobility.
* **Unequal coverage.** Testing, hospital and ICU data come mostly from richer countries; 26 of the 38 countries with ICU data are European.
* **Static covariates.** Median age and GDP per capita are single values per country, not time series.
* **Analytic choices.** Results depend on choices such as the reference dates, the minimum case and death counts per quarter in Q2, the backlog-repair rule and the model specifications. Robustness checks were run for the most important ones (exposure timing in Q2, placebo weeks in Q3), not for all.
* **Weekly resolution.** Because the source data is weekly, nothing finer than a week can be studied.

---

## 6. Conclusion

Over four years, the world reported 774 million COVID-19 cases and 7.0 million deaths, but the burden fell very unevenly. The Americas and Europe reported 8 to 17 times the deaths per million of Asia and Africa, deaths peaked in different waves on each continent, and nearly four in five deaths came in 2020 and 2021.

The six questions point to three forces behind those differences:

* **Who was at risk:** age structure explains most of the gap between countries.
* **What countries did:** within countries, vaccination went with lower case fatality and stricter restrictions with slower growth.
* **Who was counting:** testing and reporting capacity changed the numbers themselves.

The most transferable lessons are about method. **Adjust for age** before comparing countries. **Prefer within-unit comparisons over time** to cross-sectional ones when asking what an intervention did. **Validate against a second source**, and **look for reporting artifacts** before interpreting a spike. And **state uncertainty and caveats alongside every finding**, because a raw comparison can point in exactly the wrong direction, as it did for vaccination here.

**Next steps** that would strengthen these conclusions:

1. Repeat Q1 and Q4 with **excess mortality** to separate the real toll from reporting.
2. Use **age-standardised death rates** to separate age from everything else.
3. Split the vaccination analysis by **variant era** and add **booster** coverage.
4. Add **mobility data** to Q3 to separate the effect of the rules from voluntary behaviour.

---

## References

* Mathieu, E., Ritchie, H., Rodés-Guirao, L., et al. (2020). *Coronavirus Pandemic (COVID-19).* Our World in Data. <https://ourworldindata.org/coronavirus>; data: <https://github.com/owid/covid-19-data>
* Dong, E., Du, H., & Gardner, L. (2020). An interactive web-based dashboard to track COVID-19 in real time. *The Lancet Infectious Diseases*, 20(5), 533–534. Data: <https://github.com/CSSEGISandData/COVID-19>
* Hale, T., Angrist, N., Goldszmidt, R., et al. (2021). A global panel database of pandemic policies (Oxford COVID-19 Government Response Tracker). *Nature Human Behaviour*, 5, 529–538.
* World Health Organization (2022, 5 May). *14.9 million excess deaths associated with the COVID-19 pandemic in 2020 and 2021.* <https://www.who.int/news/item/05-05-2022-14.9-million-excess-deaths-were-associated-with-the-COVID-19-pandemic-in-2020-and-2021>
* Natural Earth. *Admin 0 – Countries, 1:110m.* <https://www.naturalearthdata.com/>

---

## Appendix A. Reproducing the analysis

| Path | Contents |
|---|---|
| `covid19_case_study.ipynb` | The full analysis, steps 1–9, with explanations before each step |
| `data/raw/` | OWID file and codebook, Johns Hopkins time series, Natural Earth boundaries (downloaded by the notebook if missing) |
| `data/clean/` | `covid_daily_clean.csv`, `covid_weekly_clean.csv` (with backlog-repaired and smoothed columns), `covid_country_summary.csv` (one row per country) |
| `outputs/figures/` | Every chart in this report, and more, as PNG |
| `outputs/tables/` | Every result table as CSV, including `06_results_summary.csv` and `08_insights_scorecard.csv` |
| `outputs/html/` | Interactive charts: a country explorer, a deaths-per-million map and an animated vaccination map |
| `report/` | This report as Markdown, HTML and PDF |

To re-run everything: `pip install -r requirements.txt`, then `jupyter nbconvert --to notebook --execute covid19_case_study.ipynb`.

## Appendix B. Glossary

| Term | Meaning |
|---|---|
| Case fatality rate (CFR) | Reported deaths ÷ reported cases. Not the infection fatality rate: undetected infections are missing from the denominator. |
| Deaths per million | Reported deaths ÷ population × 1,000,000, so that countries of different sizes can be compared. |
| Spearman ρ | Correlation of ranks, from −1 to +1; robust to skew and outliers. |
| Partial correlation | Correlation left after removing the part of both variables that other variables (here age and GDP) predict. |
| Kruskal–Wallis test, ε² | Rank-based test of whether several groups differ; ε² is the share of rank variation explained by the groups. |
| Mann–Whitney U, Holm correction | Rank-based test for two groups; Holm adjusts p-values when many tests are run at once. |
| R² | Share of the variation in the outcome that a regression model accounts for. |
| Two-way fixed effects | Regression with one effect per country and one per period, so each country is compared with itself, relative to what happened everywhere at the same time. |
| Clustered standard errors | Uncertainty estimates that allow repeated observations of the same country to be correlated. |
| Log-points | Differences in natural logs × 100; small values are close to percentage changes. |
| Variance inflation factor (VIF) | How much a coefficient's uncertainty is inflated by its overlap with other predictors; above about 5 is a warning sign. |
| Confounder | A third variable that affects both the exposure and the outcome. A *masking* confounder hides a real effect instead of creating a false one. |
| Placebo test | Checking for an "effect" where there should be none (here, before the exposure) to test the design. |
| MdAPE | Median absolute percentage error of a forecast. |
| Rolling-origin backtest | Re-running a forecast from many past dates, using only the data available on each date, and comparing it with what happened. |
| Ecological fallacy | Wrongly inferring individual-level effects from group-level data. |

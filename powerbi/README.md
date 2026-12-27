# Power BI report

An interactive version of the COVID-19 case study, built in Power BI from the cleaned tables in this repository.

## Open it

1. Install [Power BI Desktop](https://www.microsoft.com/download/details.aspx?id=58494) (free, Windows only). You don't need an account: close the sign-in window if it appears.
2. Download the whole [repository](https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis) (**Code > Download ZIP**, then extract it) or clone it. `Covid19.pbip` doesn't open on its own, because the report itself is in the `Covid19.Report` and `Covid19.SemanticModel` folders next to it.
3. In the `powerbi` folder, open `Covid19.pbip`.
4. Select **Home > Refresh**. The charts are empty until you do. If Power BI asks how to connect to `raw.githubusercontent.com`, choose **Anonymous**, then **Connect**.

## Pages

| Page | What it shows |
|---|---|
| Overview | Key numbers, weekly deaths and cases, and each continent's death rate and vaccination |
| Countries | A map and a ranking of deaths per million. Click a country to see its numbers |
| Vaccination | Coverage over time, a ranking of countries, and why more vaccinated countries reported more deaths later |
| Explorer | Any country against its continent: deaths, cases, vaccination and strictness of measures |
| Findings | The study's six questions and answers, and the strongest pattern: older countries reported far more deaths |

The Continent and Year filters carry over from page to page.

## Data model

| Table | One row per | Source |
|---|---|---|
| Weekly | country and week | `data/clean/covid_weekly_clean.csv` |
| Country | country or territory | `data/clean/covid_country_summary.csv` |
| Date | day, 2020 to 2023 | made in Power Query |
| Findings | research question | `outputs/tables/08_insights_scorecard.csv` |
| Key Measures | none, it only holds the measures | |

Weekly links to Country by country code and to Date by the last day of the week. All three files load from this repository on GitHub. To load them from somewhere else, change the `DataRoot` parameter (**Home > Transform data > Edit parameters**).

## How the numbers are worked out

* **Cases and deaths** use the study's repaired weekly figures: when a country reported several weeks at once, the total is spread back over the weeks it skipped.
* **Deaths and cases per million** for one country use the population Our World in Data used, so they match the study. Continents and the world use the sum of their countries' populations.
* **Fully vaccinated** counts people, not percentages, so continents and the world add up correctly. A week without a report keeps the last reported figure.
* **Small differences from the study:** a few countries' weekly reports don't add up exactly to their final total. The largest is Chile, whose death rate here is about 5.5% higher than in the study.

## Files

* `Covid19.pbip`: opens the report.
* `Covid19.Report/`: the pages, the colour theme and the world map, which is made from the [Natural Earth](https://www.naturalearthdata.com/) boundaries in `data/raw/geo/`.
* `Covid19.SemanticModel/`: the tables, relationships and measures.

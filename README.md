# COVID-19 Cases, Deaths & Vaccination: a global data analysis case study

[![Home page of the COVID-19 case study website: the title “COVID-19 around the world: what shaped the toll?” over a dotted world map, above totals of 774 million cases and 7.0 million deaths](site/img/covid19-case-study.webp)](https://covid19-cases-deaths-vaccination-an.vercel.app)

<p align="center">
  <a href="powerbi/screenshots/overview.png"><img src="powerbi/screenshots/overview.png" width="49%" alt="Overview page of the Power BI report: key numbers, weekly deaths and cases, and each continent’s death rate and vaccination"></a>
  <a href="powerbi/screenshots/countries.png"><img src="powerbi/screenshots/countries.png" width="49%" alt="Countries page of the Power BI report: a world map and a ranking of deaths per million people"></a>
</p>

*Overview and Countries pages of the [Power BI report](#power-bi-report). Click a picture to enlarge it.*

A learning project that analyses the Our World in Data COVID-19 dataset for every country from January 2020 to December 2023, cross-checked against Johns Hopkins CSSE. It answers six research questions on regional waves, vaccination, lockdown stringency, age and wealth, testing, and hospital burden. [Educational only]

By Kurt Russel ([@Kortzyy](https://github.com/Kortzyy)).

**See it live:** <https://covid19-cases-deaths-vaccination-an.vercel.app>, with the interactive charts, the six findings, the full report and the notebook.

**Read the results:** [the report online](https://covid19-cases-deaths-vaccination-an.vercel.app/report/covid19_case_study_report.html) ([PDF](https://covid19-cases-deaths-vaccination-an.vercel.app/report/covid19_case_study_report.pdf)), or [`report/covid19_case_study_report.md`](report/covid19_case_study_report.md) here on GitHub.

## Contents

| Path | What it is |
|---|---|
| `index.html` | The website's home page: key numbers, interactive charts, the six findings and downloads |
| `covid19_case_study.ipynb` | The full analysis in 9 steps: questions, acquisition, cleaning, EDA, visualization, statistics, trend modelling, insights, report |
| `data/raw/` | Source files (the notebook downloads any that are missing) |
| `data/clean/` | Cleaned daily and weekly tables and a one-row-per-country summary |
| `outputs/figures/`, `outputs/tables/` | Every chart (PNG) and result table (CSV) |
| `outputs/html/` | Interactive Plotly charts: country explorer, deaths-per-million map, animated vaccination map |
| `report/` | The case study report (Markdown, HTML, PDF) and the script that builds it |
| `powerbi/` | The same data as an interactive Power BI report, saved as a Power BI project. Open `powerbi/Covid19.pbip` in Power BI Desktop |
| `site/` | Files the website needs: its stylesheet and scripts (`assets/`), the chart data (`data/`), full-screen chart pages (`charts/`), fonts, images and the notebook as a web page. `site/build_site.py` rebuilds the data, images and notebook page |

## Run it

Use Python 3.12, 3.13 or 3.14 (not 3.15):

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace covid19_case_study.ipynb   # a few minutes
python report/build_report.py                                                  # rebuilds the report's HTML and PDF
python site/build_site.py                                                      # rebuilds the website's files
```

## Website

The repository doubles as a static website, live at <https://covid19-cases-deaths-vaccination-an.vercel.app>. `index.html` is the home page, and Vercel (or any static host) can serve the folder as it is, with no build step.

* The three interactive charts (deaths map, vaccination map, country explorer) are drawn on the page by `site/assets/charts.js` from small data files in `site/data/`, which `site/build_site.py` makes from the notebook's charts in `outputs/html/` and the tables in `data/clean/`.
* Plotly is served from the site itself (`site/assets/vendor/`, the `plotly.js-geo-dist-min` 4.1.1 bundle, MIT licence), so the site loads nothing from other websites.
* After running the notebook again, `python site/build_site.py` refreshes the chart data, the images and the notebook page.

## Power BI report

A five-page report built on the cleaned tables in `data/clean/`: Overview, Countries, Vaccination, Explorer and Findings.

1. Install [Power BI Desktop](https://www.microsoft.com/download/details.aspx?id=58494) (free, Windows only; no account needed).
2. Download this whole repository (**Code > Download ZIP**, then extract it) or clone it. `Covid19.pbip` doesn't open on its own, because the report itself is in the two folders next to it.
3. Open `powerbi/Covid19.pbip`, then select **Home > Refresh**. The data loads from this repository, so there is nothing to set up.

[`powerbi/README.md`](powerbi/README.md) describes the pages, the data model and the measures.

## Data sources

* Our World in Data, *Coronavirus Pandemic (COVID-19)*: <https://github.com/owid/covid-19-data>
* Johns Hopkins University CSSE COVID-19 data: <https://github.com/CSSEGISandData/COVID-19>
* Oxford COVID-19 Government Response Tracker (the stringency index, as included in the Our World in Data file): <https://github.com/OxCGRT/covid-policy-dataset>
* Natural Earth admin-0 boundaries: <https://www.naturalearthdata.com/>

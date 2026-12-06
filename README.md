# COVID-19 Cases, Deaths & Vaccination: a global data analysis case study

A learning project that analyses the Our World in Data COVID-19 dataset for every country from January 2020 to December 2023, cross-checked against Johns Hopkins CSSE. It answers six research questions on regional waves, vaccination, lockdown stringency, age and wealth, testing, and hospital burden.

**Read the results:** [`report/covid19_case_study_report.md`](report/covid19_case_study_report.md) (also as HTML and PDF in `report/`).

**Setting it up on your own computer?** Follow [`HOW_TO_APPLY.md`](HOW_TO_APPLY.md).

## Contents

| Path | What it is |
|---|---|
| `covid19_case_study.ipynb` | The full analysis in 9 steps: questions, acquisition, cleaning, EDA, visualization, statistics, trend modelling, insights, report |
| `data/raw/` | Source files (the notebook downloads any that are missing) |
| `data/clean/` | Cleaned daily and weekly tables and a one-row-per-country summary |
| `outputs/figures/`, `outputs/tables/` | Every chart (PNG) and result table (CSV) |
| `outputs/html/` | Interactive Plotly charts: country explorer, deaths-per-million map, animated vaccination map |
| `report/` | The case study report (Markdown, HTML, PDF) and the script that builds it |

## Run it

Use Python 3.12, 3.13 or 3.14 (not 3.15):

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace covid19_case_study.ipynb   # a few minutes
python report/build_report.py                                                  # rebuilds the report's HTML and PDF
```

## Data sources

* Our World in Data, *Coronavirus Pandemic (COVID-19)*: <https://github.com/owid/covid-19-data>
* Johns Hopkins University CSSE COVID-19 data: <https://github.com/CSSEGISandData/COVID-19>
* Natural Earth admin-0 boundaries: <https://www.naturalearthdata.com/>

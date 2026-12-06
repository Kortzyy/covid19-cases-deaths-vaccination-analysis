# How to apply this case study to your GitHub repository

This guide takes the finished case study from the downloaded zip to your repository, [Kortzyy/covid19-cases-deaths-vaccination-analysis](https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis), and then online as a website on Vercel. Nothing has been committed, pushed or deployed for you. You do that yourself in steps 8 and 10.

* **Time:** about 15 minutes, plus 2 to 6 minutes if you run the notebook again.
* **Commands:** each step has a **Windows (PowerShell)** block and a **macOS / Linux (Terminal)** block. Run the lines one at a time.

> **Already applied an earlier version of this zip?** Extract the new one over your repository folder (step 4), then commit and push again (step 8). Git uploads only what changed.

**Steps:** [1. Install the tools](#step-1-install-the-tools) · [2. Download the zip](#step-2-download-the-zip) · [3. Clone your repository](#step-3-clone-your-repository) · [4. Put the files in](#step-4-put-the-files-into-the-repository) · [5. Set up Python](#step-5-set-up-python) · [6. Run the notebook](#step-6-run-the-notebook-optional) · [7. Rebuild the report and website](#step-7-rebuild-the-report-and-website-optional) · [8. Commit and push](#step-8-commit-and-push) · [9. Check it on GitHub](#step-9-check-it-on-github) · [10. Put it online with Vercel](#step-10-put-it-online-with-vercel) · [Using the results](#using-the-results) · [Troubleshooting](#troubleshooting)

## What's in the zip

| Path | What it is |
|---|---|
| `index.html` | The website's home page: the key numbers, the interactive charts, the six findings and the downloads |
| `covid19_case_study.ipynb` | The full analysis in 9 steps. It has already been run, and every chart and table is saved inside it |
| `report/` | The written report as Markdown, HTML and PDF (24 pages), plus `build_report.py`, which rebuilds the HTML and PDF |
| `outputs/figures/` | 23 charts (PNG) |
| `outputs/tables/` | 22 result tables (CSV) |
| `outputs/html/` | 3 interactive charts: country explorer, deaths-per-million map, animated vaccination map |
| `data/clean/` | Cleaned daily and weekly data, and a one-row-per-country summary (CSV, 51 MB) |
| `data/raw/` | The OWID codebook, the Johns Hopkins files and the world map shapes. The OWID data file (about 100 MB) is **not** in the zip: the notebook downloads it the first time it runs |
| `README.md` | The repository's front page |
| `requirements.txt` | The exact package versions the analysis used |
| `.gitignore` | Keeps `.venv/`, the 100 MB raw download and this zip out of Git |
| `site/` | Files the website needs: its fonts, web-sized charts, pictures of three report pages, copies of the interactive charts in the site's style that also fit a phone, and the notebook as a web page. `build_site.py` rebuilds all but the fonts and the world map |
| `vercel.json`, `.vercelignore` | Tell Vercel to serve the folder as a plain website, and which files to leave out |
| `HOW_TO_APPLY.md` | This guide |

## Step 1. Install the tools

| Tool | Needed for | Check that it's installed |
|---|---|---|
| Python 3.14 | Running the notebook | Windows: `py -3.14 --version` · macOS/Linux: `python3.14 --version` |
| Git | Sending the files to GitHub | `git --version` |
| VS Code with the Python and Jupyter extensions, or JupyterLab (step 5 installs it) | Opening the notebook (optional) | |
| Google Chrome or Microsoft Edge | Rebuilding the PDF (optional) | |

> **Use Python 3.14, not the newest 3.15.** The big download button on python.org now gives you 3.15, but `requirements.txt` pins pandas 3.0.5, which has no ready-made build for 3.15. `pip install` would then try to compile pandas and fail. The case study ran on Python 3.13, which no longer has installers. Python 3.14 installs the same package versions and gives identical results (tested). If you already have Python 3.12 or 3.13, those work too.

**Windows.** On <https://www.python.org/downloads/>, click **Download Python install manager** and install it. Then open PowerShell and run:

```powershell
py install 3.14
py -3.14 --version
```

For Git, install it from <https://git-scm.com/downloads> and keep the default options. They include Git Credential Manager, which handles the GitHub sign-in in step 8.

**macOS.** On <https://www.python.org/downloads/macos/>, download the newest **Python 3.14.x** installer and run it. If you use Homebrew, `brew install python@3.14` does the same. For Git, run `git --version`: if it's missing, macOS offers to install it.

**Linux.** Install Python 3.14 with its `venv` module from your distribution's packages, or with `uv python install 3.14`.

## Step 2. Download the zip

Download `covid19_case_study_project.zip` (about 25 MB) from the Claude project where it was delivered. Leave it in your **Downloads** folder: the commands in step 4 look for it there.

## Step 3. Clone your repository

This makes a local copy of your GitHub repository in a `projects` folder in your home folder. Avoid a OneDrive-synced folder: syncing the Python environment slows everything down.

Windows (PowerShell):

```powershell
mkdir $HOME\projects -Force
cd $HOME\projects
git clone https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis.git
cd covid19-cases-deaths-vaccination-analysis
```

macOS / Linux:

```bash
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis.git
cd covid19-cases-deaths-vaccination-analysis
```

Git prints `warning: You appear to have cloned an empty repository.` That's expected, because the repository has no files yet. If you cloned it before, just `cd` into that folder instead.

**Run every command from here on inside this repository folder.**

## Step 4. Put the files into the repository

Extract the zip straight into the repository folder, so the notebook sits at the top level and not inside a subfolder.

Windows (PowerShell):

```powershell
Expand-Archive -Path "$HOME\Downloads\covid19_case_study_project.zip" -DestinationPath . -Force
Get-ChildItem -Force
```

macOS / Linux:

```bash
unzip -o ~/Downloads/covid19_case_study_project.zip -d .
ls -a
```

You should see `.git`, `.gitignore`, `.vercelignore`, `covid19_case_study.ipynb`, `data`, `HOW_TO_APPLY.md`, `index.html`, `outputs`, `README.md`, `report`, `requirements.txt`, `site` and `vercel.json`.

> **Extracted it by double-clicking instead?** Then the files are in a new `covid19_case_study_project` folder. Move everything inside it up into the repository folder, including the hidden `.gitignore` file (in macOS Finder, press Cmd + Shift + . to show hidden files). Then delete the empty folder.

## Step 5. Set up Python

A virtual environment (the `.venv` folder) keeps this project's packages separate from the rest of your computer. `.gitignore` already keeps it out of Git.

Windows (PowerShell):

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install jupyterlab
```

macOS / Linux:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install jupyterlab
```

Your prompt now starts with `(.venv)`. Each time you open a new terminal for this project, `cd` into the folder and run the activate line again (the second line above).

If PowerShell says *running scripts is disabled on this system*, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and activate again.

## Step 6. Run the notebook (optional)

The notebook already contains all its results, so you can read it without running anything. To run it yourself, pick one way:

* **JupyterLab:** run `jupyter lab`. In the browser tab that opens, open `covid19_case_study.ipynb` and choose **Kernel > Restart Kernel and Run All Cells**.
* **VS Code:** choose **File > Open Folder** and pick the repository folder. Open the notebook, click **Select Kernel** (top right) > **Python Environments** > **.venv**, then click **Run All**.
* **One command, no editor:**

  ```
  jupyter nbconvert --to notebook --execute --inplace covid19_case_study.ipynb
  ```

The first run downloads the OWID data file (about 100 MB) into `data/raw/` and takes 2 to 6 minutes in total, depending on your internet and computer. Always start Jupyter or VS Code from the repository folder: the notebook reads and writes paths such as `data/raw/` relative to it.

## Step 7. Rebuild the report and website (optional)

You only need this after you edit `report/covid19_case_study_report.md` or run the notebook again:

```
python report/build_report.py
python site/build_site.py
```

The second line refreshes the files the website needs (step 10) from the new outputs. If it says *pdftoppm or the PDF not found*, that's fine: it keeps the pictures of the report pages already in `site/img/`. The first line rebuilds the report's HTML, then prints the PDF with Chrome or Edge, which it finds on its own. If it says *no Chrome/Chromium found*, tell it where your browser is and run it again:

```powershell
# Windows (PowerShell)
$env:CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

```bash
# macOS
export CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

Or open `report/covid19_case_study_report.html` in your browser and use **Print > Save as PDF**.

## Step 8. Commit and push

**First time using Git on this computer?** Tell it who you are. Use the email address of your GitHub account:

```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Stage everything, then check the list before you commit:

```
git add .
git status
```

The list should show `.gitignore`, `index.html`, `covid19_case_study.ipynb`, `data/…`, `outputs/…`, `report/…`, `site/…` and `vercel.json`. It must **not** show `.venv/`, `data/raw/owid-covid-data.csv` or the zip. If any of them appears, `.gitignore` is missing: run `git reset`, put `.gitignore` back (step 4), and run `git add .` again.

Commit and push:

```
git commit -m "Add COVID-19 case study: notebook, data, figures and report"
git branch -M main
git push -u origin main
```

Git compresses the files, so the push uploads about 26 MB. Give it a minute or two. The first time, Git opens a browser window so you can sign in to GitHub.

## Step 9. Check it on GitHub

Open <https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis>:

* The front page shows the README.
* `report/covid19_case_study_report.md` shows the full report with its charts, and `report/covid19_case_study_report.pdf` opens in GitHub's PDF viewer.
* The notebook is large (8 MB), so GitHub may not display it. Open it on nbviewer instead: <https://nbviewer.org/github/Kortzyy/covid19-cases-deaths-vaccination-analysis/blob/main/covid19_case_study.ipynb>
* GitHub shows `.html` files as code. To see the website with its interactive charts, put it online in step 10.

## Step 10. Put it online with Vercel

The repository is also a website: `index.html` is its home page, with the key numbers, the three interactive charts, the six findings, the report, the notebook and the data downloads. It needs no Python on the server, because the notebook has already done the computing and the charts run in the visitor's browser. So Vercel serves it like any static site, the same way it serves your other websites.

**Preview it on your computer first (optional).** In the repository folder, run:

```
python -m http.server 8000
```

Open <http://localhost:8000> in your browser. Press Ctrl + C in the terminal to stop it.

**Deploy it.** Push the repository first (step 8), then:

1. Sign in at <https://vercel.com> with your GitHub account.
2. Click **Add New… > Project**. Find `covid19-cases-deaths-vaccination-analysis` and click **Import**. If it isn't listed, use the link on that page to give Vercel access to the repository.
3. Set **Framework Preset** to **Other**. Leave **Root Directory** as `./`, and leave the build and output settings empty. `vercel.json` in the repository already sets the preset to Other and skips the install step, so Vercel serves the files as they are.
4. Click **Deploy**. After a minute or so, Vercel shows your site's address, such as `https://covid19-cases-deaths-vaccination-analysis.vercel.app`.

From then on, every push to `main` updates the site on its own. Put the address in your README and in the **About** box of your GitHub repository (the gear icon, then **Website**) so people can find it.

Prefer the command line? In the repository folder, run `npx vercel` and answer its questions, then `npx vercel --prod`. This needs Node.js. `.vercelignore` leaves out `.venv/` and the raw data, which keeps the upload under Vercel's 100 MB limit for command-line deploys.

## Using the results

| To… | Use |
|---|---|
| Share it with anyone | Your Vercel address from step 10: it works on phones too |
| Present the findings | `report/covid19_case_study_report.pdf`, or `outputs/figures/08_insights_at_a_glance.png` as a one-slide summary |
| Send the report as one file | `report/covid19_case_study_report.html`: every chart is inside it, and it works offline |
| Explore countries yourself | The three pages in `outputs/html/`. Open them in a browser; they need internet to load the chart library |
| Reuse the data | `data/clean/*.csv` in Excel, Power BI or any spreadsheet app. `covid_country_summary.csv` has one row per country |
| Quote an exact number | `outputs/tables/*.csv` hold the values behind every chart and table in the report |

## Troubleshooting

| Problem | Fix |
|---|---|
| `py` or `python3.14` is not recognized | Python 3.14 isn't installed yet, or the terminal was opened before you installed it. Close the terminal, open a new one, and repeat step 1. |
| `pip install` fails on pandas (*Could not find a version*, or a long compile error) | The environment uses Python 3.15, or one older than 3.12. Delete the `.venv` folder and repeat step 5 with Python 3.14. If you must stay on 3.15, install the newest versions instead: `pip install pandas numpy scipy statsmodels matplotlib seaborn plotly nbformat nbconvert ipykernel markdown jupyterlab`. Some numbers may then differ slightly from the report. |
| *running scripts is disabled on this system* | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and activate again. |
| `ModuleNotFoundError: No module named 'pandas'` in the notebook | The notebook is using another Python. In VS Code, click **Select Kernel** and pick **.venv**. In JupyterLab, close it, activate `.venv`, and run `jupyter lab` again. |
| `FileNotFoundError` for a file in `data/` | Jupyter was started from another folder. `cd` into the repository folder first, then start it again. |
| The OWID download fails or times out | Open <https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv> in your browser, save the file as `data/raw/owid-covid-data.csv`, and run the notebook again. |
| *no Chrome/Chromium found* | See step 7. |
| *Please tell me who you are* when committing | Run the two `git config` lines at the start of step 8. |
| The push asks for a password, or says authentication failed | GitHub doesn't accept your account password here. Git for Windows signs you in through the browser. Elsewhere, install GitHub CLI from <https://cli.github.com/> and run `gh auth login` once, or create a personal access token on GitHub (**Settings > Developer settings > Personal access tokens**) and paste it as the password. |
| `! [rejected] main -> main (fetch first)` | GitHub has a commit you don't have, such as a README made on the website. Run `git pull --rebase origin main`, then `git push`. If it reports a conflict in `README.md`, keep this project's version with `git checkout --theirs README.md`, then `git add README.md`, then `git rebase --continue`, then push. |
| A warning that a file is larger than 50 MB, or an error that it exceeds 100 MB | The raw OWID file got committed because `.gitignore` was missing. Run `git rm --cached data/raw/owid-covid-data.csv`, then `git commit --amend --no-edit`, then push again. |
| `LF will be replaced by CRLF` messages on Windows | Harmless notices about line endings. You can ignore them. |
| Vercel shows *404: NOT_FOUND* | `index.html` must be at the top of the repository. In Vercel, open the project's **Settings > Build and Deployment**, check that **Framework Preset** is **Other** and **Output Directory** is empty, then redeploy. |
| The Vercel build tries to install Python packages and fails | **Framework Preset** must be **Other**. Check that `vercel.json` was pushed with the rest of the files. |
| The charts on the website stay blank | They load the chart library from cdn.plot.ly. Check your internet connection, and try with any ad or script blocker turned off. |
| The website still shows old results | Run `python site/build_site.py` (step 7), then commit and push again. |

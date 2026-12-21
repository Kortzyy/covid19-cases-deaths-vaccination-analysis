# How to apply this update

This update fixes what a fresh scan of the repository turned up, and puts the case study's picture from your portfolio at the top of the README. It was made against the version now on GitHub (your commit *Credits*). Nothing has been committed, pushed or deployed for you: you do that yourself below.

* **Time:** about 5 minutes.
* **What you need:** `covid19_case_study_update.patch` (0.4 MB) from the Claude project, saved in your **Downloads** folder.
* **Commands:** each step has a **Windows (PowerShell)** block and a **macOS / Linux (Terminal)** block. In VS Code, open the repository folder and use **Terminal > New Terminal**.

## What changed

**Fixes from the scan**

* **The report's Validation list.** In section 2.2 of the report, the two points under *Validation* showed as one paragraph with stray `*` marks, on the web page and in the PDF. The Markdown had no blank line before the list: GitHub forgives that, but the script that builds the report doesn't. They're now a proper list, and the report's web page and PDF have been rebuilt (still 24 pages).
* **The licences in the credits.** The footers said the charts were drawn with Matplotlib, Seaborn and Plotly "(MIT)", but only Plotly uses the MIT licence: Matplotlib has its own licence, based on the Python Software Foundation's, and Seaborn uses the BSD licence. The credit now names each one, on the home page, the report, the notebook page and the three full-screen chart pages.
* **The picture of the report's first page** in the Resources section was made before you added *By: Kurt Russel* to the report, so it didn't show your name. It's been redrawn from the current PDF.
* **The report's Contents label** was a level-4 heading straight after the title, so screen readers heard the headings jump from level 1 to level 4. It's now a plain label, as on the notebook page, and looks the same.

**README**

* A picture of the case study's blue home page, the card with the dotted world map, now sits under the title. It's the screenshot you sent, saved in this repository as `site/img/covid19-case-study.webp`, and clicking it opens the live site.

**Checked, and working**

The scan also tested the website on a desktop and on a phone and found nothing else to fix: the three charts, the tabs, the country explorer (about 0.1 seconds per country with the processor slowed to phone speed), clicking a country on a map, the menu, the Contents lists on the report and notebook pages, all 41 linked files and 105 links within pages, keyboard focus, text contrast, no sideways scrolling from 320 to 1,920 pixels wide, no errors, and nothing loaded from other websites. The two build scripts pass a lint check, and apart from the old picture above they rebuild exactly the files that are committed.

**Files**

| Change | Files |
|---|---|
| New | `site/img/covid19-case-study.webp` |
| Updated | `README.md`, `HOW_TO_APPLY.md`, `index.html`, the three pages in `site/charts/`, `site/assets/reader.css`, `report/covid19_case_study_report.md`, `report/build_report.py`, `site/build_site.py` |
| Rebuilt by the scripts | `report/covid19_case_study_report.html`, `report/covid19_case_study_report.pdf`, `site/notebook.html`, `site/img/report-page-1.webp` |

The notebook, the data and the outputs are unchanged.

## Apply it to your repository

First make sure your copy matches GitHub and has nothing unsaved:

```
git pull
git status
```

`git status` should end with *nothing to commit, working tree clean*. If it lists changes, commit or undo them first.

Then apply the patch.

Windows (PowerShell):

```powershell
git apply --check "$HOME\Downloads\covid19_case_study_update.patch"
git apply "$HOME\Downloads\covid19_case_study_update.patch"
git status
```

macOS / Linux:

```bash
git apply --check ~/Downloads/covid19_case_study_update.patch
git apply ~/Downloads/covid19_case_study_update.patch
git status
```

The first line only tests the patch and changes nothing. If it prints nothing, the second line applies it, and `git status` lists the changed files in red, under *Changes not staged for commit*, with the new picture under *Untracked files*. That's expected: the next step stages them.

If the first line says *patch does not apply*, your files differ from the ones on GitHub. Run the same line with `--3way` instead of `--check` (for example `git apply --3way ~/Downloads/covid19_case_study_update.patch`): Git merges the update into your version and marks any lines it can't merge.

### Preview, then commit and push

Look at the website on your computer first:

```
python -m http.server 8000
```

Open <http://localhost:8000>, then press Ctrl + C in the terminal to stop it. To see the README with its picture, open `README.md` in VS Code and press Ctrl + Shift + V (Cmd + Shift + V on a Mac).

Then commit and push. Run all four lines, in this order. `git add -A` stages the changes: without it, `git commit` says *no changes added to commit* and the push sends nothing.

```
git add -A
git status
git commit -m "Fix the report's Validation list and the licence credits, and add a picture to the README"
git push
```

After `git add -A`, `git status` lists the files in the table above in green, under *Changes to be committed*. GitHub shows the README picture as soon as the push finishes, and Vercel puts the new version of the site online about a minute later. If your browser still shows the old site, reload with Ctrl + F5 (Windows) or Cmd + Shift + R (Mac).

## Setting it up on a new computer

The rest of this guide is for a new computer, or for anyone who wants to run the analysis themselves. It takes the project from [GitHub](https://github.com/Kortzyy/covid19-cases-deaths-vaccination-analysis) to a copy you can run, rebuild and put online. The finished case study is already online at <https://covid19-cases-deaths-vaccination-an.vercel.app>.

**Steps:** [1. Install the tools](#step-1-install-the-tools) · [2. Clone the repository](#step-2-clone-the-repository) · [3. Set up Python](#step-3-set-up-python) · [4. Run the notebook](#step-4-run-the-notebook-optional) · [5. Rebuild the report and website](#step-5-rebuild-the-report-and-website-optional) · [6. Preview the website](#step-6-preview-the-website) · [7. Commit and push](#step-7-commit-and-push) · [8. Put it online with Vercel](#step-8-put-it-online-with-vercel) · [Using the results](#using-the-results) · [Troubleshooting](#troubleshooting)

### What's in the repository

| Path | What it is |
|---|---|
| `index.html` | The website's home page: the key numbers, the interactive charts, the six findings and the downloads |
| `covid19_case_study.ipynb` | The full analysis in 9 steps. It has already been run, and every chart and table is saved inside it |
| `report/` | The written report as Markdown, HTML and PDF (24 pages), plus `build_report.py`, which rebuilds the HTML and PDF |
| `outputs/figures/` | 23 charts (PNG) |
| `outputs/tables/` | 22 result tables (CSV) |
| `outputs/html/` | 3 interactive charts: country explorer, deaths-per-million map, animated vaccination map |
| `data/clean/` | Cleaned daily and weekly data, and a one-row-per-country summary (CSV, 51 MB) |
| `data/raw/` | The OWID codebook, the Johns Hopkins files and the world map shapes. The OWID data file (about 100 MB) is **not** in the repository: the notebook downloads it the first time it runs |
| `site/` | Files the website needs: its stylesheets and scripts (`assets/`, with a copy of the Plotly chart library), the chart data (`data/`), full-screen chart pages (`charts/`), fonts, pictures and the notebook as a web page. `build_site.py` rebuilds the chart data, the pictures and the notebook page |
| `README.md` | The repository's front page |
| `requirements.txt` | The exact package versions the analysis used |
| `.gitignore` | Keeps `.venv/`, the 100 MB raw download, and an update's zip or patch saved in this folder out of Git |
| `vercel.json`, `.vercelignore` | Tell Vercel to serve the folder as a plain website, and which files to leave out |
| `HOW_TO_APPLY.md` | This guide |

### Step 1. Install the tools

| Tool | Needed for | Check that it's installed |
|---|---|---|
| Python 3.14 | Running the notebook | Windows: `py -3.14 --version` · macOS/Linux: `python3.14 --version` |
| Git | Getting the project and sending changes to GitHub | `git --version` |
| VS Code with the Python and Jupyter extensions, or JupyterLab (step 3 installs it) | Opening the notebook (optional) | |
| Google Chrome or Microsoft Edge | Rebuilding the PDF (optional) | |

> **Use Python 3.14, not the newest 3.15.** The big download button on python.org now gives you 3.15, but `requirements.txt` pins pandas 3.0.5, which has no ready-made build for 3.15. `pip install` would then try to compile pandas and fail. The case study ran on Python 3.13, which no longer has installers. Python 3.14 installs the same package versions and gives identical results (tested). If you already have Python 3.12 or 3.13, those work too.

**Windows.** On <https://www.python.org/downloads/>, click **Download Python install manager** and install it. Then open PowerShell and run:

```powershell
py install 3.14
py -3.14 --version
```

For Git, install it from <https://git-scm.com/downloads> and keep the default options. They include Git Credential Manager, which handles the GitHub sign-in in step 7.

**macOS.** On <https://www.python.org/downloads/macos/>, download the newest **Python 3.14.x** installer and run it. If you use Homebrew, `brew install python@3.14` does the same. For Git, run `git --version`: if it's missing, macOS offers to install it.

**Linux.** Install Python 3.14 with its `venv` module from your distribution's packages, or with `uv python install 3.14`.

### Step 2. Clone the repository

This downloads the whole project, data included (about 32 MB), into a `projects` folder in your home folder. Avoid a OneDrive-synced folder: syncing the Python environment slows everything down.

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

If you cloned it before, `cd` into that folder and run `git pull` instead.

**Run every command from here on inside this repository folder.**

### Step 3. Set up Python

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

### Step 4. Run the notebook (optional)

The notebook already contains all its results, so you can read it without running anything. To run it yourself, pick one way:

* **JupyterLab:** run `jupyter lab`. In the browser tab that opens, open `covid19_case_study.ipynb` and choose **Kernel > Restart Kernel and Run All Cells**.
* **VS Code:** choose **File > Open Folder** and pick the repository folder. Open the notebook, click **Select Kernel** (top right) > **Python Environments** > **.venv**, then click **Run All**.
* **One command, no editor:**

  ```
  jupyter nbconvert --to notebook --execute --inplace covid19_case_study.ipynb
  ```

The first run downloads the OWID data file (about 100 MB) into `data/raw/` and takes 2 to 6 minutes in total, depending on your internet and computer. Always start Jupyter or VS Code from the repository folder: the notebook reads and writes paths such as `data/raw/` relative to it.

### Step 5. Rebuild the report and website (optional)

You only need this after you edit `report/covid19_case_study_report.md` or run the notebook again:

```
python report/build_report.py
python site/build_site.py
```

The first line rebuilds the report's web page, then prints the PDF with Chrome or Edge, which it finds on its own. The second refreshes the website's chart data, pictures and notebook page from the new outputs; run it after the first, because it also redraws the pictures of the report's pages from the PDF. If it says *pdftoppm or the PDF not found*, that's fine: it keeps the pictures already in `site/img/`.

If the first line says *no Chrome/Chromium found*, tell it where your browser is and run it again:

```powershell
# Windows (PowerShell)
$env:CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

```bash
# macOS
export CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

Or open `report/covid19_case_study_report.html` in your browser and use **Print > Save as PDF**.

### Step 6. Preview the website

```
python -m http.server 8000
```

Open <http://localhost:8000> in your browser, and press Ctrl + C in the terminal to stop it. (Opening `index.html` by double-clicking also works, but the browser then blocks the site's fonts. The live site isn't affected.)

### Step 7. Commit and push

**First time using Git on this computer?** Tell it who you are. Use the email address of your GitHub account:

```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Stage everything, check the list, then commit and push:

```
git add -A
git status
git commit -m "Describe what you changed"
git push
```

`git status` should list only the files you changed. It must **not** show `.venv/` or `data/raw/owid-covid-data.csv`: if it does, `.gitignore` is missing or was changed, so run `git reset` and put it back before you commit. The first push from a new computer opens a browser window so you can sign in to GitHub.

### Step 8. Put it online with Vercel

The repository is also the website: `index.html` is its home page, with the key numbers, the three interactive charts, the six findings, the report, the notebook and the data downloads. It needs no Python on the server, because the notebook has already done the computing and the charts run in the visitor's browser. So Vercel serves it like any static site.

It's online at <https://covid19-cases-deaths-vaccination-an.vercel.app>. A Vercel project that is connected to the GitHub repository, as set up below, puts every push to `main` online on its own, so you only need these steps for a new copy of the site.

1. Sign in at <https://vercel.com> with your GitHub account.
2. Click **Add New… > Project**. Find `covid19-cases-deaths-vaccination-analysis` and click **Import**. If it isn't listed, use the link on that page to give Vercel access to the repository.
3. Set **Framework Preset** to **Other**. Leave **Root Directory** as `./`, and leave the build and output settings empty. `vercel.json` in the repository already sets the preset to Other and skips the install step, so Vercel serves the files as they are.
4. Click **Deploy**. After a minute or so, Vercel shows the site's address.

Prefer the command line? In the repository folder, run `npx vercel` and answer its questions, then `npx vercel --prod`. This needs Node.js. `.vercelignore` leaves out `.venv/` and the raw data, which keeps the upload under Vercel's 100 MB limit for command-line deploys.

### Using the results

| To… | Use |
|---|---|
| Share it with anyone | <https://covid19-cases-deaths-vaccination-an.vercel.app>: it works on phones too |
| Present the findings | `report/covid19_case_study_report.pdf`, or `outputs/figures/08_insights_at_a_glance.png` as a one-slide summary |
| Send the report as one file | `report/covid19_case_study_report.html`: every chart is inside it, and it works offline |
| Explore countries yourself | The **Explore** section of the website, or the country explorer on its own: `site/charts/05_country_explorer.html` |
| Reuse the data | `data/clean/*.csv` in Excel, Power BI or any spreadsheet app. `covid_country_summary.csv` has one row per country |
| Quote an exact number | `outputs/tables/*.csv` hold the values behind every chart and table in the report |

### Troubleshooting

| Problem | Fix |
|---|---|
| `git commit` says *no changes added to commit* | The changes aren't staged yet. Run `git add -A` first, then `git commit` and `git push` again. |
| `git apply` says *patch does not apply* | Your files differ from the ones the patch was made for. Run `git pull`, check that `git status` is clean, and try again, or apply it with `--3way` as described above. |
| `py` or `python3.14` is not recognized | Python 3.14 isn't installed yet, or the terminal was opened before you installed it. Close the terminal, open a new one, and repeat step 1. |
| `pip install` fails on pandas (*Could not find a version*, or a long compile error) | The environment uses Python 3.15, or one older than 3.12. Delete the `.venv` folder and repeat step 3 with Python 3.14. If you must stay on 3.15, install the newest versions instead: `pip install pandas numpy scipy statsmodels matplotlib seaborn plotly nbformat nbconvert ipykernel markdown jupyterlab`. Some numbers may then differ slightly from the report. |
| *running scripts is disabled on this system* | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and activate again. |
| `ModuleNotFoundError: No module named 'pandas'` in the notebook | The notebook is using another Python. In VS Code, click **Select Kernel** and pick **.venv**. In JupyterLab, close it, activate `.venv`, and run `jupyter lab` again. |
| `FileNotFoundError` for a file in `data/` | Jupyter was started from another folder. `cd` into the repository folder first, then start it again. |
| The OWID download fails or times out | Open <https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv> in your browser, save the file as `data/raw/owid-covid-data.csv`, and run the notebook again. |
| *no Chrome/Chromium found* | See step 5. |
| *Please tell me who you are* when committing | Run the two `git config` lines at the start of step 7. |
| The push asks for a password, or says authentication failed | GitHub doesn't accept your account password here. Git for Windows signs you in through the browser. Elsewhere, install GitHub CLI from <https://cli.github.com/> and run `gh auth login` once, or create a personal access token on GitHub (**Settings > Developer settings > Personal access tokens**) and paste it as the password. |
| `! [rejected] main -> main (fetch first)` | GitHub has a commit you don't have, such as an edit made on the website. Run `git pull --rebase origin main`, then `git push`. |
| A warning that a file is larger than 50 MB, or an error that it exceeds 100 MB | The raw OWID file got committed because `.gitignore` was missing. Run `git rm --cached data/raw/owid-covid-data.csv`, then `git commit --amend --no-edit`, then push again. |
| `LF will be replaced by CRLF` messages on Windows | Harmless notices about line endings. You can ignore them. |
| Vercel shows *404: NOT_FOUND* | `index.html` must be at the top of the repository. In Vercel, open the project's **Settings > Build and Deployment**, check that **Framework Preset** is **Other** and **Output Directory** is empty, then redeploy. |
| The Vercel build tries to install Python packages and fails | **Framework Preset** must be **Other**. Check that `vercel.json` was pushed with the rest of the files. |
| The charts on the website stay blank, or say they could not load | The site loads its chart library and data from `site/assets/` and `site/data/`. Check with `git status` that both folders were committed and pushed, then reload the page. |
| The website still shows old results | Run `python report/build_report.py` and `python site/build_site.py` (step 5), then commit and push again. |

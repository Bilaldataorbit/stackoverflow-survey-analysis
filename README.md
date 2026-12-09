# Developer Survey 2025: the global picture and where Pakistan stands

A Python analysis of the 2025 developer survey (49,191 respondents), asking one practical question: **how do developers in Pakistan compare with developers in India and the rest of the world?**

The project covers data cleaning, four analysis notebooks and an interactive Streamlit dashboard.

**Live dashboard:** <https://stackoverflow-survey-analysis-lbrpohu5eow25v42kazdqu.streamlit.app/>  
_(the app sleeps after a period without visitors; if you see a "wake up" button, press it and wait a few seconds)_

![Age by group](outputs/figures/02_age_by_group.png)

## Business questions

1. Who are the developers (age, country, education, work status, role, experience)?
2. Which languages, databases, cloud tools and web frameworks do they use, and which languages do they want to use next?
3. How do experience, education and the way people work relate to salary and job satisfaction?
4. How many developers use AI tools, and who uses them more?
5. How much do they trust AI, do they use AI agents, and what worries or frustrates them?

For every question, results are shown for **Pakistan (239 respondents), India (2,547) and the rest of the world (32,651)**. Another 13,754 respondents did not state a country; they are counted in overall results but not in the three-way comparison.

## Key findings

All numbers come from the notebooks. Percentages use only the people who answered each question. Pakistan has few respondents, so the notebooks report 95% confidence intervals.

**Who answered**

- Pakistan has 239 respondents: 0.7% of those who stated a country, rank 31 of 177 countries.
- Pakistan's respondents are younger: 86% are aged 18 to 34, against 47% in the rest of the world.
- They also have less professional experience: median 5 years against 12 in the rest of the world (India: 6).
- Education is similar: 75% hold a Bachelor's degree or higher in Pakistan, 74% in the rest of the world.
- 26% are freelancers or self-employed in Pakistan, against 14% in the rest of the world.

**Technology**

- Most used languages overall: JavaScript (66%), HTML/CSS (62%), SQL (59%).
- Languages wanted by many more people than currently use them: Rust (+19 percentage points), Go (+11), Zig (+7).
- Pakistan uses more Dart (15% vs 6%), JavaScript, HTML/CSS, MySQL (64% vs 40%), MongoDB (49% vs 23%), Firebase (44% vs 12%) and Express (41% vs 19%).
- Pakistan uses less Bash/Shell (19% vs 50%), PowerShell and Docker (51% vs 73%).
- Mobile developers are 12% of Pakistani respondents against 3% in the rest of the world, which fits the Dart and Firebase result.

![Languages: Pakistan vs the rest of the world](outputs/figures/02_languages_pakistan_vs_world.png)

**Salary and satisfaction** (salary in US dollars per year, answers between 1,000 and 1,000,000)

- Median salary: Pakistan $8,428 (114 answers), India $17,436, rest of the world $81,210. Dollar amounts are not adjusted for living costs.
- Salary rises with experience in all three groups, but Pakistan's median sits below the other groups at every experience level measured.
- In the rest of the world, a Master's degree does not mean a higher median salary than a Bachelor's degree.
- Job satisfaction (share rating 8 to 10 out of 10): Pakistan 46%, India 46%, rest of the world 51%. Pakistan's interval (38% to 53%) contains the world value, so no real difference can be claimed.
- Salary and satisfaction are only weakly linked inside each group (Spearman rho about 0.1).

![Salary distribution by group](outputs/figures/03_salary_distribution.png)

![Median salary by experience](outputs/figures/03_salary_by_experience.png)

**AI**

| Measure | Pakistan | India | Rest of world |
|---|---|---|---|
| Use AI tools daily | 72% | 60% | 46% |
| Use AI agents at work | 53% | 47% | 30% |
| Trust AI output accuracy | 60% | 57% | 31% |
| Distrust AI output accuracy | 17% | 17% | 48% |
| Say AI changed their development work | 80% | 73% | 50% |
| See AI as a threat to their job | 22% | 22% | 14% |

- For these measures Pakistan's 95% interval does not contain the rest-of-world value, so the differences are likely real. This is a rule of thumb, not a formal hypothesis test.
- The most common frustration in the rest of the world is AI that is "almost right, but not quite" (67%). In Pakistan the top frustration is that debugging AI-generated code takes longer (55%).
- 41% of Pakistani respondents say they have become less confident in their own problem-solving, against 19% in the rest of the world.
- Pakistan's respondents are younger, less experienced and more often freelancers, so part of the gap may come from who answered rather than from Pakistan itself.

![What developers think about AI](outputs/figures/04_ai_opinion.png)

## Method

1. **Read only the needed columns.** 37 of the 172 survey columns are read.
2. **Clean** (notebook 01): trim text, turn "Prefer not to say" into missing, cap impossible values (for example years of experience above 60), flag inconsistent experience answers, and recode AI answers into scales. Every change is logged in `docs/cleaning_log.md`.
3. **Skipped questions are not zero.** Many questions were shown to only some respondents. Missing values are never filled in, and each result divides by the people who answered that question.
4. **Multi-choice questions** (languages, databases, frustrations) are reshaped to one row per respondent and item. The share is different respondents choosing the item divided by respondents who answered.
5. **Salary** uses the survey's own USD conversion (`ConvertedCompYearly`). Values below 1,000 and above 1,000,000 are removed. This moves Pakistan's median from $6,321 (135 answers) to $8,428 (114 answers); both are reported.
6. **Uncertainty.** Shares have 95% Wilson confidence intervals; medians have 95% bootstrap intervals (1,000 resamples); groups with fewer than 15 answers are hidden. Relationships use Spearman rank correlation.

## Limitations

- **Small Pakistan sample.** About 110 to 240 Pakistani respondents per question, fewer in subgroups. Intervals are wide.
- **Self-selected survey.** The respondents are not a random sample of developers.
- **Self-reported answers.** Salary, AI use and opinions are what people said. The survey does not measure whether AI made anyone faster or better.
- **Dollars, not purchasing power.** Salaries are not adjusted for living costs.
- **Associations, not causes.** Country, role, seniority and company overlap with every comparison.

## Project structure

```
stackoverflow-survey-analysis/
├── app/streamlit_app.py        # dashboard, reads only outputs/tables
├── data/raw/                   # not in the repository (see "Data")
├── data/processed/             # not in the repository, made by notebook 01
├── docs/cleaning_log.md        # every cleaning step and rows affected
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_demographics_technology.ipynb
│   ├── 03_salary_satisfaction.ipynb
│   └── 04_ai_adoption_trust.ipynb
├── outputs/figures/            # charts
├── outputs/tables/             # aggregated result tables
├── requirements.txt
└── README.md
```

## How to run

```powershell
git clone https://github.com/Bilaldataorbit/stackoverflow-survey-analysis.git
cd stackoverflow-survey-analysis
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

To see the dashboard (needs only the tables already in the repository):

```powershell
streamlit run app\streamlit_app.py
```

To re-run the analysis, download the data (below), then run the notebooks in order from 01 to 04.

## Data

- **Source:** 2025 Annual Developer Survey, published by Stack Overflow, from the survey archive at <https://github.com/StackExchange/Survey> (`packages/archive/2025`). Survey site: <https://survey.stackoverflow.co/>.
- **Licence:** Open Database License (ODbL) 1.0, <https://opendatacommons.org/licenses/odbl/1-0/>. Contains information from the Stack Overflow Annual Developer Survey 2025, made available under the ODbL.
- **What is in this repository:** only aggregated tables and charts made by the author. The raw file and the cleaned respondent-level files are **not** published.
- To re-run: download the survey results and place them as `data/raw/results.csv` and `data/raw/schema.csv`.
- This is an independent analysis. It is not affiliated with or endorsed by Stack Overflow.

## Tools

Python, pandas, NumPy, matplotlib, Plotly, Streamlit, Jupyter.

## Author

Bilal Raza, aspiring data analyst. GitHub: [Bilaldataorbit](https://github.com/Bilaldataorbit)

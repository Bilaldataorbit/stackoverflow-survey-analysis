"""Developer Survey 2025 - the global picture and where Pakistan stands.

A Streamlit dashboard that reads ONLY the aggregated tables in outputs/tables.
No respondent-level data is stored in this repository or used by the app.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

TABLES = Path(__file__).resolve().parent.parent / "outputs" / "tables"
GROUPS = ["Pakistan", "India", "Rest of world"]
COLORS = {"Pakistan": "#1B7F4B", "India": "#E08A1E", "Rest of world": "#4C72B0"}

st.set_page_config(page_title="Developer Survey 2025: Pakistan", page_icon="📊", layout="wide")


@st.cache_data
def load(name):
    return pd.read_csv(TABLES / name)


# ---------- chart helpers ----------
def grouped_bar(df, cat_col, xlabel, height=420):
    """Horizontal grouped bars. df has one column per group."""
    long = df.melt(id_vars=cat_col, value_vars=[g for g in sel if g in df.columns], var_name="Group", value_name="value")
    fig = px.bar(long, x="value", y=cat_col, color="Group", orientation="h", barmode="group",
                 color_discrete_map=COLORS, category_orders={"Group": GROUPS})
    fig.update_yaxes(autorange="reversed", title=None)
    fig.update_xaxes(title=xlabel)
    fig.update_layout(height=height, legend_title=None, margin=dict(l=0, r=10, t=10, b=0))
    return fig


def dot_plot(df, cat_col, val, lo, hi, xlabel, log=False, height=None):
    """Dots with 95% interval lines. df is long: group, <cat_col>, value, low, high."""
    cats = list(dict.fromkeys(df[cat_col].tolist()))
    pos = {c: i for i, c in enumerate(cats)}
    offsets = dict(zip(GROUPS, [-0.22, 0.0, 0.22]))
    fig = go.Figure()
    for g in sel:
        sub = df[(df["group"] == g) & df[val].notna()]
        if sub.empty:
            continue
        fig.add_trace(go.Scatter(
            x=sub[val], y=[pos[c] + offsets[g] for c in sub[cat_col]], mode="markers", name=g,
            marker=dict(color=COLORS[g], size=9),
            error_x=dict(type="data", symmetric=False, array=(sub[hi] - sub[val]).tolist(),
                         arrayminus=(sub[val] - sub[lo]).tolist(), color=COLORS[g], thickness=1.5),
            text=[f"{c}<br>n = {int(n)}" for c, n in zip(sub[cat_col], sub["n"])],
            hovertemplate="%{text}<br>%{x:,.1f}<extra>" + g + "</extra>"))
    fig.update_yaxes(tickvals=list(pos.values()), ticktext=cats, autorange="reversed")
    fig.update_xaxes(title=xlabel, type="log" if log else "linear")
    fig.update_layout(height=height or max(320, 70 * len(cats) + 120), margin=dict(l=0, r=10, t=10, b=0), legend_title=None)
    return fig


def show(fig):
    st.plotly_chart(fig, width="stretch")


def note(text):
    st.caption(text)


# ---------- sidebar ----------
st.sidebar.header("Settings")
sel = st.sidebar.multiselect("Groups to compare", GROUPS, default=GROUPS)
if not sel:
    st.sidebar.warning("Pick at least one group. Showing all three.")
    sel = GROUPS
st.sidebar.markdown(
    "**How to read the charts**\n\n"
    "- Every percentage uses only the people who answered that question.\n"
    "- Lines on dots are 95% confidence intervals. Pakistan has few respondents, so its lines are long.\n"
    "- Groups with fewer than 15 answers are hidden.\n"
    "- These are associations in a self-selected survey, not causes."
)

# ---------- header ----------
st.title("Developer Survey 2025: the global picture and where Pakistan stands")
st.markdown("Pakistan, India and the rest of the world compared in the 2025 developer survey. "
            "Use the tabs to move between who answered, technology, salary and AI.")

gc = load("group_counts.csv").set_index("group")["respondents"]
total = int(gc.sum())
stated = int(gc[GROUPS].sum())
pk_n = int(gc["Pakistan"])

age = load("02_age_by_group.csv")
age_young = age[age["Age"].isin(["18-24 years old", "25-34 years old"])][GROUPS].sum()
emp = load("02_employment_by_group.csv").set_index("employment")
sal = load("03_salary_overall_by_group.csv").set_index("group")
use = load("04_ai_use_frequency.csv").set_index("use_label")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Respondents", f"{total:,}", help="All people in the survey file, including 13,754 who did not state a country.")
c2.metric("From Pakistan", f"{pk_n}")
c2.caption(f"{100 * pk_n / stated:.1f}% of those who stated a country")
c3.metric("Median salary, Pakistan", f"${sal.loc['Pakistan', 'median']:,.0f}")
c3.caption(f"{sal.loc['Pakistan', 'pct_of_rest_of_world']:.0f}% of the rest of the world's median")
c4.metric("Use AI daily, Pakistan", f"{use.loc['Daily', 'Pakistan']:.0f}%")
c4.caption(f"rest of the world: {use.loc['Daily', 'Rest of world']:.0f}%")

tab1, tab2, tab3, tab4 = st.tabs(["1. Who answered", "2. Technology", "3. Salary and satisfaction", "4. AI"])

# ================= TAB 1 =================
with tab1:
    st.subheader("Age")
    a = age.copy()
    a["Age"] = a["Age"].str.replace(" years old", "", regex=False).str.replace(" years or older", "+", regex=False)
    show(grouped_bar(a, "Age", "Share of the group (%)", 380))
    note(f"{age_young['Pakistan']:.0f}% of Pakistani respondents are aged 18 to 34, against {age_young['Rest of world']:.0f}% in the rest of the world.")

    left, right = st.columns(2)
    with left:
        st.subheader("Education")
        show(grouped_bar(load("02_education_by_group.csv"), "education", "Share of the group (%)", 420))
    with right:
        st.subheader("Work status")
        show(grouped_bar(load("02_employment_by_group.csv"), "employment", "Share of the group (%)", 420))

    st.subheader("Experience")
    exp = load("02_experience_by_group.csv")
    exp = exp[exp["group"].isin(sel)].rename(columns={"answers": "answers (n)", "p25": "25th percentile", "median": "median", "p75": "75th percentile"})
    st.dataframe(exp, hide_index=True, width="stretch")
    note("Median years of professional work: the middle person. The 25th and 75th percentiles show the spread.")

    st.subheader("Developer roles")
    roles = load("02_top_roles.csv").sort_values("All respondents", ascending=False)
    top_n = st.slider("Number of roles", 5, 15, 8, key="roles_n")
    show(grouped_bar(roles.head(top_n), "role", "Share of the group (%)", 90 + 55 * top_n))

# ================= TAB 2 =================
with tab2:
    kind = st.radio("What to look at", ["Languages", "Databases", "Cloud platforms and tools", "Web frameworks"], horizontal=True)
    files = {
        "Languages": ("02_language_share_by_group.csv", "language", "02_languages_pakistan_vs_world.csv"),
        "Databases": ("02_databases_share_by_group.csv", "database", "02_databases_share_by_group.csv"),
        "Cloud platforms and tools": ("02_cloud_share_by_group.csv", "platform", "02_cloud_share_by_group.csv"),
        "Web frameworks": ("02_web_share_by_group.csv", "webframe", "02_web_share_by_group.csv"),
    }
    share_file, label, diff_file = files[kind]
    d = load(share_file).sort_values("All", ascending=False)
    top_n = st.slider("Number of items", 5, 20, 10, key="tech_n")
    st.subheader(f"Most used: share of respondents who used each item")
    show(grouped_bar(d.head(top_n), label, "Share of the group (%)", 90 + 58 * top_n))

    st.subheader("Where Pakistan differs from the rest of the world")
    dd = load(diff_file)
    if kind == "Languages":
        note("Languages used by at least 10% of Pakistani respondents.")
    diff = dd[dd["pk_differs_from_world"] == True].sort_values("pk_minus_world_pp")
    if diff.empty:
        st.info("No item differs clearly.")
    else:
        fig = go.Figure(go.Bar(x=diff["pk_minus_world_pp"], y=diff[label], orientation="h",
                               marker_color=["#1B7F4B" if v > 0 else "#B5483A" for v in diff["pk_minus_world_pp"]]))
        fig.update_xaxes(title="Pakistan share minus rest-of-world share (percentage points)")
        fig.update_layout(height=90 + 45 * len(diff), margin=dict(l=0, r=10, t=10, b=0))
        show(fig)
    note("Shown only when Pakistan's 95% interval does not contain the rest-of-world value. This is a rule of thumb, not a formal hypothesis test.")
    with st.expander("Full table with intervals"):
        st.dataframe(dd.rename(columns={"pk_low": "Pakistan 95% low", "pk_high": "Pakistan 95% high",
                                         "pk_differs_from_world": "interval excludes world", "pk_minus_world_pp": "difference (pp)"}),
                     hide_index=True, width="stretch")

    if kind == "Languages":
        st.subheader("Languages people want to use next")
        uw = load("02_languages_used_vs_wanted.csv").sort_values("gap (want - used)", ascending=False).head(8)
        fig = px.bar(uw, x="gap (want - used)", y="language", orientation="h", color_discrete_sequence=["#4C72B0"])
        fig.update_yaxes(autorange="reversed", title=None)
        fig.update_xaxes(title="Want share minus used share (percentage points)")
        fig.update_layout(height=420, margin=dict(l=0, r=10, t=10, b=0))
        show(fig)
        note("Only languages that more people want than use are shown. Established languages look lower on 'want' only because people name fewer languages they want than they have used; that is not a decline.")

# ================= TAB 3 =================
with tab3:
    st.subheader("Median yearly salary (USD)")
    sg = sal.reset_index()
    sg = sg[sg["group"].isin(sel)]
    fig = go.Figure(go.Bar(x=[f"{g}<br>${v:,.0f} (n = {n:,})" for g, v, n in zip(sg["group"], sg["median"], sg["n"])], y=sg["median"], marker_color=[COLORS[g] for g in sg["group"]],
                           error_y=dict(type="data", symmetric=False, array=(sg["high"] - sg["median"]).tolist(),
                                        arrayminus=(sg["median"] - sg["low"]).tolist()),))
    fig.update_yaxes(title="Median salary, USD per year")
    fig.update_layout(height=420, margin=dict(l=0, r=10, t=30, b=0))
    show(fig)
    note("Salary answers between 1,000 and 1,000,000 USD per year. Dollar amounts are not adjusted for living costs. Lines are 95% bootstrap intervals.")

    with st.expander("Why Pakistan's median is $8,428 and not $6,321"):
        st.dataframe(load("03_salary_rule_effect.csv"), hide_index=True, width="stretch")
        st.write("Values below 1,000 USD per year (often monthly pay or typing mistakes) and above 1,000,000 were removed. This moved Pakistan's median from about $6.3k to $8.4k, so both numbers are shown.")

    st.subheader("Salary by experience, education, work arrangement, role")
    split = st.selectbox("Split salary by", ["Years of experience", "Education", "Work arrangement", "Management role", "Role"])
    split_files = {"Years of experience": "03_salary_by_experience.csv", "Education": "03_salary_by_education.csv",
                   "Work arrangement": "03_salary_by_workplace.csv", "Management role": "03_salary_by_icpm.csv", "Role": "03_salary_by_role.csv"}
    s = load(split_files[split])
    if split == "Role":
        keep = s[(s["group"] == "Rest of world")].sort_values("median", ascending=False)["category"].tolist()
        s = s[s["category"].isin(keep)]
        s["category"] = pd.Categorical(s["category"], keep, ordered=True)
        s = s.sort_values("category")
        s["category"] = s["category"].astype(str)
    show(dot_plot(s[s["group"].isin(sel)], "category", "median", "low", "high", "Median salary, USD per year (log scale)", log=True))
    note("Log scale: equal distances mean equal ratios. Groups with fewer than 15 salary answers are hidden. Differences are associations; country, role and seniority overlap.")
    with st.expander("Number of answers behind each point"):
        st.dataframe(s.pivot(index="category", columns="group", values="n").reindex(columns=GROUPS).reindex(list(dict.fromkeys(s["category"]))),
                     width="stretch")

    st.markdown("**Pakistan's median as a share of the others, by experience**")
    st.dataframe(load("03_pakistan_salary_ratio_by_experience.csv").rename(columns={"category": "Experience"}), hide_index=True, width="stretch")

    st.subheader("Job satisfaction")
    js = load("03_jobsat_by_group.csv")
    js = js[js["group"].isin(sel)]
    c1, c2 = st.columns([1, 2])
    with c1:
        st.dataframe(js.rename(columns={"share satisfied (8-10), %": "satisfied (8-10), %"})[["group", "n", "average rating (0-10)", "satisfied (8-10), %", "ci_low", "ci_high"]],
                     hide_index=True, width="stretch")
        note("Satisfied = rating of 8 to 10 out of 10.")
    with c2:
        jd = load("03_jobsat_distribution.csv").rename(columns={"JobSat": "rating"})
        jd["rating"] = jd["rating"].astype(int).astype(str)
        show(grouped_bar(jd, "rating", "Share of the group (%)", 480))
    jsplit = st.selectbox("Satisfaction by", ["Work arrangement", "Management role", "Years of experience"])
    jfile = {"Work arrangement": "03_jobsat_by_workplace.csv", "Management role": "03_jobsat_by_icpm.csv", "Years of experience": "03_jobsat_by_experience.csv"}[jsplit]
    j = load(jfile)
    j = j[j["group"].isin(sel)].rename(columns={"share_satisfied": "share"})
    show(dot_plot(j, "category", "share", "low", "high", "Share satisfied, rating 8-10 (%)"))
    note("Pakistan's overall satisfaction is lower than the rest of the world's, but its interval is wide and contains the world value, so we cannot say the groups really differ. Salary and satisfaction are only weakly linked inside each group.")

# ================= TAB 4 =================
with tab4:
    st.caption("These are opinions and self-reported habits. The survey does not measure whether AI really made people faster or better.")
    st.subheader("How developers see AI tools")
    op = load("04_ai_opinion_by_group.csv")
    op = op[op["group"].isin(sel)]
    show(dot_plot(op, "measure", "share", "low", "high", "Share of those who answered (%)", height=480))

    left, right = st.columns(2)
    with left:
        st.subheader("How often they use AI tools")
        show(grouped_bar(load("04_ai_use_frequency.csv"), "use_label", "Share of the group (%)", 380))
    with right:
        st.subheader("Use of AI agents at work")
        show(grouped_bar(load("04_ai_agents_distribution.csv"), "agent_label", "Share of the group (%)", 380))
    note("An AI agent carries out a task with several steps on its own, not just chat or autocomplete.")

    st.subheader("Look deeper")
    seg = st.selectbox("Choose a view", ["Daily AI use by age", "Daily AI use by experience", "Daily AI use by work status",
                                          "Job-threat worry by age", "Job-threat worry by experience",
                                          "Trust in AI output: daily users vs others", "Distrust of AI output: daily users vs others"])
    seg_files = {"Daily AI use by age": "04_ai_daily_by_age.csv", "Daily AI use by experience": "04_ai_daily_by_experience.csv",
                 "Daily AI use by work status": "04_ai_daily_by_employment.csv",
                 "Job-threat worry by age": "04_ai_threat_by_age.csv", "Job-threat worry by experience": "04_ai_threat_by_experience.csv",
                 "Trust in AI output: daily users vs others": "04_ai_trust_by_daily_use.csv",
                 "Distrust of AI output: daily users vs others": "04_ai_distrust_by_daily_use.csv"}
    sd = load(seg_files[seg])
    sd = sd[sd["group"].isin(sel)]
    show(dot_plot(sd, "category", "share", "low", "high", "Share (%)"))
    note("Groups with fewer than 15 answers are hidden. Daily users trusting AI more is an association: we cannot tell whether use builds trust or trusting people use more.")

    st.subheader("Frustrations and when people still ask a human")
    which = st.radio("Question", ["Biggest frustrations with AI tools", "Situations where people still ask a human"], horizontal=True)
    f = load("04_ai_frustrations.csv" if which.startswith("Biggest") else "04_ai_human_help.csv")
    skip = {"Other (write in):", "Other (please specify):", "I don’t use AI tools regularly", "I haven’t encountered any problems"}
    f = f[~f["item"].isin(skip)]
    order = f[f["group"] == "Rest of world"].sort_values("share", ascending=False)["item"].head(7).tolist()
    f = f[f["item"].isin(order)].rename(columns={"item": "category"})
    f["category"] = pd.Categorical(f["category"], order, ordered=True)
    f = f.sort_values("category")
    f["category"] = f["category"].astype(str)
    show(dot_plot(f[f["group"].isin(sel)], "category", "share", "low", "high", "Share of those who answered (%)", height=480))

st.divider()
st.caption(
    "Data: Annual Developer Survey 2025 (published by Stack Overflow), licensed under the Open Database License (ODbL) 1.0. "
    "This dashboard shows only aggregated results made by the author; no respondent-level data is included. "
    "It is an independent analysis and is not affiliated with or endorsed by Stack Overflow. "
    "Limitations: self-selected sample, few Pakistani respondents (239), answers are self-reported, results are associations and not causes."
)

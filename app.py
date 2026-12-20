# import pandas as pd
# import streamlit as st
# from google import genai
# from google.genai import types
# from sklearn.linear_model import LogisticRegression
# from sklearn.metrics import accuracy_score, recall_score
# from sklearn.model_selection import train_test_split
# from sklearn.pipeline import make_pipeline
# from sklearn.preprocessing import StandardScaler

# MODEL = "gemini-3.5-flash-lite"  

# st.set_page_config(page_title="HR Analytics Chatbot", page_icon="📊")
# st.title("📊 HR Analytics Chatbot")


# @st.cache_data
# def analyse():
#     df = pd.read_csv("hr_data.csv")
#     y = (df["Attrition"] == "Yes").astype(int)

#     # Summary figures, calculated by pandas (not guessed by the AI)
#     facts = [f"Employees: {len(df)}", f"Overall attrition: {y.mean():.1%}"]
#     for col in ["Department", "JobRole", "OverTime", "Gender", "MaritalStatus"]:
#         rates = y.groupby(df[col]).mean().mul(100).round(1)
#         facts.append(f"Attrition % by {col}: {rates.to_dict()}")
#     for col in ["Age", "MonthlyIncome", "YearsAtCompany", "JobSatisfaction"]:
#         means = df[col].groupby(df["Attrition"]).mean().round(2)
#         facts.append(f"Average {col} by attrition: {means.to_dict()}")

#     # The model you train yourself: predicts attrition
#     X = pd.get_dummies(df.drop(columns=["Attrition", "EmployeeNumber"],
#                                errors="ignore"), drop_first=True)
#     X_train, X_test, y_train, y_test = train_test_split(
#         X, y, test_size=0.2, stratify=y, random_state=42)
#     model = make_pipeline(
#         StandardScaler(),
#         LogisticRegression(max_iter=2000, class_weight="balanced"))
#     model.fit(X_train, y_train)
#     pred = model.predict(X_test)
#     accuracy = accuracy_score(y_test, pred)
#     recall = recall_score(y_test, pred)

#     weights = pd.Series(model[-1].coef_[0], index=X.columns)
#     top = weights.sort_values(key=abs, ascending=False).head(8).round(2)
#     facts.append(f"Logistic regression test accuracy {accuracy:.1%}, "
#                  f"recall {recall:.1%}")
#     facts.append(f"Strongest factors (positive = more likely to leave, "
#                  f"association only): {top.to_dict()}")
#     return "\n".join(facts), accuracy, recall


# facts, accuracy, recall = analyse()
# st.sidebar.metric("Model accuracy", f"{accuracy:.1%}")
# st.sidebar.metric("Leavers correctly found (recall)", f"{recall:.1%}")

# instructions = f"""You are a helpful AI assistant with expertise in HR Analytics.
# Answer any question, on any topic, clearly and helpfully, using your general
# knowledge. Use the dataset summary below only when the question is about
# this dataset, its employees or the model. Don't mention IBM or the dataset
# otherwise. If a dataset figure isn't listed below, say so and don't invent it.
# If you're unsure or a question needs live information, say so.

# {facts}"""

# if "chat" not in st.session_state:
#     st.session_state.client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
#     st.session_state.chat = st.session_state.client.chats.create(
#         model=MODEL,
#         config=types.GenerateContentConfig(system_instruction=instructions))
#     st.session_state.history = []

# for role, text in st.session_state.history:
#     st.chat_message(role).write(text)

# if question := st.chat_input("Ask an HR question"):
#     st.chat_message("user").write(question)
#     try:
#         answer = st.session_state.chat.send_message(question).text
#         st.session_state.history += [("user", question), ("assistant", answer)]
#         st.chat_message("assistant").write(answer)
#     except Exception as e:
#         st.error(f"Could not get an answer: {e}")

# import csv
# import re
# import docx
# import pandas as pd
# import streamlit as st
# from google import genai
# from google.genai import types

# MODEL = "gemini-3.5-flash-lite"

# st.set_page_config(page_title="Performance Review Assistant", page_icon="🏦",
#                    layout="wide")
# st.markdown("""<style>
# .stApp {background:#f3f6f9; color:#10243f}
# .banner {background:#10243f; color:#fff; border-radius:20px; padding:26px 32px;
#   display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px;
#   margin-bottom:14px}
# .banner h2 {color:#fff; margin:0; padding:0}
# .tag {background:#e0f3f0; color:#0d766e; border-radius:20px; padding:6px 14px;
#   font-weight:700; height:fit-content}
# [data-testid="stMetric"] {background:#fff; border:1px solid #e1e8ef;
#   border-radius:14px; padding:14px}
# .stButton button {border-radius:22px; border:1px solid #cfdbe6;
#   background:#fff; color:#10243f; width:100%}
# .stButton button:hover {border-color:#0d766e; color:#0d766e}
# [data-testid="stChatMessage"] {background:#fff; border-radius:16px}
# </style>
# <div class="banner"><div><h2>🏦 Performance Review Assistant</h2>
# Aarohan Commercial Bank Ltd. · HR Analytics Capstone · Group 05</div>
# <div class="tag">Working prototype · FY2025-26</div></div>""",
#             unsafe_allow_html=True)


# @st.cache_data
# def load_report():
#     """Real figures: the dashboard CSV and the Word report."""
#     with open("Aarohan_data.csv", encoding="cp1252") as f:
#         rows = [[c for c in r if c] for r in csv.reader(f) if any(r)]

#     def after(first):
#         return next(i for i, r in enumerate(rows) if r[0] == first)

#     cards = []
#     for label in ["Employees in sample", "Self-assessment completion"]:
#         i = after(label)
#         cards += list(zip(rows[i], rows[i + 1]))
#     i = after("Evidence band")
#     bands = pd.DataFrame(rows[i + 1:i + 5], columns=rows[i])
#     i = after("Department")
#     depts = pd.DataFrame(rows[i + 1:i + 9], columns=rows[i])

#     d = docx.Document("hra.docx")
#     tables = []
#     for t in d.tables:
#         raw = pd.DataFrame([[c.text for c in r.cells] for r in t.rows])
#         table = raw.iloc[1:].fillna("")
#         table.columns = [f"{h} " + " " * n for n, h in
#                          enumerate(raw.iloc[0].fillna(""))]
#         tables.append(table)
#     text = "\n".join(p.text for p in d.paragraphs if p.text.strip())
#     text += "\n" + "\n".join(t.to_csv(index=False) for t in tables)
#     text += "\n" + "\n".join(" | ".join(r) for r in rows)
#     return cards, bands, depts, tables, text


# @st.cache_data
# def load():
#     emp = pd.read_csv("employees.csv", encoding="utf-8-sig")
#     kpi = pd.read_csv("kpi_data.csv", encoding="utf-8-sig")
#     policy = pd.read_csv("policy.csv", encoding="utf-8-sig").fillna("")
#     for t in (emp, kpi):
#         for c in t.columns:
#             if c.endswith("(%)") and c != "Weight (%)":
#                 t[c] = (t[c] * 100).round(1)
#     kpi["Weighted Contribution"] = (kpi["Weighted Contribution"] * 100).round(1)
#     return emp, kpi, policy


# cards, bands, depts, tables, report = load_report()
# emp, kpi, policy = load()

# for half in (cards[:4], cards[4:]):
#     for col, (label, value) in zip(st.columns(4), half):
#         col.metric(label, value)


# @st.dialog("Data table", width="large")
# def show(title, table):
#     st.subheader(title)
#     st.dataframe(table, hide_index=True, width="stretch")


# panels = {
#     "Departments": depts,
#     "All employees": emp,
#     "All KPI records": kpi,
#     "Appraisal policy": policy,
#     "Achievement bands": bands,
#     "KRA and KPI library": tables[0],
#     "Evidence by department": tables[2],
#     "Strongest KPIs": tables[3],
#     "Weakest KPIs": tables[4],
#     "Data limitations": tables[5],
# }
# st.markdown("#### Explore the data")
# for n, (col, name) in enumerate(zip(st.columns(5) + st.columns(5), panels)):
#     if col.button(name, key=f"panel{n}"):
#         show(name, panels[name])

# KPI_COLS = ["KRA", "KPI", "Direction", "Weight (%)", "Unit", "Target",
#             "Actual", "Achievement (%)", "Weighted Contribution",
#             "Evidence Source", "Evidence Ref", "Validation Status"]

# with st.sidebar:
#     st.header("Employee review")
#     names = dict(zip(emp["Employee ID"], emp["Employee Name"]))
#     chosen = st.selectbox("Employee", names,
#                           format_func=lambda i: f"{i} · {names[i]}")
#     person = emp[emp["Employee ID"] == chosen].iloc[0]
#     st.write(f"{person['Designation']}, {person['Department']}")
#     st.metric("Weighted KPI achievement",
#               f"{person['Weighted KPI Achievement (%)']}%")
#     st.metric("Goal completion", f"{person['Goal Completion (%)']}%")
#     if st.button("Show KPIs and evidence"):
#         show(f"{chosen} · {names[chosen]}",
#              kpi[kpi["Employee ID"] == chosen][KPI_COLS])
#     draft = st.button("Draft feedback")
#     ask_qs = st.button("Manager review questions")


# def context(question):
#     """Attach only the records the question is about."""
#     q = question.upper()
#     ids = set(re.findall(r"ACB\d{3}", q))
#     ids |= set(emp[emp["Employee Name"].str.upper().apply(
#         lambda n: n in q)]["Employee ID"])
#     parts = []
#     if ids:
#         parts.append(emp[emp["Employee ID"].isin(ids)].to_csv(index=False))
#         parts.append(kpi[kpi["Employee ID"].isin(ids)].to_csv(index=False))
#     for d in emp["Department"].unique():
#         if re.search(rf"\b{d.upper()}\b", q):
#             cols = ["Employee ID", "Employee Name",
#                     "Weighted KPI Achievement (%)", "Goal Completion (%)",
#                     "KPI Needing Discussion"]
#             parts.append(emp[emp["Department"] == d][cols].to_csv(index=False))
#             summary = kpi[kpi["Department"] == d].groupby(["KPI", "Unit"])[
#                 ["Target", "Actual", "Achievement (%)"]].mean().round(2)
#             parts.append(f"{d} KPI averages:\n{summary.to_csv()}")
#     if any(w in q for w in ["MISSING", "PENDING", "EVIDENCE", "FEEDBACK"]):
#         bad = kpi[kpi["Validation Status"] != "Verified"]
#         parts.append("Unverified evidence:\n" + bad[
#             ["Employee ID", "KPI", "Validation Status"]].to_csv(index=False))
#         for col in ["Manager Feedback Submitted", "Self-Assessment Submitted"]:
#             who = emp[emp[col] == "No"]["Employee ID"]
#             parts.append(f"{col} = No ({len(who)}): {', '.join(who)}")
#     return "\n\n".join(parts) or "No specific records requested."


# RULES = """You are a performance review assistant and also answer general
# questions. For company figures use only the DATA supplied; never invent
# numbers or evidence. Cite evidence_ref when discussing an employee and flag
# unverified evidence. All records are synthetic. Percentages are already
# scaled to 100. Feedback must be developmental, and a draft for the
# manager to check. Do not decide ratings, pay or promotion."""

# with open("guide.csv", encoding="utf-8-sig") as f:
#     guide = f.read()

# if "client" not in st.session_state:
#     st.session_state.client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
#     st.session_state.chat = st.session_state.client.chats.create(
#         model=MODEL,
#         config=types.GenerateContentConfig(system_instruction=f"{RULES}\n\nREPORT:\n{report}\n\nPOLICY:\n{policy.to_csv(index=False)}"
#                                f"\n\nDISCUSSION GUIDE:\n{guide}"))
#     st.session_state.history = []

# st.markdown("#### Ask about performance")
# suggestions = [
#     "What is the difference between a KRA and a KPI?",
#     "How is target achievement calculated?",
#     "What do the evidence bands mean?",
#     "What should a manager discuss in a performance review?",
#     "What human controls apply to AI feedback?",
# ]
# picked = None
# box = st.container(height=480, border=True)
# with box:
#     st.chat_message("assistant").write(
#         "Hello! Ask me about departments, KPIs, evidence or an employee ID.")
#     st.caption("New here? Try one of these HR questions:")
#     for n, text in enumerate(suggestions):
#         if st.button(text, key=f"ask{n}"):
#             picked = text
#     for role, message in st.session_state.history:
#         st.chat_message(role).write(message)

# question = st.chat_input("e.g. Draft feedback for ACB001") or picked
# if draft:
#     question = f"Draft developmental feedback for {chosen}"
# if ask_qs:
#     question = f"Write 5 manager review questions for {chosen}"

# if question:
#     with box:
#         st.chat_message("user").write(question)
#         try:
#             with st.spinner("Thinking..."):
#                 answer = st.session_state.chat.send_message(
#                     f"RECORDS:\n{context(question)}\n\n"
#                     f"QUESTION: {question}").text
#             st.session_state.history += [("user", question),
#                                          ("assistant", answer)]
#             st.chat_message("assistant").write(answer)
#         except Exception as e:
#             st.error(f"Could not get an answer: {e}")



import csv
import html
import re
import docx
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"

st.set_page_config(page_title="Performance Review Assistant", page_icon="🏦",
                   layout="wide")
st.markdown("""<style>
.stApp {background:linear-gradient(180deg,#f1ecfb 0%,#eef6f3 100%); color:#1b1340}
.banner {background:linear-gradient(120deg,#2e1065 0%,#6d28d9 45%,#0f9d6e 100%);
  color:#fff; border-radius:24px; padding:28px 34px; display:flex;
  justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px;
  margin-bottom:18px; box-shadow:0 10px 28px rgba(76,29,149,.28)}
.banner h2 {color:#fff; margin:0; padding:0}
.banner .sub {color:#e4dcff; margin-top:4px}
.pill {display:inline-block; background:rgba(255,255,255,.18); color:#fff;
  border-radius:20px; padding:6px 14px; font-weight:600; font-size:.85rem;
  margin-left:8px}
[data-testid="stMetric"] {background:#fff; border-radius:18px; padding:16px 18px;
  border-left:6px solid #7c3aed; box-shadow:0 4px 14px rgba(76,29,149,.10)}
[data-testid="stMetricValue"] {color:#4c1d95}
[class*="st-key-card_"] {background:#fff !important; border-radius:20px;
  border:1px solid #e6defa; box-shadow:0 4px 16px rgba(76,29,149,.10);
  overflow:hidden}
[data-testid="stVegaLiteChart"], .stVegaLiteChart {max-width:100%; overflow:hidden}
.stButton button {border-radius:22px; border:1px solid #d9ccf7; background:#fff;
  color:#4c1d95; width:100%; font-weight:600}
.stButton button:hover {border-color:#0f9d6e; color:#0f9d6e; background:#f3fbf8}
[data-testid="stChatMessage"] {background:#faf8ff; border-radius:16px}
.tablewrap {max-height:60vh; overflow:auto; border-radius:16px;
  border:1px solid #e6defa}
table.pretty {border-collapse:separate; border-spacing:0; width:100%;
  font-size:.86rem}
table.pretty th {position:sticky; top:0; z-index:1; color:#fff; text-align:left;
  padding:10px 12px; white-space:nowrap;
  background:linear-gradient(120deg,#4c1d95,#0f9d6e)}
table.pretty td {padding:9px 12px; border-bottom:1px solid #f0ebfb;
  color:#1b1340; vertical-align:top}
table.pretty tr:nth-child(even) td {background:#faf8ff}
table.pretty tr:hover td {background:#ece4ff}
table.pretty .c {max-width:240px; line-height:1.4; max-height:2.9em; overflow:hidden;
  display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical}
</style>
<div class="banner"><div><h2>🏦 Performance Review Assistant</h2>
<div class="sub">Aarohan Commercial Bank Ltd. · HR Analytics Capstone · Group 05</div></div>
<div><span class="pill">Human-in-the-Loop</span>
<span class="pill">Working prototype · FY2025-26</span></div></div>""",
            unsafe_allow_html=True)


@st.cache_data
def load_report():
    """Real figures: the dashboard CSV and the Word report."""
    with open("Aarohan_data.csv", encoding="cp1252") as f:
        rows = [[c for c in r if c] for r in csv.reader(f) if any(r)]

    def after(first):
        return next(i for i, r in enumerate(rows) if r[0] == first)

    cards = []
    for label in ["Employees in sample", "Self-assessment completion"]:
        i = after(label)
        cards += list(zip(rows[i], rows[i + 1]))
    i = after("Evidence band")
    bands = pd.DataFrame(rows[i + 1:i + 5], columns=rows[i])
    i = after("Department")
    depts = pd.DataFrame(rows[i + 1:i + 9], columns=rows[i])

    d = docx.Document("hra.docx")
    tables = []
    for t in d.tables:
        raw = pd.DataFrame([[c.text for c in r.cells] for r in t.rows])
        table = raw.iloc[1:].fillna("")
        table.columns = [f"{h} " + " " * n for n, h in
                         enumerate(raw.iloc[0].fillna(""))]
        tables.append(table)
    text = "\n".join(p.text for p in d.paragraphs if p.text.strip())
    text += "\n" + "\n".join(t.to_csv(index=False) for t in tables)
    text += "\n" + "\n".join(" | ".join(r) for r in rows)
    return cards, bands, depts, tables, text


@st.cache_data
def load():
    emp = pd.read_csv("employees.csv", encoding="utf-8-sig")
    kpi = pd.read_csv("kpi_data.csv", encoding="utf-8-sig")
    policy = pd.read_csv("policy.csv", encoding="utf-8-sig").fillna("")
    for t in (emp, kpi):
        for c in t.columns:
            if c.endswith("(%)") and c != "Weight (%)":
                t[c] = (t[c] * 100).round(1)
    kpi["Weighted Contribution"] = (kpi["Weighted Contribution"] * 100).round(1)
    return emp, kpi, policy


cards, bands, depts, tables, report = load_report()
emp, kpi, policy = load()

def r1(x):
    """Round half up, like Excel, so figures match the report."""
    return np.floor(np.asarray(x, dtype=float) * 10 + 0.5 + 1e-9) / 10


def summary(emp, kpi):
    """Dashboard figures, recalculated from the data every time."""
    yes = lambda col: (emp[col] == "Yes").mean() * 100
    pct = lambda v: f"{float(r1(v)):.1f}%"
    avg = emp["Weighted KPI Achievement (%)"].mean()
    return [("Employees in sample", str(len(emp))),
            ("Avg. weighted KPI achievement", pct(avg)),
            ("Avg. goal completion", pct(emp["Goal Completion (%)"].mean())),
            ("Avg. productivity index",
             f"{emp['Productivity Index (100=target)'].mean():.1f}"),
            ("Self-assessment completion", pct(yes("Self-Assessment Submitted"))),
            ("Manager feedback completion",
             pct(yes("Manager Feedback Submitted"))),
            ("Evidence verified rate",
             pct((kpi["Validation Status"] == "Verified").mean() * 100)),
            ("Review discussions completed",
             pct((emp["Review Discussion Status"] == "Completed").mean() * 100))]


def live_tables(emp):
    g = emp.groupby("Department")
    depts = pd.DataFrame({
        "Employees": g.size(),
        "Avg. KPI achievement": r1(g["Weighted KPI Achievement (%)"].mean()),
        "Avg. goal completion": r1(g["Goal Completion (%)"].mean()),
        "Avg. productivity": r1(g["Productivity Index (100=target)"].mean()),
        "Manager feedback completion": g["Manager Feedback Submitted"].apply(
            lambda x: float(r1((x == "Yes").mean() * 100)))}).reset_index()
    bands = (emp["Achievement Band (discussion aid only)"].value_counts()
             .rename_axis("Evidence band").reset_index(name="Employee count"))
    return depts, bands


depts, bands = live_tables(emp)

PALETTE = ["#6D28D9", "#0EA5E9", "#10B981", "#F59E0B", "#EF4444",
           "#EC4899", "#14B8A6", "#8B5CF6"]


def style(chart, height=300):
    """Keep every chart inside its rounded card."""
    return (chart.properties(height=height, autosize=alt.AutoSizeParams(
        type="fit", contains="padding"))
        .configure_view(strokeWidth=0)
        .configure_legend(orient="bottom", labelLimit=260, titleLimit=200,
                          columns=3, symbolType="circle")
        .configure_axis(labelLimit=150, gridColor="#efeafb")
        .configure_axisX(labelAngle=-40, labelOverlap=False))


# ---- Dashboard filters (dropdowns under the banner) ----
BAND = "Achievement Band (discussion aid only)"
st.markdown("#### HR analytics dashboard")
fcols = st.columns(5)


def pick(col, label, series, key):
    return col.selectbox(label, ["All"] + sorted(series.dropna().unique()),
                         key=key)


view = emp
for col, label, field in [(fcols[0], "Department", "Department"),
                          (fcols[1], "Designation", "Designation"),
                          (fcols[2], "Achievement band", BAND),
                          (fcols[3], "Location", "Branch / Location")]:
    choice = pick(col, label, view[field], f"f_{field}")
    if choice != "All":
        view = view[view[field] == choice]
who = dict(zip(view["Employee ID"], view["Employee Name"]))
one = fcols[4].selectbox("Employee", ["All"] + list(who),
                         format_func=lambda i: i if i == "All" else f"{i} · {who[i]}",
                         key="f_emp")
if one != "All":
    view = view[view["Employee ID"] == one]
view_kpi = kpi[kpi["Employee ID"].isin(view["Employee ID"])]

if view.empty:
    st.warning("No employees match these filters.")
else:
    cards = summary(view, view_kpi)
    st.caption(f"Showing {len(view)} of {len(emp)} employees")
    for half in (cards[:4], cards[4:]):
        for col, (label, value) in zip(st.columns(4), half):
            col.metric(label, value)

    tab1, tab2, tab3 = st.tabs(["Performance", "Evidence", "Review progress"])

    def card(col, title, chart):
        with col:
            with st.container(border=True, key="card_" + re.sub(r"\W", "", title)[:40]):
                st.markdown(f"**{title}**")
                st.altair_chart(style(chart, 300), width="stretch")

    dnames = sorted(emp["Department"].unique())
    dcolor = alt.Color("Department:N", legend=None, scale=alt.Scale(
        domain=dnames, range=PALETTE))
    rounded = dict(cornerRadiusTopLeft=7, cornerRadiusTopRight=7)

    with tab1:
        a, b = st.columns(2)
        dept_avg = view.groupby("Department", as_index=False)[
            "Weighted KPI Achievement (%)"].mean()
        dept_avg["Weighted KPI Achievement (%)"] = r1(
            dept_avg["Weighted KPI Achievement (%)"])
        lo = float(np.floor(dept_avg["Weighted KPI Achievement (%)"].min() - 5))
        bars = alt.Chart(dept_avg).mark_bar(**rounded).encode(
            x=alt.X("Department:N", sort="-y", title=None),
            y=alt.Y("Weighted KPI Achievement (%):Q", title="% of target",
                    scale=alt.Scale(domain=[min(lo, 95), 110])),
            y2=alt.Y2(datum=min(lo, 95)), color=dcolor, tooltip=["Department", "Weighted KPI Achievement (%)"])
        labels = bars.mark_text(dy=-8, fontWeight="bold").encode(
            text="Weighted KPI Achievement (%):Q", color=alt.value("#1b1340"))
        line = alt.Chart(pd.DataFrame({"y": [100]})).mark_rule(
            strokeDash=[5, 4], color="#EF4444").encode(y="y:Q")
        card(a, "Average weighted KPI achievement by department (red line = 100% target)",
             bars + labels + line)

        order = ["Below target - discuss", "Near target", "On target",
                 "Above stretch"]
        band_n = view[BAND].value_counts().reindex(order, fill_value=0)
        band_n = band_n.rename_axis("Band").reset_index(name="Employees")
        bb = alt.Chart(band_n).mark_bar(**rounded).encode(
            x=alt.X("Band:N", sort=order, title=None),
            y="Employees:Q",
            color=alt.Color("Band:N", sort=order, legend=None, scale=alt.Scale(
                domain=order, range=["#EF4444", "#F59E0B", "#10B981", "#6D28D9"])),
            tooltip=["Band", "Employees"])
        card(b, "Achievement bands (discussion aid, not ratings)",
             bb + bb.mark_text(dy=-8, fontWeight="bold").encode(
                 text="Employees:Q", color=alt.value("#1b1340")))

        c, d = st.columns(2)
        weak = view_kpi.groupby("KPI", as_index=False)["Achievement (%)"].mean(
            ).round(1).nsmallest(8, "Achievement (%)")
        card(c, "Weakest KPIs (average achievement)",
             alt.Chart(weak).mark_bar(cornerRadiusTopRight=7,
                                      cornerRadiusBottomRight=7).encode(
                 y=alt.Y("KPI:N", sort="x", title=None,
                         axis=alt.Axis(labelLimit=170)),
                 x=alt.X("Achievement (%):Q", title="% of target"),
                 color=alt.Color("Achievement (%):Q", legend=None,
                                 scale=alt.Scale(range=["#EF4444", "#F59E0B"])),
                 tooltip=["KPI", "Achievement (%)"]))
        card(d, "Goal completion vs KPI achievement (each dot is an employee)",
             alt.Chart(view).mark_circle(size=80, opacity=0.85).encode(
                 x=alt.X("Goal Completion (%):Q", scale=alt.Scale(zero=False)),
                 y=alt.Y("Weighted KPI Achievement (%):Q",
                         scale=alt.Scale(zero=False)),
                 color=alt.Color("Department:N", scale=alt.Scale(
                     domain=dnames, range=PALETTE)),
                 tooltip=["Employee Name", "Department", "Goal Completion (%)",
                          "Weighted KPI Achievement (%)"]))

    with tab2:
        a, b = st.columns(2)
        ev = view_kpi.groupby(["Department", "Validation Status"]).size(
            ).reset_index(name="Records")
        sts = ["Verified", "Needs review", "Missing"]
        card(a, "KPI evidence status by department",
             alt.Chart(ev).mark_bar(**rounded).encode(
                 x=alt.X("Department:N", title=None), y="Records:Q",
                 color=alt.Color("Validation Status:N", sort=sts,
                                 scale=alt.Scale(domain=sts, range=[
                                     "#10B981", "#F59E0B", "#EF4444"])),
                 tooltip=["Department", "Validation Status", "Records"]))
        src = view_kpi["Evidence Source"].value_counts().head(8).rename_axis(
            "Source").reset_index(name="Records")
        card(b, "Most used evidence sources",
             alt.Chart(src).mark_bar(cornerRadiusTopRight=7,
                                     cornerRadiusBottomRight=7).encode(
                 y=alt.Y("Source:N", sort="-x", title=None,
                         axis=alt.Axis(labelLimit=170)),
                 x="Records:Q",
                 color=alt.Color("Source:N", legend=None,
                                 scale=alt.Scale(range=PALETTE)),
                 tooltip=["Source", "Records"]))

    with tab3:
        flags = {"Self-assessment": "Self-Assessment Submitted",
                 "Manager feedback": "Manager Feedback Submitted"}
        prog = pd.DataFrame({name: view.groupby("Department")[col].apply(
            lambda x: (x == "Yes").mean() * 100) for name, col in flags.items()})
        prog["Discussion completed"] = view.groupby("Department")[
            "Review Discussion Status"].apply(lambda x: (x == "Completed").mean() * 100)
        prog = prog.round(1).reset_index().melt(
            "Department", var_name="Step", value_name="% complete")
        with st.container(border=True, key="card_review_progress"):
            st.markdown("**Review completion by department**")
            st.altair_chart(style(alt.Chart(prog).mark_bar(**rounded).encode(
                x=alt.X("Department:N", title=None), xOffset="Step:N",
                y=alt.Y("% complete:Q", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color("Step:N", scale=alt.Scale(
                    range=["#6D28D9", "#0EA5E9", "#10B981"])),
                tooltip=["Department", "Step", "% complete"]), 340),
                width="stretch")


def html_table(df):
    def cell(v):
        if pd.isna(v):
            return ""
        text = f"{v:,.2f}".rstrip("0").rstrip(".") if isinstance(
            v, (float, np.floating)) else str(v)
        safe = html.escape(text, quote=True)
        return f'<div class="c" title="{safe}">{safe}</div>'
    shown = df.apply(lambda col: col.map(cell))
    shown.columns = [html.escape(str(c)) for c in shown.columns]
    return ('<div class="tablewrap">' + shown.to_html(
        index=False, classes="pretty", border=0, escape=False) + "</div>")


def to_num(col):
    return pd.to_numeric(col.astype(str).str.replace("%", "").str.replace(
        ",", ""), errors="coerce")


def panel_chart(name, table):
    """A graph that matches whichever table the person opened."""
    try:
        t = table.copy()
        t.columns = [str(c).strip() for c in t.columns]
        rounded = dict(cornerRadiusTopLeft=7, cornerRadiusTopRight=7)
        if name == "Departments":
            cols = ["Avg. KPI achievement", "Avg. goal completion",
                    "Manager feedback completion"]
            m = t.melt("Department", cols, "Measure", "Percent")
            return alt.Chart(m).mark_bar(**rounded).encode(
                x=alt.X("Department:N", title=None), xOffset="Measure:N",
                y=alt.Y("Percent:Q", title="%"),
                color=alt.Color("Measure:N", scale=alt.Scale(
                    range=["#6D28D9", "#0EA5E9", "#10B981"])),
                tooltip=["Department", "Measure", "Percent"])
        if name == "Achievement bands":
            return alt.Chart(t).mark_arc(innerRadius=70).encode(
                theta="Employee count:Q",
                color=alt.Color("Evidence band:N", scale=alt.Scale(range=PALETTE)),
                tooltip=["Evidence band", "Employee count"])
        if name == "All employees":
            return alt.Chart(t).mark_bar(**rounded).encode(
                x=alt.X("Weighted KPI Achievement (%):Q", bin=alt.Bin(maxbins=14),
                        title="Weighted KPI achievement (%)"),
                y=alt.Y("count()", title="Employees"),
                color=alt.Color("Department:N", scale=alt.Scale(range=PALETTE)))
        if name == "All KPI records":
            g = t.groupby(["Department", "Validation Status"]).size(
                ).reset_index(name="Records")
            sts = ["Verified", "Needs review", "Missing"]
            return alt.Chart(g).mark_bar(**rounded).encode(
                x=alt.X("Department:N", title=None), y="Records:Q",
                color=alt.Color("Validation Status:N", sort=sts,
                                scale=alt.Scale(domain=sts, range=[
                                    "#10B981", "#F59E0B", "#EF4444"])),
                tooltip=["Department", "Validation Status", "Records"])
        if name == "KRA and KPI library":
            g = t.groupby("Department", as_index=False).size()
            return alt.Chart(g).mark_bar(**rounded).encode(
                x=alt.X("Department:N", title=None),
                y=alt.Y("size:Q", title="KPIs defined"),
                color=alt.Color("Department:N", legend=None,
                                scale=alt.Scale(range=PALETTE)),
                tooltip=["Department", "size"])
        if name == "Evidence by department":
            t["Evidence verified"] = to_num(t["Evidence verified"])
            return alt.Chart(t).mark_bar(**rounded).encode(
                x=alt.X("Department:N", title=None),
                y=alt.Y("Evidence verified:Q", title="Evidence verified (%)"),
                color=alt.Color("Department:N", legend=None,
                                scale=alt.Scale(range=PALETTE)),
                tooltip=["Department", "Evidence verified"])
        if name in ("Strongest KPIs", "Weakest KPIs"):
            t["Average achievement"] = to_num(t["Average achievement"])
            return alt.Chart(t).mark_bar(cornerRadiusTopRight=7,
                                         cornerRadiusBottomRight=7).encode(
                y=alt.Y("KPI:N", sort="-x", title=None,
                        axis=alt.Axis(labelLimit=200)),
                x=alt.X("Average achievement:Q", title="% of target"),
                color=alt.Color("Department:N", scale=alt.Scale(range=PALETTE)),
                tooltip=["KPI", "Department", "Average achievement"])
    except Exception:
        return None
    return None


@st.dialog("Details", width="large")
def show(title, table, chart=None):
    st.markdown(f"### {title}")
    tab_table, tab_graph = st.tabs(["📋 Table", "📊 Graph"])
    with tab_table:
        st.markdown(html_table(table), unsafe_allow_html=True)
    with tab_graph:
        if chart is None:
            st.info("This section is mostly text, so there is no graph for it.")
        else:
            st.altair_chart(style(chart, 380), width="stretch")


panels = {
    "Departments": depts,
    "All employees": emp,
    "All KPI records": kpi,
    "Appraisal policy": policy,
    "Achievement bands": bands,
    "KRA and KPI library": tables[0],
    "Evidence by department": tables[2],
    "Strongest KPIs": tables[3],
    "Weakest KPIs": tables[4],
    "Data limitations": tables[5],
}
st.markdown("#### Explore the data")
for n, (col, name) in enumerate(zip(st.columns(5) + st.columns(5), panels)):
    if col.button(name, key=f"panel{n}"):
        show(name, panels[name], panel_chart(name, panels[name]))

KPI_COLS = ["KRA", "KPI", "Direction", "Weight (%)", "Unit", "Target",
            "Actual", "Achievement (%)", "Weighted Contribution",
            "Evidence Source", "Evidence Ref", "Validation Status"]


RAW = {"emp": "employees.csv", "kpi": "kpi_data.csv"}


def band(score):
    return ("Below target - discuss" if score < 0.9 else "Near target"
            if score < 1.0 else "On target" if score < 1.1 else "Above stretch")


def save_employee(person, kpi_inputs):
    """Calculate scores for a new joiner and append them to the CSV files."""
    raw_e = pd.read_csv(RAW["emp"], encoding="utf-8-sig")
    raw_k = pd.read_csv(RAW["kpi"], encoding="utf-8-sig")
    new_id = f"ACB{int(raw_e['Employee ID'].str[3:].astype(int).max()) + 1:03}"
    rows = []
    for n, item in enumerate(kpi_inputs, 1):
        ach = (item["Actual"] / item["Target"] if item["Direction"].startswith(
            "Higher") else item["Target"] / item["Actual"])
        rows.append({**item, "Employee ID": new_id,
                     "Employee Name": person["Employee Name"],
                     "Department": person["Department"],
                     "Designation": person["Designation"],
                     "Achievement (%)": ach,
                     "Weighted Contribution": ach * item["Weight (%)"] / 100,
                     "Evidence Ref": f"EV-{new_id}-{n:02}",
                     "Evidence Note": "New joiner added through the chatbot."})
    new_k = pd.DataFrame(rows)
    score = new_k["Weighted Contribution"].sum()
    best = new_k.loc[new_k["Achievement (%)"].idxmax()]
    worst = new_k.loc[new_k["Achievement (%)"].idxmin()]
    row = {**person, "Employee ID": new_id,
           "Goal Completion (%)": person["KRAs Completed"] / person["KRAs Assigned"],
           "Weighted KPI Achievement (%)": score,
           "Evidence Validation (%)": (new_k["Validation Status"] == "Verified").mean(),
           "Achievement Band (discussion aid only)": band(score),
           "Strongest KPI": f"{best['KPI']} ({best['Achievement (%)']:.0%} of target)",
           "KPI Needing Discussion":
               f"{worst['KPI']} ({worst['Achievement (%)']:.0%} of target)",
           "Review Discussion Status": "In progress",
           "Human Review Status": "Pending manager validation"}
    pd.concat([raw_e, pd.DataFrame([row])], ignore_index=True).to_csv(
        RAW["emp"], index=False, encoding="utf-8-sig")
    pd.concat([raw_k, new_k], ignore_index=True)[list(raw_k.columns)].to_csv(
        RAW["kpi"], index=False, encoding="utf-8-sig")
    st.cache_data.clear()
    return new_id


def add_employee_panel():
    raw_k = pd.read_csv(RAW["kpi"], encoding="utf-8-sig")
    raw_e = pd.read_csv(RAW["emp"], encoding="utf-8-sig")
    dept = st.selectbox("Department", sorted(raw_k["Department"].unique()),
                        key="new_dept")
    template = raw_k[raw_k["Employee ID"] == raw_k[raw_k["Department"] == dept][
        "Employee ID"].iloc[0]]
    sample = raw_e[raw_e["Department"] == dept].iloc[0]
    with st.form("new_employee", clear_on_submit=True):
        name = st.text_input("Employee name")
        desig = st.text_input("Designation", sample["Designation"])
        grade = st.text_input("Grade", sample["Grade"])
        manager = st.text_input("Manager ID", sample["Manager ID"])
        place = st.text_input("Branch / Location", sample["Branch / Location"])
        k1, k2 = st.columns(2)
        assigned = k1.number_input("KRAs assigned", 1, 20, int(sample["KRAs Assigned"]))
        done = k2.number_input("KRAs completed", 0, 20, 0)
        st.markdown("**KPI results**")
        inputs = []
        for _, r in template.iterrows():
            st.caption(f"{r['KPI']} · {r['Unit']} · weight {r['Weight (%)']}%")
            c1, c2, c3 = st.columns(3)
            target = c1.number_input("Target", value=float(r["Target"]),
                                     key=f"t{r['KPI']}")
            actual = c2.number_input("Actual", value=float(r["Target"]),
                                     key=f"a{r['KPI']}")
            status = c3.selectbox("Evidence", ["Verified", "Needs review", "Missing"],
                                  key=f"s{r['KPI']}")
            inputs.append({c: r[c] for c in ["KRA", "KPI", "Direction", "Weight (%)",
                                             "Unit", "Evidence Source"]}
                          | {"Target": target, "Actual": actual,
                             "Validation Status": status})
        ok = st.form_submit_button("Add employee")
    if ok:
        if not name.strip():
            st.error("Please enter a name.")
        elif any(i["Actual"] <= 0 or i["Target"] <= 0 for i in inputs):
            st.error("Targets and actuals must be above zero.")
        else:
            person = {"Employee Name": name.strip(), "Department": dept,
                      "Designation": desig, "Grade": grade, "Manager ID": manager,
                      "Branch / Location": place,
                      "Financial Year": sample["Financial Year"],
                      "KRAs Assigned": assigned, "KRAs Completed": done,
                      "Self-Assessment Submitted": "No",
                      "Manager Feedback Submitted": "No"}
            st.success(f"Added {name} as {save_employee(person, inputs)}.")
            st.rerun()


with st.sidebar:
    st.header("Employee review")
    names = dict(zip(emp["Employee ID"], emp["Employee Name"]))
    chosen = st.selectbox("Employee", names,
                          format_func=lambda i: f"{i} · {names[i]}")
    person = emp[emp["Employee ID"] == chosen].iloc[0]
    st.write(f"{person['Designation']}, {person['Department']}")
    st.metric("Weighted KPI achievement",
              f"{person['Weighted KPI Achievement (%)']}%")
    st.metric("Goal completion", f"{person['Goal Completion (%)']}%")
    if st.button("Show KPIs and evidence"):
        rec = kpi[kpi["Employee ID"] == chosen]
        bars = alt.Chart(rec).mark_bar(cornerRadiusTopRight=7,
                                       cornerRadiusBottomRight=7).encode(
            y=alt.Y("KPI:N", title=None, axis=alt.Axis(labelLimit=220)),
            x=alt.X("Achievement (%):Q", title="% of target"),
            color=alt.Color("KRA:N", scale=alt.Scale(range=PALETTE)),
            tooltip=["KPI", "Target", "Actual", "Achievement (%)"])
        show(f"{chosen} · {names[chosen]}", rec[KPI_COLS], bars)
    draft = st.button("Draft feedback")
    ask_qs = st.button("Manager review questions")
    with st.expander("Add a new employee"):
        add_employee_panel()
        for label, path in [("Download employees.csv", RAW["emp"]),
                            ("Download kpi_data.csv", RAW["kpi"])]:
            with open(path, "rb") as f:
                st.download_button(label, f.read(), path, "text/csv")


def context(question):
    """Attach only the records the question is about."""
    q = question.upper()
    ids = set(re.findall(r"ACB\d{3}", q))
    ids |= set(emp[emp["Employee Name"].str.upper().apply(
        lambda n: n in q)]["Employee ID"])
    parts = []
    if ids:
        parts.append(emp[emp["Employee ID"].isin(ids)].to_csv(index=False))
        parts.append(kpi[kpi["Employee ID"].isin(ids)].to_csv(index=False))
    for d in emp["Department"].unique():
        if re.search(rf"\b{d.upper()}\b", q):
            cols = ["Employee ID", "Employee Name",
                    "Weighted KPI Achievement (%)", "Goal Completion (%)",
                    "KPI Needing Discussion"]
            parts.append(emp[emp["Department"] == d][cols].to_csv(index=False))
            summary = kpi[kpi["Department"] == d].groupby(["KPI", "Unit"])[
                ["Target", "Actual", "Achievement (%)"]].mean().round(2)
            parts.append(f"{d} KPI averages:\n{summary.to_csv()}")
    if any(w in q for w in ["MISSING", "PENDING", "EVIDENCE", "FEEDBACK"]):
        bad = kpi[kpi["Validation Status"] != "Verified"]
        parts.append("Unverified evidence:\n" + bad[
            ["Employee ID", "KPI", "Validation Status"]].to_csv(index=False))
        for col in ["Manager Feedback Submitted", "Self-Assessment Submitted"]:
            who = emp[emp[col] == "No"]["Employee ID"]
            parts.append(f"{col} = No ({len(who)}): {', '.join(who)}")
    return "\n\n".join(parts) or "No specific records requested."


RULES = """You are a performance review assistant and also answer general
questions. For company figures use only the DATA supplied; never invent
numbers or evidence. Cite evidence_ref when discussing an employee and flag
unverified evidence. All records are synthetic. Percentages are already
scaled to 100. Feedback must be developmental, and a draft for the
manager to check. Do not decide ratings, pay or promotion."""

with open("guide.csv", encoding="utf-8-sig") as f:
    guide = f.read()

if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    st.session_state.chat = st.session_state.client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(system_instruction=f"{RULES}\n\nREPORT:\n{report}\n\nPOLICY:\n{policy.to_csv(index=False)}"
                               f"\n\nDISCUSSION GUIDE:\n{guide}"))
    st.session_state.history = []

st.markdown("#### Ask about performance")
suggestions = [
    "What is the difference between a KRA and a KPI?",
    "How is target achievement calculated?",
    "What do the evidence bands mean?",
    "What should a manager discuss in a performance review?",
    "What human controls apply to AI feedback?",
]
picked = None
box = st.container(height=480, border=True)
with box:
    st.chat_message("assistant").write(
        "Hello! Ask me about departments, KPIs, evidence or an employee ID.")
    st.caption("New here? Try one of these HR questions:")
    for n, text in enumerate(suggestions):
        if st.button(text, key=f"ask{n}"):
            picked = text
    for role, message in st.session_state.history:
        st.chat_message(role).write(message)

question = st.chat_input("e.g. Draft feedback for ACB001") or picked
if draft:
    question = f"Draft developmental feedback for {chosen}"
if ask_qs:
    question = f"Write 5 manager review questions for {chosen}"

if question:
    with box:
        st.chat_message("user").write(question)
        try:
            with st.spinner("Thinking..."):
                answer = st.session_state.chat.send_message(
                    f"RECORDS:\n{context(question)}\n\n"
                    f"QUESTION: {question}").text
            st.session_state.history += [("user", question),
                                         ("assistant", answer)]
            st.chat_message("assistant").write(answer)
        except Exception as e:
            st.error(f"Could not get an answer: {e}")
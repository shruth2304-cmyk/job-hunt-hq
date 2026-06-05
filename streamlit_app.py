"""
Job Hunt HQ — a free, self-hosted job-application dashboard.
Deploy on Streamlit Community Cloud (see README.md). No database required:
your data lives in a CSV you download and re-upload, so it stays private to you.
"""
import streamlit as st
import pandas as pd
import requests
from datetime import date, datetime, timedelta

st.set_page_config(page_title="Job Hunt HQ", page_icon="🎯", layout="wide")

STATUSES = ["To apply", "Applied", "Screening", "Interview",
            "Task/Assessment", "Offer", "Rejected", "Ghosted"]
COLUMNS = ["Company", "Role", "Status", "Match", "Source", "Link",
           "Date applied", "Follow-up", "Interview", "Next action", "Notes"]

# ----------------------------- helpers --------------------------------------
def empty_df():
    return pd.DataFrame(columns=COLUMNS)

def today():
    return date.today().isoformat()

def parse(d):
    """Parse a YYYY-MM-DD string to date, else None."""
    if not d or (isinstance(d, float) and pd.isna(d)):
        return None
    try:
        return datetime.strptime(str(d)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None

def iso_week(d):
    dt = parse(d)
    if not dt:
        return None
    return (dt - timedelta(days=dt.weekday())).isoformat()

# ----------------------------- state ----------------------------------------
if "apps" not in st.session_state:
    st.session_state.apps = empty_df()
if "profile" not in st.session_state:
    st.session_state.profile = {"roles": "", "skills": "", "location": "UK",
                                "worktype": "Open to hybrid/remote", "goal": 5}

# ----------------------------- sidebar --------------------------------------
with st.sidebar:
    st.header("Your profile")
    p = st.session_state.profile
    p["roles"] = st.text_input("Target roles", p["roles"],
                               placeholder="junior developer, QA, IT support")
    p["skills"] = st.text_input("Key skills", p["skills"],
                                placeholder="Python, React, SQL, Git")
    p["location"] = st.text_input("Location", p["location"])
    p["worktype"] = st.text_input("Work type", p["worktype"])
    p["goal"] = st.number_input("Weekly application target", 1, 50, int(p["goal"]))

    st.divider()
    st.subheader("Your data")
    st.caption("Your applications live in a CSV on your machine — private to you. "
               "Upload it when you arrive, download it when you leave.")
    up = st.file_uploader("Load saved CSV", type="csv")
    if up is not None and st.button("Load this file", use_container_width=True):
        try:
            df = pd.read_csv(up).fillna("")
            for c in COLUMNS:
                if c not in df.columns:
                    df[c] = ""
            st.session_state.apps = df[COLUMNS]
            st.success("Loaded.")
        except Exception as e:
            st.error(f"Couldn't read that file: {e}")

# ----------------------------- header ---------------------------------------
st.title("🎯 Job Hunt HQ")
st.caption("Track every application, see what needs you next, and keep momentum "
           "toward interview calls. Quality of match beats spray-and-pray.")

df = st.session_state.apps.copy()

# ----------------------------- metrics --------------------------------------
def count_status(frame, statuses):
    return int(frame["Status"].isin(statuses).sum()) if not frame.empty else 0

wk = iso_week(today())
this_week = 0
if not df.empty:
    this_week = int(df["Date applied"].apply(iso_week).eq(wk).sum())

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total tracked", len(df))
c2.metric("In progress", count_status(df, ["Applied", "Screening", "Interview", "Task/Assessment"]))
c3.metric("Interview+", count_status(df, ["Interview", "Task/Assessment", "Offer"]))
c4.metric("Offers", count_status(df, ["Offer"]))
c5.metric("Sent this week", f"{this_week}/{p['goal']}")

# ----------------------------- attention ------------------------------------
def recommendations(frame):
    recs = []
    t = today()
    for _, a in frame.iterrows():
        status = a.get("Status", "")
        comp = a.get("Company", "") or "a role"
        role = a.get("Role", "")
        fu = a.get("Follow-up", "")
        if status in ("Applied", "Screening") and parse(fu) and fu <= t:
            recs.append((2, f"📮 Follow up with **{comp}** ({role}) — was due {fu}."))
        iv = a.get("Interview", "")
        if status == "Interview" and parse(iv):
            dd = (parse(iv) - date.today()).days
            if 0 <= dd <= 7:
                recs.append((2, f"🎤 Interview with **{comp}** "
                                f"{'today' if dd == 0 else f'in {dd} day(s)'} — prep now."))
        da = a.get("Date applied", "")
        if status in ("Applied", "Screening") and not parse(fu) and parse(da) \
                and (date.today() - parse(da)).days >= 10:
            recs.append((1, f"⏰ No follow-up set for **{comp}** — 10+ days since applying."))
    if this_week < p["goal"]:
        recs.append((1, f"🎯 You've sent **{this_week}** of {p['goal']} this week — "
                        f"{p['goal'] - this_week} to hit target."))
    if not p["roles"].strip():
        recs.append((2, "🧭 Set your **target roles** in the sidebar so job search is relevant."))
    if frame.empty:
        recs.append((1, "➕ Add your first application in the table below."))
    recs.sort(key=lambda x: -x[0])
    return recs[:6]

st.subheader("Needs your attention")
recs = recommendations(df)
if not recs:
    st.success("You're on top of everything. Add roles or send a follow-up to keep momentum.")
else:
    for _, txt in recs:
        st.markdown(f"- {txt}")

# ----------------------------- editable board -------------------------------
st.subheader("Application board")
st.caption("Edit any cell. Add a row at the bottom. Dates as YYYY-MM-DD.")
edited = st.data_editor(
    df, num_rows="dynamic", use_container_width=True, key="editor",
    column_config={
        "Status": st.column_config.SelectboxColumn("Status", options=STATUSES, width="small"),
        "Match": st.column_config.SelectboxColumn("Match", options=["", "strong", "stretch"], width="small"),
        "Link": st.column_config.LinkColumn("Link"),
        "Notes": st.column_config.TextColumn("Notes", width="medium"),
    },
)
st.session_state.apps = edited.fillna("")

st.download_button("⬇️ Download my data (CSV)",
                   st.session_state.apps.to_csv(index=False).encode("utf-8"),
                   file_name="job-hunt-hq.csv", mime="text/csv",
                   use_container_width=False)

# ----------------------------- charts ---------------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Pipeline")
    counts = {s: count_status(edited, [s]) for s in STATUSES}
    st.bar_chart(pd.Series(counts), color="#D9532B", height=260)
with right:
    st.subheader("Weekly cadence")
    weeks = [(date.today() - timedelta(days=i * 7)) for i in range(7, -1, -1)]
    wk_keys = [(w - timedelta(days=w.weekday())).isoformat() for w in weeks]
    series = {}
    for k in wk_keys:
        n = int(edited["Date applied"].apply(iso_week).eq(k).sum()) if not edited.empty else 0
        series[k[5:]] = n
    st.bar_chart(pd.Series(series), color="#5C7A52", height=260)

# ----------------------------- live job search (Adzuna, optional) -----------
st.subheader("🔎 Live job search (UK)")
app_id = st.secrets.get("ADZUNA_APP_ID", "") if hasattr(st, "secrets") else ""
app_key = st.secrets.get("ADZUNA_APP_KEY", "") if hasattr(st, "secrets") else ""

if not app_id or not app_key:
    st.info("To enable live search, add a free Adzuna API key (App settings → Secrets). "
            "See the README. Until then, use the search links below.")
    q = (p["roles"] or "IT").split(",")[0].strip()
    st.markdown(
        f"- [Search Indeed](https://uk.indeed.com/jobs?q={q}&l={p['location']})\n"
        f"- [Search LinkedIn](https://www.linkedin.com/jobs/search/?keywords={q})\n"
        f"- [Search Gradcracker](https://www.gradcracker.com/search/all-disciplines/engineering-graduate-jobs)"
    )
else:
    col_a, col_b, col_c = st.columns([2, 2, 1])
    what = col_a.text_input("Keywords", (p["roles"] or "IT").split(",")[0].strip())
    where = col_b.text_input("Where", p["location"])
    go = col_c.button("Search", use_container_width=True)
    if go:
        try:
            r = requests.get(
                "https://api.adzuna.com/v1/api/jobs/gb/search/1",
                params={"app_id": app_id, "app_key": app_key, "results_per_page": 10,
                        "what": what, "where": where, "category": "it-jobs",
                        "max_days_old": 21, "sort_by": "date",
                        "content-type": "application/json"}, timeout=15)
            r.raise_for_status()
            results = r.json().get("results", [])
            if not results:
                st.warning("No current listings for that search — try broader keywords.")
            for job in results:
                with st.container(border=True):
                    st.markdown(f"**{job.get('title', 'Role')}** — "
                                f"{job.get('company', {}).get('display_name', '')}")
                    st.caption(f"{job.get('location', {}).get('display_name', '')} · "
                               f"posted {job.get('created', '')[:10]}")
                    st.markdown(f"[View posting ↗]({job.get('redirect_url', '#')})")
                    if st.button("➕ Add to board", key="add_" + str(job.get("id"))):
                        new = {c: "" for c in COLUMNS}
                        new.update({"Company": job.get("company", {}).get("display_name", ""),
                                    "Role": job.get("title", ""), "Status": "To apply",
                                    "Source": "Adzuna", "Link": job.get("redirect_url", "")})
                        st.session_state.apps = pd.concat(
                            [st.session_state.apps, pd.DataFrame([new])], ignore_index=True)
                        st.rerun()
        except Exception as e:
            st.error(f"Search failed: {e}")

st.divider()
st.caption("Tip: this is the self-hosted version. Remember to **download your CSV** "
           "before closing — Streamlit's free hosting doesn't store data between sessions.")

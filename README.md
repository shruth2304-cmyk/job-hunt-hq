# 🎯 Job Hunt HQ — your free, self-hosted job dashboard

A simple web dashboard to track your job applications, see what needs your
attention, visualise your progress, and search live UK IT jobs. It runs **free**
on Streamlit Community Cloud and needs **no database** — your data lives in a CSV
you download and re-upload, so it stays private to you.

> **No coding needed to deploy.** Follow the steps below; it takes ~10 minutes.

---

## What you get

- An editable application board (To apply → Applied → Screening → Interview →
  Task → Offer / Rejected / Ghosted)
- "Needs your attention" nudges: follow-ups due, stale to-dos, upcoming
  interviews, weekly-target pace
- Pipeline and weekly-cadence charts
- A weekly application target
- Optional **live UK job search** (via a free Adzuna API key)

---

## Deploy it for free (step by step)

### 1. Get a GitHub account
If you don't have one, sign up free at <https://github.com>.

### 2. Create a new repository
- Click **New repository**, name it e.g. `job-hunt-hq`, set it to **Public**
  (the free Streamlit tier requires a public repo), and create it.
- Upload these files into the repo (drag-and-drop in the browser works):
  - `streamlit_app.py`
  - `requirements.txt`
  - `.streamlit/config.toml`  *(create the `.streamlit` folder, then add the file)*
  - `sample_applications.csv` *(optional)*

> ⚠️ **Privacy:** the repo is public, so don't commit your real applications CSV
> with personal data. Keep your data file on your own computer and upload it in
> the app each visit.

### 3. Deploy on Streamlit Community Cloud
- Go to <https://share.streamlit.io> and sign in with GitHub (it's free).
- Click **Create app** → **Deploy a public app from GitHub**.
- Choose your repo, branch `main`, and main file `streamlit_app.py`.
- Click **Deploy**. In a minute or two you'll get a public URL like
  `https://your-app-name.streamlit.app` — open it in any browser, on any device.

### 4. (Optional) Turn on live job search
1. Register a free API key at <https://developer.adzuna.com> (you'll get an
   **App ID** and an **App Key**).
2. In Streamlit, open your app → **Manage app** → **Settings** → **Secrets**, and
   paste:
   ```toml
   ADZUNA_APP_ID = "your_app_id"
   ADZUNA_APP_KEY = "your_app_key"
   ```
3. Save. The "Live job search" section will now return current UK IT listings.
   (The free tier is rate-limited, which is plenty for a personal search.)

---

## Using it day to day

1. Open your app URL.
2. In the sidebar, **upload your saved CSV** (skip this the very first time) and
   click **Load this file**.
3. Add/edit applications in the table; update statuses as things progress.
4. Check **Needs your attention** and act on the top items.
5. Before you close the tab, click **⬇️ Download my data (CSV)** to save your
   progress. Next visit, upload it again.

> Streamlit's free hosting doesn't keep files between sessions, which is why you
> download/upload your CSV. If you'd rather have automatic saving, the
> **in-Claude version** of this dashboard saves your data for you with no setup —
> ask Claude for it.

---

## Want true auto-save? (advanced, optional)

You can wire the app to a free **Google Sheet** (via a service account) or a free
**Supabase** Postgres database so it saves automatically. Both need credential
setup beyond this guide — ask Claude to walk you through whichever you prefer if
you want to go that route.

---

## Troubleshooting

- **App won't start / "ModuleNotFoundError":** make sure `requirements.txt` is in
  the repo root and lists `streamlit`, `pandas`, `requests`.
- **"Repository must be public":** the free tier requires a public repo; create a
  public one (keep your data CSV off it).
- **Live search shows the info box:** your Adzuna secrets aren't set yet — see
  step 4.
- **App went to sleep:** free apps sleep after inactivity; just reopen the URL and
  it wakes up.

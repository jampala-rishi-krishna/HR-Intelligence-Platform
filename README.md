# RARE Global Food — HR Intelligence Platform

A professional HR talent discovery platform that scrapes candidate profiles from
**LinkedIn**, **Jobstreet**, and **Indeed** — filtered to **Metro Manila, Philippines**.

---

## Features

- **Candidate Discovery** — Search by role (e.g. "Sales Executive") and scrape profiles from all 3 platforms
- **Smart Deduplication** — 3-layer dedup: exact name, profile URL, partial name match
- **Pipeline Management** — Track candidates through New → Reviewed → Shortlisted → Rejected → Hired
- **Analytics Dashboard** — Source breakdown, status funnel, top roles
- **Excel / CSV Export** — Download your candidate database
- **Secure Login** — SHA-256 hashed credentials

---

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your Supabase credentials
```

Required values in `.env`:
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```

### 3. Set Up Supabase Database

Run `schema.sql` in your Supabase SQL Editor to create the `hr_candidates` table.

> If the table already exists, the SQL uses `IF NOT EXISTS` — safe to run again.

### 4. Run the App

```bash
streamlit run app.py
```

---

## Login Credentials

| Email | Password |
|-------|----------|
| admin@rareglobalfood.com | admin@123 |

To add more users, edit the `USERS` dict in `auth.py`.

---

## Deploying to Streamlit Cloud

1. Push to GitHub
2. Connect at [share.streamlit.io](https://share.streamlit.io)
3. Add secrets in the Streamlit Cloud dashboard:
   ```toml
   SUPABASE_URL = "https://..."
   SUPABASE_KEY = "..."
   ```

---

## Project Structure

```
hr_intelligence/
├── app.py          # Main Streamlit application
├── auth.py         # Authentication (login/logout)
├── config.py       # Environment variable loader
├── database.py     # Supabase database operations
├── scraper.py      # DuckDuckGo-based profile scraper
├── styles.py       # All CSS / brand styles
├── schema.sql      # Supabase table definition
├── requirements.txt
├── .env.example
└── .streamlit/
    └── config.toml # Streamlit theme config
```

---

## Brand Colors

| Color | Hex | Usage |
|-------|-----|-------|
| Rare Red | `#86000B` | Primary accent, buttons, borders |
| Beige | `#FFEBCE` / `#F7F4EF` | Background |
| Hunter Green | `#1B2419` | Sidebar, headers, dark elements |
| White | `#FFFFFF` | Cards, panels |

---

## Notes on Scraping

- Scraping uses **DuckDuckGo** (no API key required)
- Searches are rate-limited with a 2.5s delay between requests
- LinkedIn results are filtered to `linkedin.com/in/` profile URLs only
- All results are geo-filtered to Philippines / Metro Manila
- A 2.5s polite delay prevents rate limiting

import streamlit as st
import pandas as pd
import io
from datetime import date
from auth import check_login, logout
from database import (
    init_db, get_candidates, get_stats, get_candidate_count,
    save_candidates, update_candidate, delete_candidate, get_last_error
)
from scraper import scrape_candidates
from styles import get_css

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RARE Global Food — HR Intelligence",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' fill='%2386000B'/><text y='.9em' font-size='80' fill='white'>R</text></svg>",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(get_css(), unsafe_allow_html=True)


# ── Session defaults ─────────────────────────────────────────────────────────
def _init_state():
    defaults = {
        "authenticated": False,
        "username": "",
        "page": "Home",
        "last_scrape_results": None,
        "last_scrape_role": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


# ── Excel export helper ───────────────────────────────────────────────────────
def _to_excel(df: pd.DataFrame) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook()
    ws = wb.active
    ws.title = "HR Candidates"
    cols = list(df.columns)
    header_fill = PatternFill("solid", fgColor="86000B")
    header_font = Font(bold=True, color="FFFFFF", size=10)
    for ci, col in enumerate(cols, 1):
        cell = ws.cell(row=1, column=ci, value=col.replace("_", " ").title())
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
    for ri, row in enumerate(df.itertuples(index=False), 2):
        for ci, val in enumerate(row, 1):
            ws.cell(row=ri, column=ci, value=str(val) if val is not None else "")
    for col_cells in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col_cells), default=10)
        ws.column_dimensions[col_cells[0].column_letter].width = min(max_len + 4, 40)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _candidates_html_table(df: pd.DataFrame) -> str:
    """Render candidates as HTML table."""
    TH = "padding:10px 12px;font-size:0.58rem;letter-spacing:2px;text-transform:uppercase;text-align:left;white-space:nowrap;"
    TD = "padding:10px 12px;font-size:0.78rem;vertical-align:top;border-bottom:1px solid #F0EDE8;"

    STATUS_COLORS = {
        "New": ("#EBF3FF", "#1A56DB"),
        "Reviewed": ("#FFF3CD", "#856404"),
        "Shortlisted": ("#D4EDDA", "#1B5E20"),
        "Rejected": ("#F8D7DA", "#842029"),
        "Hired": ("#1B2419", "#FFFFFF"),
    }
    SOURCE_COLORS = {
        "LinkedIn": "#0A66C2",
        "Kalibrr": "#FF6A00",
        "Resume": "#003A9B",
        "Manual": "#33673B",
    }

    rows = ""
    for i, (_, row) in enumerate(df.iterrows()):
        bg = "#FFFFFF" if i % 2 == 0 else "#FAFAF8"
        status = str(row.get("status", "New") or "New")
        sb_bg, sb_fg = STATUS_COLORS.get(status, ("#E0DAD0", "#1B2419"))
        status_html = (
            f'<span style="background:{sb_bg};color:{sb_fg};'
            f'padding:2px 8px;border-radius:2px;font-size:0.6rem;font-weight:700;letter-spacing:1px;">'
            f'{status}</span>'
        )

        source = str(row.get("source_channel", "") or "")
        src_color = SOURCE_COLORS.get(source, "#6B7068")
        source_html = (
            f'<span style="background:{src_color};color:#FFFFFF;'
            f'padding:2px 8px;border-radius:2px;font-size:0.6rem;font-weight:700;">'
            f'{source}</span>'
        ) if source else "—"

        prof_url = str(row.get("profile_url", "") or "")
        name_html = (
            f'<a href="{prof_url}" target="_blank" '
            f'style="color:#86000B;text-decoration:none;font-weight:600;">'
            f'{row.get("full_name","")}</a>'
        ) if prof_url else f'<strong>{row.get("full_name","")}</strong>'

        skills = row.get("skills") or []
        if isinstance(skills, str):
            import ast
            try:
                skills = ast.literal_eval(skills)
            except Exception:
                skills = [skills] if skills else []
        skills_html = ", ".join(str(s) for s in skills[:5]) if skills else "—"
        if len(skills) > 5:
            skills_html += f' <span style="color:#6B7068;font-size:0.7rem;">+{len(skills)-5}</span>'

        resume_url = str(row.get("resume_url", "") or "")
        resume_html = (
            f'<a href="{resume_url}" target="_blank" '
            f'style="color:#86000B;text-decoration:none;">View</a>'
        ) if resume_url else "—"

        df_val = str(row.get("date_found", "") or "")
        loc = str(row.get("location", "") or "")

        rows += f"""
        <tr style="background:{bg};">
          <td style="{TD}">{name_html}</td>
          <td style="{TD};font-weight:500;">{row.get("role","")}</td>
          <td style="{TD}">{source_html}</td>
          <td style="{TD}">{status_html}</td>
          <td style="{TD};color:#6B7068;font-size:0.74rem;">{skills_html}</td>
          <td style="{TD};color:#6B7068;">{row.get("degree","") or "—"}</td>
          <td style="{TD};font-size:0.74rem;color:#6B7068;">{loc}</td>
          <td style="{TD}">{resume_html}</td>
          <td style="{TD};color:#6B7068;">{df_val}</td>
        </tr>"""

    return f"""
    <div style="overflow-x:auto;border:1px solid #E8E3DB;border-radius:2px;">
    <table style="width:100%;border-collapse:collapse;font-family:'Inter',sans-serif;">
      <thead>
        <tr style="background:#1B2419;">
          <th style="{TH}color:#FFFFFF;">Full Name</th>
          <th style="{TH}color:#FFFFFF;">Role</th>
          <th style="{TH}color:#FFFFFF;">Source</th>
          <th style="{TH}color:#FFFFFF;">Status</th>
          <th style="{TH}color:#FFFFFF;">Skills</th>
          <th style="{TH}color:#FFFFFF;">Degree</th>
          <th style="{TH}color:#FFFFFF;">Location</th>
          <th style="{TH}color:#FFFFFF;">Resume</th>
          <th style="{TH}color:#FFFFFF;">Date Found</th>
        </tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>
    </div>"""


# ══════════════════════════════════════════════════════════════════════════════
# LOGIN PAGE — Full 50/50 Split with brand design
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.authenticated:
    # Inject JS to add class to body for login-specific CSS overrides
    st.markdown("""
    <script>
    document.querySelector('.stApp').classList.add('login-page-active');
    </script>
    """, unsafe_allow_html=True)

    # Full-screen split layout rendered as a single HTML block
    # The form inputs must still be Streamlit widgets, so we render
    # the panels as visual wrappers and overlay actual inputs in the right column.

    # Use columns to split 50/50
    left_col, right_col = st.columns([1, 1], gap="small")

    with left_col:
        st.markdown("""
        <div class="login-left">
            <!-- Decorative food emoji icons -->
            <div class="login-food-icon" style="top:60px;left:52px;width:56px;height:56px;font-size:1.6rem;">🥩</div>
            <div class="login-food-icon" style="top:140px;right:60px;width:44px;height:44px;font-size:1.2rem;">🐟</div>
            <div class="login-food-icon" style="top:220px;left:120px;width:38px;height:38px;font-size:1.1rem;">🥦</div>
            <div class="login-food-icon" style="bottom:200px;right:80px;width:50px;height:50px;font-size:1.4rem;">🦐</div>
            <div class="login-food-icon" style="bottom:280px;left:60px;width:40px;height:40px;font-size:1.1rem;">🌾</div>
            <div class="login-left-content">
                <div class="login-left-eyebrow">Philippines Nationwide</div>
                <div class="login-left-heading">
                    Supplying food,<br>
                    meat &amp; seafood<br>
                    across <em>The Philippines</em>
                </div>
                <div class="login-left-sub">
                    Delivering world-class quality, reliable logistics, and tailored
                    solutions to a variety of industries nationwide.
                </div>
                <div class="login-stats-row">
                    <div class="login-stat">
                        <div class="login-stat-num">2,000+</div>
                        <div class="login-stat-label">B2B Clients</div>
                    </div>
                    <div class="login-stat">
                        <div class="login-stat-num">99%</div>
                        <div class="login-stat-label">Timely Delivery</div>
                    </div>
                    <div class="login-stat">
                        <div class="login-stat-num">20K+</div>
                        <div class="login-stat-label">kg Each Month</div>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right_col:
        # Wrap right content in beige panel
        st.markdown("""
        <div class="login-right">
        <div class="login-card">
            <div class="login-card-logo">
                <div class="login-card-logo-box">
                    <div class="login-logo-rare">RARE</div>
                    <div class="login-logo-underline"></div>
                    <div class="login-logo-sub">Global Food</div>
                </div>
            </div>
            <div class="login-card-divider"></div>
            <div class="login-card-heading">Welcome Back</div>
            <div class="login-card-subtext">Sign in to your HR Intelligence dashboard</div>
        """, unsafe_allow_html=True)

        username = st.text_input(
            "Email Address",
            placeholder="admin@rareglobalfood.com",
            key="login_user",
            label_visibility="collapsed",
        )
        st.markdown('<div style="height:2px"></div>', unsafe_allow_html=True)

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_pass",
            label_visibility="collapsed",
        )

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        if st.button("SIGN IN →", use_container_width=True):
            if check_login(username, password):
                st.session_state.authenticated = True
                st.session_state.username = username
                st.session_state.page = "Home"
                st.rerun()
            else:
                st.markdown(
                    '<div class="alert-error" style="margin-top:8px;">Invalid credentials. Please try again.</div>',
                    unsafe_allow_html=True,
                )

        # Close login-card div
        st.markdown("</div>", unsafe_allow_html=True)

        # Trust badges below the card
        st.markdown("""
        <div class="login-trust-row">
            <div class="login-trust-badge">
                <div class="login-trust-dot"></div>
                Secure Login
            </div>
            <div class="login-trust-badge">
                <div class="login-trust-dot" style="background:#86000B;"></div>
                Philippines Nationwide
            </div>
            <div class="login-trust-badge">
                <div class="login-trust-dot" style="background:#1B2419;"></div>
                HR Intelligence
            </div>
        </div>
        </div><!-- close .login-right -->
        """, unsafe_allow_html=True)

    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="padding:20px 0 16px 0;">
        <div style="font-size:1.4rem;font-weight:800;color:#FFFFFF;letter-spacing:4px;">RARE</div>
        <div style="font-size:0.5rem;color:#86000B;letter-spacing:3px;font-weight:700;
                    text-transform:uppercase;margin-top:2px;">GLOBAL FOOD</div>
        <div style="width:30px;height:1px;background:#86000B;margin:8px 0;"></div>
        <div style="font-size:0.6rem;color:#6B7068;letter-spacing:1.5px;text-transform:uppercase;">
            HR Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">Navigation</div>', unsafe_allow_html=True)

    pages = ["Home", "Candidate Discovery", "Candidate Database", "Add Manually", "Analytics"]

    for p in pages:
        icon_map = {
            "Home": "Home",
            "Candidate Discovery": "Discovery",
            "Candidate Database": "Database",
            "Add Manually": "Add Entry",
            "Analytics": "Analytics",
        }
        label = icon_map.get(p, p)
        if st.button(label, key=f"nav_{p}", use_container_width=True):
            st.session_state.page = p
            st.rerun()

    st.markdown('<div class="sidebar-section">Account</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div style="font-size:0.72rem;color:#A0A89E;padding:4px 0 10px 0;">'
        f'{st.session_state.username}</div>',
        unsafe_allow_html=True
    )
    if st.button("Sign Out", key="nav_logout", use_container_width=True):
        logout()
        st.rerun()

    st.markdown("""
    <div style="position:absolute;bottom:20px;left:0;right:0;text-align:center;
                font-size:0.6rem;color:#2C3A2A;letter-spacing:1px;">
        Philippines — Metro Manila
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TOP NAV BAR
# ══════════════════════════════════════════════════════════════════════════════
page_titles = {
    "Home": "HR Intelligence Platform",
    "Candidate Discovery": "Candidate Discovery — Scrape Talent",
    "Candidate Database": "Candidate Database",
    "Add Manually": "Add Candidate Manually",
    "Analytics": "Analytics Dashboard",
}
current_title = page_titles.get(st.session_state.page, st.session_state.page)

st.markdown(f"""
<div class="top-nav">
    <div style="display:flex;align-items:center;gap:20px;">
        <div class="nav-logo">
            <span class="nav-logo-rare">RARE</span>
            <span class="nav-logo-sub">Global Food</span>
        </div>
        <div style="width:1px;height:28px;background:#2C3A2A;"></div>
        <span class="nav-tagline">{current_title}</span>
    </div>
    <span class="nav-user">{st.session_state.username}</span>
</div>
<div style="height:20px;"></div>
""", unsafe_allow_html=True)

init_db()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HOME
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.page == "Home":
    # Hero Section
    stats = get_stats()
    total = stats.get("total", 0)
    by_src = stats.get("by_source", {})
    linkedin_count = by_src.get("LinkedIn", 0)
    hired_count = stats.get("by_status", {}).get("Hired", 0)

    st.markdown(f"""
    <div class="home-hero">
        <div class="hero-eyebrow">Philippines Nationwide</div>
        <div class="hero-title">
            Discover Talent<br>
            Across <span>Metro Manila</span>
        </div>
        <div class="hero-desc">
            AI-powered talent discovery platform. Scrape candidate profiles from LinkedIn
            and Public Resumes — filtered to Metro Manila, Philippines. Streamline
            your hiring pipeline with intelligent deduplication and status tracking.
        </div>
        <div class="hero-stats">
            <div class="hero-stat-item">
                <div class="hero-stat-num">{total:,}</div>
                <div class="hero-stat-label">Total Candidates</div>
            </div>
            <div style="width:1px;background:#2C3A2A;"></div>
            <div class="hero-stat-item">
                <div class="hero-stat-num">2</div>
                <div class="hero-stat-label">Job Platforms</div>
            </div>
            <div style="width:1px;background:#2C3A2A;"></div>
            <div class="hero-stat-item">
                <div class="hero-stat-num">{linkedin_count:,}</div>
                <div class="hero-stat-label">LinkedIn Profiles</div>
            </div>
            <div style="width:1px;background:#2C3A2A;"></div>
            <div class="hero-stat-item">
                <div class="hero-stat-num">{hired_count}</div>
                <div class="hero-stat-label">Hired</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    st.markdown('<div class="section-title">Platform Features</div>', unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)

    with f1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">
                <svg width="18" height="18" fill="none" viewBox="0 0 24 24">
                    <circle cx="11" cy="11" r="7" stroke="white" stroke-width="2"/>
                    <path d="m21 21-4.35-4.35" stroke="white" stroke-width="2" stroke-linecap="round"/>
                </svg>
            </div>
            <div class="feature-title">Intelligent Discovery</div>
            <div class="feature-desc">
                Search candidate profiles across LinkedIn and Public Resumes using
                Firecrawl-powered scraping. Filter results to Metro Manila region automatically.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">
                <svg width="18" height="18" fill="none" viewBox="0 0 24 24">
                    <path d="M9 12l2 2 4-4" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <circle cx="12" cy="12" r="9" stroke="white" stroke-width="2"/>
                </svg>
            </div>
            <div class="feature-title">Smart Deduplication</div>
            <div class="feature-desc">
                Three-layer duplicate detection — exact name match, profile URL match,
                and partial name similarity — ensures your database stays clean.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with f3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">
                <svg width="18" height="18" fill="none" viewBox="0 0 24 24">
                    <rect x="3" y="3" width="18" height="18" rx="2" stroke="white" stroke-width="2"/>
                    <path d="M9 9h6M9 12h6M9 15h4" stroke="white" stroke-width="2" stroke-linecap="round"/>
                </svg>
            </div>
            <div class="feature-title">Pipeline Management</div>
            <div class="feature-desc">
                Track candidates through New, Reviewed, Shortlisted, Rejected, and Hired
                stages. Export to Excel for reporting and collaboration.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Quick action buttons
    st.markdown('<div class="section-title">Quick Actions</div>', unsafe_allow_html=True)
    qa1, qa2, qa3, _ = st.columns([1, 1, 1, 2])
    with qa1:
        if st.button("Start Discovery", use_container_width=True):
            st.session_state.page = "Candidate Discovery"
            st.rerun()
    with qa2:
        if st.button("View Database", use_container_width=True):
            st.session_state.page = "Candidate Database"
            st.rerun()
    with qa3:
        if st.button("View Analytics", use_container_width=True):
            st.session_state.page = "Analytics"
            st.rerun()

    # Recent activity summary
    if total > 0:
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">Source Breakdown</div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">LinkedIn</div>
                <div class="stat-value">{by_src.get("LinkedIn", 0)}</div>
                <div class="stat-sub">profiles</div>
            </div>""", unsafe_allow_html=True)
        with s2:
            st.markdown(f"""
            <div class="stat-card" style="border-top-color:#FF6A00;">
                <div class="stat-label">Kalibrr</div>
                <div class="stat-value">{by_src.get("Kalibrr", 0)}</div>
                <div class="stat-sub">profiles</div>
            </div>""", unsafe_allow_html=True)
        with s3:
            st.markdown(f"""
            <div class="stat-card" style="border-top-color:#003A9B;">
                <div class="stat-label">Public Resumes</div>
                <div class="stat-value">{by_src.get("Resume", 0)}</div>
                <div class="stat-sub">profiles</div>
            </div>""", unsafe_allow_html=True)
        with s4:
            st.markdown(f"""
            <div class="stat-card" style="border-top-color:#33673B;">
                <div class="stat-label">Manual Entries</div>
                <div class="stat-value">{by_src.get("Manual", 0)}</div>
                <div class="stat-sub">records</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div class="app-footer">
        RARE Global Food — HR Intelligence Platform &nbsp;|&nbsp; Metro Manila, Philippines
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: CANDIDATE DISCOVERY (SCRAPER)
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Candidate Discovery":
    st.markdown('<div class="section-title">Candidate Discovery — Scrape Talent from Job Platforms</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="info-banner">
        Search for candidates by role across LinkedIn and Public Resumes — limited to
        Metro Manila / Philippines region. Results are automatically deduplicated before saving to the database.
        Each source can be toggled independently. The scraper uses multiple location terms per search
        to maximise coverage across BGC, Makati, Quezon City, Pasig, and more.
    </div>
    """, unsafe_allow_html=True)

    # Role input
    st.markdown('<div class="role-search-box">', unsafe_allow_html=True)
    st.markdown('<div class="source-title">Search Configuration</div>', unsafe_allow_html=True)

    col_role, col_btn = st.columns([3, 1])
    with col_role:
        role_input = st.text_input(
            "Target Role / Job Title",
            placeholder="e.g. Sales Executive, HR Manager, Operations Officer, Marketing Specialist",
            key="scrape_role",
            help="Enter any job title or role to search for candidates in Metro Manila, Philippines."
        )
    with col_btn:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    # Advanced scraper options
    with st.expander("Advanced Options"):
        adv1, adv2, adv3 = st.columns(3)
        with adv1:
            max_results_per_query = st.slider(
                "Results per query", min_value=3, max_value=10, value=5,
                help="How many results Firecrawl fetches per location/source combination."
            )
        with adv2:
            delay_seconds = st.slider(
                "Delay between queries (s)", min_value=0, max_value=5, value=1,
                help="Polite delay between API calls to avoid rate limiting."
            )
        with adv3:
            extra_locations = st.text_input(
                "Extra locations (comma-separated)",
                placeholder="e.g. Cebu, Davao",
                help="Add cities outside Metro Manila to broaden your search.",
            )

    # Source selection
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.65rem;letter-spacing:2px;color:#6B7068;text-transform:uppercase;font-weight:600;margin-bottom:10px;">Select Sources</div>', unsafe_allow_html=True)

    src_cols = st.columns(2)
    with src_cols[0]:
        st.markdown("""
        <div class="source-card">
            <div class="source-title">LinkedIn</div>
            <div class="source-desc">Professional profiles from LinkedIn.com/in — the most reliable
            source for career history, skills, and education.</div>
        </div>
        """, unsafe_allow_html=True)
        use_linkedin = st.checkbox("Include LinkedIn", value=True, key="src_li")

    with src_cols[1]:
        st.markdown("""
        <div class="source-card">
            <div class="source-title">Public Resumes</div>
            <div class="source-desc">Publicly posted PDF resumes and CVs from candidates
            in Metro Manila — broad pool across all industries.</div>
        </div>
        """, unsafe_allow_html=True)
        use_indeed = st.checkbox("Include Public Resumes", value=True, key="src_in")

    st.markdown("</div>", unsafe_allow_html=True)

    # Run scrape button
    selected_sources = []
    if use_linkedin:  selected_sources.append("LinkedIn")
    if use_indeed:    selected_sources.append("Resume")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    run_col, _ = st.columns([1, 3])
    with run_col:
        run_scrape = st.button("RUN DISCOVERY", use_container_width=True, key="run_scrape")

    if run_scrape:
        if not role_input.strip():
            st.markdown('<div class="alert-error">Please enter a role / job title to search for.</div>', unsafe_allow_html=True)
        elif not selected_sources:
            st.markdown('<div class="alert-warn">Please select at least one source platform.</div>', unsafe_allow_html=True)
        else:
            # Build extra locations list
            extra_locs = [l.strip() for l in extra_locations.split(",") if l.strip()] if extra_locations else []

            pb = st.progress(0, text=f"Starting discovery for '{role_input}' across {', '.join(selected_sources)}...")
            try:
                df = scrape_candidates(
                    role_input.strip(),
                    sources=selected_sources,
                    progress_bar=pb,
                    max_results=max_results_per_query,
                    delay=delay_seconds,
                    extra_locations=extra_locs,
                )
                if df is not None and not df.empty:
                    saved, dupes = save_candidates(df.to_dict("records"))
                    pb.progress(100, text="Discovery complete.")
                    st.session_state.last_scrape_results = df
                    st.session_state.last_scrape_role = role_input.strip()
                    st.markdown(
                        f'<div class="alert-success">Discovery complete — '
                        f'<strong>{saved}</strong> new candidates saved. '
                        f'<strong>{dupes}</strong> duplicates skipped.</div>',
                        unsafe_allow_html=True
                    )
                    st.rerun()
                else:
                    pb.progress(100, text="Done.")
                    st.markdown(
                        '<div class="alert-warn">No results found. Try a different role or broader location terms.</div>',
                        unsafe_allow_html=True
                    )
            except Exception as e:
                st.markdown(f'<div class="alert-error">Discovery failed: {e}</div>', unsafe_allow_html=True)

    # Show last scrape results preview
    if st.session_state.last_scrape_results is not None:
        df_prev = st.session_state.last_scrape_results
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        st.markdown(
            f'<div class="section-title">Last Discovery Results — {st.session_state.last_scrape_role} '
            f'({len(df_prev)} candidates)</div>',
            unsafe_allow_html=True
        )
        display_cols = [c for c in ["full_name", "role", "source_channel", "location", "skills", "degree", "profile_url"] if c in df_prev.columns]
        st.markdown(
            _candidates_html_table(df_prev[display_cols + [c for c in df_prev.columns if c not in display_cols]].head(30)),
            unsafe_allow_html=True
        )

        if st.button("View Full Database", key="goto_db"):
            st.session_state.page = "Candidate Database"
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: CANDIDATE DATABASE
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Candidate Database":
    st.markdown('<div class="section-title">Candidate Database</div>', unsafe_allow_html=True)

    # Filters
    with st.container():
        st.markdown('<div class="control-panel">', unsafe_allow_html=True)
        f1, f2, f3, f4 = st.columns([2, 1.5, 1.5, 1])
        with f1:
            role_filter = st.text_input("Filter by Role", placeholder="e.g. Sales Executive", key="db_role_filter")
        with f2:
            source_filter = st.selectbox("Source Platform", ["All", "LinkedIn", "Kalibrr", "Resume", "Manual"], key="db_src_filter")
        with f3:
            status_filter = st.selectbox("Status", ["All", "New", "Reviewed", "Shortlisted", "Rejected", "Hired"], key="db_status_filter")
        with f4:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            apply_filter = st.button("Apply Filters", use_container_width=True, key="apply_filters")
        st.markdown('</div>', unsafe_allow_html=True)

    df = get_candidates(
        role_filter=role_filter if role_filter else None,
        source_filter=source_filter,
        status_filter=status_filter,
    )
    total_in_db = get_candidate_count()

    if get_last_error():
        st.error(f"Database error: {get_last_error()}")

    st.markdown(
        f'<div style="font-size:0.78rem;color:#6B7068;letter-spacing:0.5px;margin-bottom:12px;">'
        f'TOTAL CANDIDATES IN DATABASE: <strong style="color:#1B2419;">{total_in_db}</strong></div>',
        unsafe_allow_html=True,
    )

    # Summary counts
    c1, c2, c3, c4, c5 = st.columns(5)
    statuses = ["New", "Reviewed", "Shortlisted", "Rejected", "Hired"]
    colors = ["#86000B", "#D4A017", "#33673B", "#6B7068", "#1B2419"]
    counters = [c1, c2, c3, c4, c5]
    status_counts = df["status"].value_counts().to_dict() if not df.empty and "status" in df.columns else {}
    for col, stat, color in zip(counters, statuses, colors):
        with col:
            st.markdown(f"""
            <div class="stat-card" style="border-top-color:{color};">
                <div class="stat-label">{stat}</div>
                <div class="stat-value" style="font-size:1.5rem;">{status_counts.get(stat, 0)}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    if df.empty:
        st.markdown("""
        <div style="text-align:center;padding:48px;background:#FFFFFF;border:1px solid #E8E3DB;border-radius:2px;">
            <div style="font-size:0.8rem;color:#6B7068;letter-spacing:1px;">
                No candidates found. Run a discovery to populate the database.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Export
        exp1, exp2, _ = st.columns([1, 1, 4])
        with exp1:
            excel_data = _to_excel(df)
            st.download_button(
                "EXPORT TO EXCEL",
                data=excel_data,
                file_name=f"hr_candidates_{date.today().isoformat()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="export_excel"
            )
        with exp2:
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "EXPORT CSV",
                data=csv_data,
                file_name=f"hr_candidates_{date.today().isoformat()}.csv",
                mime="text/csv",
                key="export_csv"
            )

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        st.markdown(f'<div style="font-size:0.72rem;color:#6B7068;margin-bottom:8px;">{len(df)} candidates</div>', unsafe_allow_html=True)
        st.markdown(_candidates_html_table(df), unsafe_allow_html=True)

        # Edit section
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">Update Candidate Status</div>', unsafe_allow_html=True)

        with st.container():
            st.markdown('<div class="control-panel">', unsafe_allow_html=True)
            name_options = ["— select —"] + [
                f"{row['full_name']} ({row.get('role','')}) — {row.get('source_channel','')}"
                for _, row in df.iterrows()
            ]
            selected_label = st.selectbox("Select Candidate", name_options, key="edit_select")

            if selected_label != "— select —":
                idx = name_options.index(selected_label) - 1
                sel_row = df.iloc[idx]
                cid = str(sel_row.get("id", ""))

                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    new_status = st.selectbox(
                        "Status",
                        ["New", "Reviewed", "Shortlisted", "Rejected", "Hired"],
                        index=["New", "Reviewed", "Shortlisted", "Rejected", "Hired"].index(
                            str(sel_row.get("status", "New") or "New")
                        ),
                        key="edit_status"
                    )
                    new_round = st.number_input("Round Number", min_value=1, max_value=10,
                                                value=int(sel_row.get("round_number", 1) or 1),
                                                key="edit_round")
                with ec2:
                    new_resume = st.text_input("Resume URL", value=str(sel_row.get("resume_url", "") or ""), key="edit_resume")
                    new_gpa = st.text_input("GPA / Percentage", value=str(sel_row.get("gpa_percentage", "") or ""), key="edit_gpa")
                with ec3:
                    new_degree = st.text_input("Degree", value=str(sel_row.get("degree", "") or ""), key="edit_degree")
                    new_degree_done = st.checkbox("Degree Completed", value=bool(sel_row.get("degree_completed", False)), key="edit_deg_done")

                sv1, sv2 = st.columns([1, 4])
                with sv1:
                    if st.button("SAVE CHANGES", key="save_edit"):
                        try:
                            update_candidate(cid, {
                                "status": new_status,
                                "round_number": new_round,
                                "resume_url": new_resume,
                                "gpa_percentage": new_gpa,
                                "degree": new_degree,
                                "degree_completed": new_degree_done,
                            })
                            st.markdown('<div class="alert-success">Candidate updated successfully.</div>', unsafe_allow_html=True)
                            st.rerun()
                        except Exception as ex:
                            st.markdown(f'<div class="alert-error">{ex}</div>', unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ADD MANUALLY
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Add Manually":
    st.markdown('<div class="section-title">Add Candidate Manually</div>', unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="control-panel">', unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        with m1:
            m_name     = st.text_input("Full Name *", key="m_name")
            m_role     = st.text_input("Role / Job Title *", key="m_role")
            m_profile  = st.text_input("Profile URL (LinkedIn/Kalibrr/Resume)", key="m_profile")
            m_resume   = st.text_input("Resume URL", key="m_resume")
            m_source   = st.selectbox("Source Channel", ["LinkedIn", "Kalibrr", "Resume", "Manual", "Referral"], key="m_source")
        with m2:
            m_location = st.text_input("Location", value="Metro Manila, Philippines", key="m_location")
            m_degree   = st.text_input("Degree / Qualification", key="m_degree")
            m_deg_done = st.checkbox("Degree Completed", value=True, key="m_deg_done")
            m_gpa      = st.text_input("GPA / Percentage", key="m_gpa")
            m_status   = st.selectbox("Status", ["New", "Reviewed", "Shortlisted", "Rejected", "Hired"], key="m_status")
        with m3:
            m_skills   = st.text_area("Skills (comma-separated)", placeholder="Sales, Leadership, CRM, Excel", height=100, key="m_skills")
            m_round    = st.number_input("Round Number", min_value=1, max_value=10, value=1, key="m_round")
            m_notes    = st.text_area("Notes", height=80, key="m_notes")

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        if st.button("SAVE CANDIDATE", key="save_manual"):
            if not m_name.strip() or not m_role.strip():
                st.markdown('<div class="alert-error">Full Name and Role are required fields.</div>', unsafe_allow_html=True)
            else:
                skills_list = [s.strip() for s in m_skills.split(",") if s.strip()] if m_skills else []
                record = {
                    "full_name": m_name.strip(),
                    "role": m_role.strip(),
                    "profile_url": m_profile.strip(),
                    "resume_url": m_resume.strip(),
                    "skills": skills_list,
                    "degree": m_degree.strip(),
                    "degree_completed": m_deg_done,
                    "gpa_percentage": m_gpa.strip(),
                    "source_channel": m_source,
                    "round_number": m_round,
                    "location": m_location.strip(),
                    "status": m_status,
                    "date_found": date.today().isoformat(),
                    "raw_data": {"notes": m_notes},
                }
                saved, dupes = save_candidates([record])
                if saved:
                    st.markdown('<div class="alert-success">Candidate saved successfully.</div>', unsafe_allow_html=True)
                    st.rerun()
                else:
                    st.markdown('<div class="alert-warn">Candidate already exists in the database (duplicate detected).</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "Analytics":
    st.markdown('<div class="section-title">Analytics Dashboard</div>', unsafe_allow_html=True)

    stats = get_stats()
    total = stats.get("total", 0)

    if total == 0:
        st.markdown("""
        <div style="text-align:center;padding:60px;background:#FFFFFF;border:1px solid #E8E3DB;border-radius:2px;">
            <div style="font-size:0.8rem;color:#6B7068;">
                No data yet. Run a discovery to start building your candidate database.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Top stats row
        a1, a2, a3, a4 = st.columns(4)
        with a1:
            st.markdown(f"""<div class="stat-card">
                <div class="stat-label">Total Candidates</div>
                <div class="stat-value">{total:,}</div>
                <div class="stat-sub">across all platforms</div>
            </div>""", unsafe_allow_html=True)
        with a2:
            by_status = stats.get("by_status", {})
            shortlisted = by_status.get("Shortlisted", 0)
            rate = round((shortlisted / total) * 100, 1) if total else 0
            st.markdown(f"""<div class="stat-card" style="border-top-color:#33673B;">
                <div class="stat-label">Shortlist Rate</div>
                <div class="stat-value">{rate}%</div>
                <div class="stat-sub">{shortlisted} shortlisted</div>
            </div>""", unsafe_allow_html=True)
        with a3:
            hired = by_status.get("Hired", 0)
            hire_rate = round((hired / total) * 100, 1) if total else 0
            st.markdown(f"""<div class="stat-card" style="border-top-color:#1B2419;">
                <div class="stat-label">Hire Rate</div>
                <div class="stat-value">{hire_rate}%</div>
                <div class="stat-sub">{hired} hired</div>
            </div>""", unsafe_allow_html=True)
        with a4:
            by_source = stats.get("by_source", {})
            top_src = max(by_source, key=by_source.get) if by_source else "—"
            st.markdown(f"""<div class="stat-card" style="border-top-color:#0A66C2;">
                <div class="stat-label">Top Source</div>
                <div class="stat-value" style="font-size:1.4rem;">{top_src}</div>
                <div class="stat-sub">{by_source.get(top_src, 0)} candidates</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

        # Source breakdown + Status breakdown
        col_src, col_stat = st.columns(2)

        with col_src:
            st.markdown('<div class="section-title">By Source Platform</div>', unsafe_allow_html=True)
            by_source = stats.get("by_source", {})
            src_colors = {"LinkedIn": "#0A66C2", "Kalibrr": "#FF6A00", "Resume": "#003A9B", "Manual": "#33673B"}
            for src, count in sorted(by_source.items(), key=lambda x: x[1], reverse=True):
                pct = round((count / total) * 100)
                color = src_colors.get(src, "#86000B")
                st.markdown(f"""
                <div style="margin-bottom:12px;">
                    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                        <span style="font-size:0.78rem;font-weight:600;color:#1B2419;">{src}</span>
                        <span style="font-size:0.78rem;color:#6B7068;">{count} ({pct}%)</span>
                    </div>
                    <div style="background:#F0EDE8;border-radius:2px;height:6px;overflow:hidden;">
                        <div style="background:{color};width:{pct}%;height:100%;border-radius:2px;"></div>
                    </div>
                </div>""", unsafe_allow_html=True)

        with col_stat:
            st.markdown('<div class="section-title">By Pipeline Status</div>', unsafe_allow_html=True)
            stat_colors = {
                "New": "#1A56DB", "Reviewed": "#D4A017", "Shortlisted": "#33673B",
                "Rejected": "#86000B", "Hired": "#1B2419"
            }
            by_status = stats.get("by_status", {})
            for stat_name, count in sorted(by_status.items(), key=lambda x: x[1], reverse=True):
                pct = round((count / total) * 100)
                color = stat_colors.get(stat_name, "#6B7068")
                st.markdown(f"""
                <div style="margin-bottom:12px;">
                    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                        <span style="font-size:0.78rem;font-weight:600;color:#1B2419;">{stat_name}</span>
                        <span style="font-size:0.78rem;color:#6B7068;">{count} ({pct}%)</span>
                    </div>
                    <div style="background:#F0EDE8;border-radius:2px;height:6px;overflow:hidden;">
                        <div style="background:{color};width:{pct}%;height:100%;border-radius:2px;"></div>
                    </div>
                </div>""", unsafe_allow_html=True)

        # Top roles
        by_role = stats.get("by_role", {})
        if by_role:
            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
            st.markdown('<div class="section-title">Top Searched Roles</div>', unsafe_allow_html=True)
            role_data = [(r, c) for r, c in sorted(by_role.items(), key=lambda x: x[1], reverse=True)[:8]]
            rmax = role_data[0][1] if role_data else 1
            for role_name, count in role_data:
                pct = round((count / rmax) * 100)
                st.markdown(f"""
                <div style="margin-bottom:10px;display:flex;align-items:center;gap:12px;">
                    <span style="font-size:0.78rem;color:#1B2419;min-width:200px;font-weight:500;">{role_name}</span>
                    <div style="flex:1;background:#F0EDE8;border-radius:2px;height:6px;">
                        <div style="background:#86000B;width:{pct}%;height:100%;border-radius:2px;"></div>
                    </div>
                    <span style="font-size:0.72rem;color:#6B7068;min-width:24px;">{count}</span>
                </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div class="app-footer">
        RARE Global Food — HR Intelligence Platform &nbsp;|&nbsp; Metro Manila, Philippines
    </div>
    """, unsafe_allow_html=True)

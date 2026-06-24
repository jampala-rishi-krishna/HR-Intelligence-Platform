def get_css() -> str:
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Reset & Base ─────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: #F7F4EF !important;
}

/* Hide Streamlit defaults */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Scrollbar ─────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #F0EDE8; }
::-webkit-scrollbar-thumb { background: #86000B; border-radius: 3px; }

/* ── Top Nav Bar ─────────────────────────────────────────────── */
.top-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #1B2419;
    padding: 0 32px;
    height: 60px;
    position: sticky;
    top: 0;
    z-index: 999;
    margin: -1rem -1rem 0 -1rem;
    border-bottom: 2px solid #86000B;
}
.nav-logo {
    display: flex;
    flex-direction: column;
    line-height: 1;
}
.nav-logo-rare {
    font-size: 1.4rem;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 4px;
}
.nav-logo-sub {
    font-size: 0.52rem;
    color: #86000B;
    letter-spacing: 3px;
    font-weight: 600;
    text-transform: uppercase;
}
.nav-tagline {
    font-size: 0.72rem;
    color: #A0A89E;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: 500;
}
.nav-user {
    font-size: 0.72rem;
    color: #A0A89E;
    letter-spacing: 1px;
}

/* ── Sidebar ─────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: #1B2419 !important;
    border-right: 1px solid #2C3A2A !important;
    min-width: 230px !important;
    max-width: 230px !important;
}
[data-testid="stSidebar"] .stMarkdown { color: #FFFFFF; }

.sidebar-section {
    padding: 6px 0 2px 0;
    font-size: 0.55rem;
    letter-spacing: 3px;
    color: #86000B;
    text-transform: uppercase;
    font-weight: 700;
    border-top: 1px solid #2C3A2A;
    margin-top: 8px;
    margin-bottom: 4px;
}

/* ── Sidebar Buttons ─────────────────────────────────────────── */
[data-testid="stSidebar"] .stButton button {
    background: transparent !important;
    border: 1px solid #2C3A2A !important;
    color: #C8CFC6 !important;
    text-align: left !important;
    padding: 8px 12px !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.5px !important;
    border-radius: 2px !important;
    width: 100% !important;
    transition: all 0.15s ease !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: #86000B !important;
    border-color: #86000B !important;
    color: #FFFFFF !important;
}

/* ── Main Buttons ────────────────────────────────────────────── */
.stButton > button {
    background: #86000B !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 2px !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    padding: 10px 20px !important;
    transition: all 0.2s ease !important;
    font-family: 'Inter', sans-serif !important;
}
.stButton > button:hover {
    background: #6A0009 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(134,0,11,0.25) !important;
}
.stButton > button:active {
    transform: translateY(0);
}

/* ── Section Titles ──────────────────────────────────────────── */
.section-title {
    font-size: 0.6rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: #86000B;
    font-weight: 700;
    border-bottom: 1px solid #E0DAD0;
    padding-bottom: 10px;
    margin-bottom: 20px;
}

/* ── Stat Cards ──────────────────────────────────────────────── */
.stat-card {
    background: #FFFFFF;
    border: 1px solid #E8E3DB;
    border-top: 3px solid #86000B;
    padding: 20px 20px 16px 20px;
    border-radius: 2px;
}
.stat-label {
    font-size: 0.58rem;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: #6B7068;
    font-weight: 600;
    margin-bottom: 6px;
}
.stat-value {
    font-size: 2rem;
    font-weight: 800;
    color: #1B2419;
    line-height: 1;
}
.stat-sub {
    font-size: 0.7rem;
    color: #6B7068;
    margin-top: 4px;
}

/* ── Source Cards ────────────────────────────────────────────── */
.source-card {
    background: #FFFFFF;
    border: 1px solid #E8E3DB;
    padding: 16px;
    border-radius: 2px;
    min-height: 90px;
    margin-bottom: 8px;
}
.source-title {
    font-size: 0.6rem;
    letter-spacing: 2.5px;
    font-weight: 700;
    color: #1B2419;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.source-desc {
    font-size: 0.75rem;
    color: #6B7068;
    line-height: 1.5;
}
.source-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 2px;
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.badge-linkedin { background: #0A66C2; color: #FFFFFF; }
.badge-jobstreet { background: #FF6A00; color: #FFFFFF; }
.badge-indeed { background: #003A9B; color: #FFFFFF; }

/* ── Control Panel ───────────────────────────────────────────── */
.control-panel {
    background: #FFFFFF;
    border: 1px solid #E8E3DB;
    padding: 20px;
    border-radius: 2px;
    margin-bottom: 16px;
}

/* ── Info Banner ─────────────────────────────────────────────── */
.info-banner {
    background: #F0EDE8;
    border-left: 3px solid #86000B;
    padding: 12px 16px;
    font-size: 0.78rem;
    color: #3A3A3A;
    border-radius: 0 2px 2px 0;
    margin-bottom: 16px;
    line-height: 1.5;
}

/* ── Alerts ──────────────────────────────────────────────────── */
.alert-success {
    background: #EFF7F2;
    border: 1px solid #33673B;
    border-left: 3px solid #33673B;
    color: #1B4D24;
    padding: 10px 14px;
    border-radius: 2px;
    font-size: 0.78rem;
    margin: 8px 0;
}
.alert-error {
    background: #FFF0F0;
    border: 1px solid #86000B;
    border-left: 3px solid #86000B;
    color: #86000B;
    padding: 10px 14px;
    border-radius: 2px;
    font-size: 0.78rem;
    margin: 8px 0;
}
.alert-warn {
    background: #FFFBF0;
    border: 1px solid #D4A017;
    border-left: 3px solid #D4A017;
    color: #7A5C00;
    padding: 10px 14px;
    border-radius: 2px;
    font-size: 0.78rem;
    margin: 8px 0;
}

/* ── Inputs ──────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stSelectbox > div > div > div,
.stTextArea > div > div > textarea,
.stMultiSelect > div > div > div {
    border: 1px solid #D8D3CC !important;
    border-radius: 2px !important;
    font-size: 0.82rem !important;
    font-family: 'Inter', sans-serif !important;
    background: #FFFFFF !important;
    color: #1B2419 !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #86000B !important;
    box-shadow: 0 0 0 2px rgba(134,0,11,0.1) !important;
}

/* ── Progress Bar ────────────────────────────────────────────── */
.stProgress > div > div > div > div {
    background: #86000B !important;
}

/* ── Tables ──────────────────────────────────────────────────── */
.dataframe { font-size: 0.78rem !important; }

/* ── Home Page ───────────────────────────────────────────────── */
.home-hero {
    background: linear-gradient(135deg, #1B2419 0%, #2C3A2A 100%);
    padding: 60px 40px;
    border-radius: 2px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.home-hero::before {
    content: '';
    position: absolute;
    top: 0; right: 0;
    width: 200px; height: 100%;
    background: rgba(134,0,11,0.08);
    clip-path: polygon(40% 0%, 100% 0%, 100% 100%, 0% 100%);
}
.hero-eyebrow {
    font-size: 0.6rem;
    letter-spacing: 4px;
    color: #86000B;
    text-transform: uppercase;
    font-weight: 700;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
}
.hero-eyebrow::before {
    content: '';
    display: inline-block;
    width: 30px;
    height: 2px;
    background: #86000B;
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.15;
    margin-bottom: 16px;
}
.hero-title span { color: #86000B; }
.hero-desc {
    font-size: 0.88rem;
    color: #A0A89E;
    line-height: 1.7;
    max-width: 520px;
    margin-bottom: 28px;
}
.hero-stats {
    display: flex;
    gap: 32px;
    flex-wrap: wrap;
}
.hero-stat-item { text-align: left; }
.hero-stat-num {
    font-size: 1.6rem;
    font-weight: 800;
    color: #FFFFFF;
}
.hero-stat-label {
    font-size: 0.62rem;
    color: #6B7068;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

/* Feature cards on home page */
.feature-card {
    background: #FFFFFF;
    border: 1px solid #E8E3DB;
    padding: 24px;
    border-radius: 2px;
    height: 100%;
    transition: border-color 0.2s ease;
}
.feature-card:hover {
    border-color: #86000B;
}
.feature-icon {
    width: 36px;
    height: 36px;
    background: #86000B;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 14px;
    border-radius: 2px;
}
.feature-title {
    font-size: 0.85rem;
    font-weight: 700;
    color: #1B2419;
    margin-bottom: 8px;
    letter-spacing: 0.3px;
}
.feature-desc {
    font-size: 0.75rem;
    color: #6B7068;
    line-height: 1.6;
}

/* ══════════════════════════════════════════════════════════════
   LOGIN PAGE — Full 50/50 Split (overrides Streamlit layout)
   ══════════════════════════════════════════════════════════════ */

/* When login is showing, make the app full-screen with no padding */
body[data-login="true"] .stApp,
.login-fullscreen-wrap .stApp {
    padding: 0 !important;
}

/* Full-screen login split container */
.login-split {
    display: flex;
    min-height: 100vh;
    width: 100%;
    position: fixed;
    top: 0;
    left: 0;
    z-index: 9999;
    font-family: 'Inter', sans-serif;
}

/* LEFT PANEL */
.login-left {
    flex: 1;
    background: #86000B;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 56px 52px;
    position: relative;
    overflow: hidden;
}

/* Decorative food-pattern overlay on left */
.login-left::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background:
        radial-gradient(circle at 20% 20%, rgba(255,255,255,0.04) 0%, transparent 50%),
        radial-gradient(circle at 80% 80%, rgba(0,0,0,0.2) 0%, transparent 50%);
    pointer-events: none;
}

/* Decorative dot grid on left */
.login-left::after {
    content: '';
    position: absolute;
    top: 40px; right: 40px;
    width: 120px; height: 120px;
    background-image: radial-gradient(circle, rgba(255,255,255,0.15) 1px, transparent 1px);
    background-size: 14px 14px;
    pointer-events: none;
}

.login-left-content {
    position: relative;
    z-index: 2;
}

.login-left-eyebrow {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 0.6rem;
    letter-spacing: 4px;
    color: rgba(255,255,255,0.6);
    text-transform: uppercase;
    font-weight: 600;
    margin-bottom: 24px;
}
.login-left-eyebrow::before {
    content: '';
    display: block;
    width: 28px;
    height: 1px;
    background: rgba(255,255,255,0.4);
}

.login-left-heading {
    font-size: 2.8rem;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.15;
    margin-bottom: 20px;
    letter-spacing: -0.5px;
}
.login-left-heading em {
    font-style: normal;
    color: rgba(255,235,206,0.9);
}

.login-left-sub {
    font-size: 0.875rem;
    color: rgba(255,255,255,0.65);
    line-height: 1.7;
    max-width: 380px;
    margin-bottom: 44px;
}

.login-stats-row {
    display: flex;
    gap: 0;
    border-top: 1px solid rgba(255,255,255,0.15);
    padding-top: 28px;
}
.login-stat {
    flex: 1;
    padding-right: 24px;
    border-right: 1px solid rgba(255,255,255,0.12);
    margin-right: 24px;
}
.login-stat:last-child {
    border-right: none;
    margin-right: 0;
    padding-right: 0;
}
.login-stat-num {
    font-size: 1.6rem;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.5px;
    line-height: 1;
    margin-bottom: 4px;
}
.login-stat-label {
    font-size: 0.58rem;
    color: rgba(255,255,255,0.45);
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: 600;
}

/* Floating food icons on left — decorative */
.login-food-icon {
    position: absolute;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.6rem;
}

/* RIGHT PANEL */
.login-right {
    flex: 1;
    background: #FFEBCE;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px 52px;
    position: relative;
    overflow: hidden;
}

/* Subtle pattern on right */
.login-right::before {
    content: '';
    position: absolute;
    bottom: -60px; right: -60px;
    width: 280px; height: 280px;
    border-radius: 50%;
    background: rgba(134,0,11,0.05);
    pointer-events: none;
}
.login-right::after {
    content: '';
    position: absolute;
    top: -40px; left: -40px;
    width: 180px; height: 180px;
    border-radius: 50%;
    background: rgba(27,36,25,0.04);
    pointer-events: none;
}

.login-card {
    background: #FFFFFF;
    border-radius: 6px;
    box-shadow: 0 8px 40px rgba(27,36,25,0.12), 0 2px 8px rgba(27,36,25,0.06);
    padding: 44px 40px;
    width: 100%;
    max-width: 400px;
    position: relative;
    z-index: 2;
}

.login-card-logo {
    text-align: center;
    margin-bottom: 32px;
}
.login-card-logo-box {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
}
.login-logo-rare {
    font-size: 2rem;
    font-weight: 800;
    color: #86000B;
    letter-spacing: 8px;
    line-height: 1;
}
.login-logo-underline {
    width: 100%;
    height: 2px;
    background: #86000B;
    margin: 2px 0;
}
.login-logo-sub {
    font-size: 0.5rem;
    color: #86000B;
    letter-spacing: 4px;
    font-weight: 700;
    text-transform: uppercase;
}

.login-card-divider {
    width: 40px;
    height: 1px;
    background: #E0DAD0;
    margin: 0 auto 28px auto;
}

.login-card-heading {
    font-size: 1.4rem;
    font-weight: 800;
    color: #1B2419;
    text-align: center;
    margin-bottom: 4px;
    letter-spacing: -0.3px;
}

.login-card-subtext {
    font-size: 0.75rem;
    color: #6B7068;
    text-align: center;
    margin-bottom: 28px;
    letter-spacing: 0.2px;
}

/* Trust badges at bottom of right panel */
.login-trust-row {
    display: flex;
    gap: 16px;
    justify-content: center;
    margin-top: 28px;
    position: relative;
    z-index: 2;
}
.login-trust-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.62rem;
    color: #6B7068;
    letter-spacing: 0.5px;
}
.login-trust-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #33673B;
    flex-shrink: 0;
}

/* ── Status Badges ───────────────────────────────────────────── */
.status-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 2px;
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.status-new       { background: #EBF3FF; color: #1A56DB; }
.status-reviewed  { background: #FFF3CD; color: #856404; }
.status-shortlisted { background: #D4EDDA; color: #1B5E20; }
.status-rejected  { background: #F8D7DA; color: #842029; }
.status-hired     { background: #1B2419; color: #FFFFFF; }

/* ── Candidate Table ─────────────────────────────────────────── */
.cand-table-wrap {
    overflow-x: auto;
    border: 1px solid #E8E3DB;
    border-radius: 2px;
    background: #FFFFFF;
}
.cand-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
}
.cand-table th {
    background: #1B2419;
    color: #FFFFFF;
    padding: 10px 12px;
    font-size: 0.58rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    text-align: left;
    white-space: nowrap;
}
.cand-table td {
    padding: 10px 12px;
    border-bottom: 1px solid #F0EDE8;
    vertical-align: top;
    color: #1B2419;
}
.cand-table tr:nth-child(even) td { background: #FAFAF8; }
.cand-table tr:hover td { background: #F5F1EB; }
.cand-table a {
    color: #86000B;
    text-decoration: none;
    font-weight: 500;
}
.cand-table a:hover { text-decoration: underline; }

/* ── Role Search Box ─────────────────────────────────────────── */
.role-search-box {
    background: #FFFFFF;
    border: 2px solid #E8E3DB;
    border-radius: 2px;
    padding: 24px;
    margin-bottom: 20px;
    transition: border-color 0.2s ease;
}
.role-search-box:focus-within {
    border-color: #86000B;
}

/* ── Expanders ───────────────────────────────────────────────── */
.streamlit-expanderHeader {
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 1px !important;
    color: #1B2419 !important;
}

/* ── Select Boxes ────────────────────────────────────────────── */
[data-baseweb="select"] {
    font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important;
}

/* ── Column gap fix ──────────────────────────────────────────── */
[data-testid="column"] { padding: 0 6px !important; }

/* ── Footer ──────────────────────────────────────────────────── */
.app-footer {
    text-align: center;
    padding: 24px 0 12px 0;
    font-size: 0.65rem;
    color: #A0A89E;
    letter-spacing: 1px;
    border-top: 1px solid #E8E3DB;
    margin-top: 40px;
}

/* ── Login page — hide streamlit scaffolding entirely ─────────── */
.login-page-active [data-testid="stSidebar"],
.login-page-active [data-testid="stHeader"],
.login-page-active .top-nav {
    display: none !important;
}
.login-page-active .main .block-container {
    padding: 0 !important;
    max-width: 100% !important;
}
.login-page-active .stApp {
    background: transparent !important;
}
</style>
"""

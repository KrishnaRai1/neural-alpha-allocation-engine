"""
Shared visual system for the research terminal.

Colour values come from the validated reference palette (dark steps, dark
surface #1a1a19). Categorical hues are assigned in fixed slot order and never
cycled; scatter/all-pairs forms use only the first three slots, which are the
ones that clear the all-pairs CVD floor.
"""
from __future__ import annotations

import plotly.graph_objects as go

# ---------------------------------------------------------------- palette
SURFACE = "#1a1a19"
PLANE = "#0d0d0d"
INK = "#ffffff"
INK_2 = "#c3c2b7"
MUTED = "#898781"
GRID = "#2c2c2a"
AXIS = "#383835"
BORDER = "rgba(255,255,255,0.10)"

# fixed categorical order — adjacent-safe in dark mode
SERIES = ["#3987e5", "#d95926", "#199e70", "#c98500",
          "#d55181", "#008300", "#9085e9", "#e66767"]
SERIES_SAFE3 = SERIES[:3]

GOOD = "#0ca30c"
WARN = "#fab219"
SERIOUS = "#ec835a"
CRITICAL = "#d03b3b"

SEQ_BLUE = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
DIVERGING = [[0.0, "#184f95"], [0.5, "#383835"], [1.0, "#d03b3b"]]

FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
MONO = 'ui-monospace, "Cascadia Code", Menlo, Consolas, monospace'


# ---------------------------------------------------------------- css
_CSS = """
<style>
html, body, [class*="css"] { font-family: __FONT__; }
.stApp { background: __PLANE__; }
/* ======== ULTRA-PREMIUM QUANT TERMINAL SIDEBAR ======== */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #10131b 0%, #0c0e14 45%, #08090e 100%) !important;
  border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
  box-shadow: 6px 0 28px rgba(0, 0, 0, 0.5) !important;
}
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
  padding-top: 2.3rem !important;
  padding-left: 1.05rem !important;
  padding-right: 1.05rem !important;
}

/* Custom sleek sidebar scrollbar */
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"]::-webkit-scrollbar {
  width: 4px;
}
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"]::-webkit-scrollbar-track {
  background: transparent;
}
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"]::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.12);
  border-radius: 4px;
}
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"]::-webkit-scrollbar-thumb:hover {
  background: rgba(57, 135, 229, 0.45);
}

/* Sidebar Brand Card */
.sb-brand-card {
  background: linear-gradient(145deg, rgba(22, 29, 44, 0.90) 0%, rgba(13, 16, 26, 0.85) 100%);
  border: 1px solid rgba(88, 166, 255, 0.24);
  border-radius: 12px;
  padding: 13px 14px;
  margin-bottom: 18px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
}
.sb-brand-card::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 2px;
  background: linear-gradient(90deg, #3987e5 0%, #199e70 50%, #d95926 100%);
}
.sb-brand-top {
  display: flex;
  align-items: center;
  gap: 10px;
}
.sb-brand-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, rgba(57, 135, 229, 0.35) 0%, rgba(25, 158, 112, 0.25) 100%);
  border: 1px solid rgba(88, 166, 255, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #ffffff;
  flex-shrink: 0;
  box-shadow: 0 0 12px rgba(57, 135, 229, 0.35);
}
.sb-brand-title {
  font-size: 14.5px;
  font-weight: 750;
  color: #ffffff !important;
  letter-spacing: -0.015em;
  line-height: 1.15;
}
.sb-brand-sub {
  font-size: 10px;
  color: #8b949e !important;
  font-weight: 500;
  letter-spacing: 0.02em;
  margin-top: 2px;
}
.sb-status-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}
.sb-live-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 2.5px 7px;
  border-radius: 12px;
  background: rgba(12, 163, 12, 0.12);
  border: 1px solid rgba(12, 163, 12, 0.35);
  font-size: 9px;
  font-weight: 750;
  color: #38d39f !important;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.sb-pulse-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #0ca30c;
  box-shadow: 0 0 8px #0ca30c;
  animation: sbPulse 2.2s infinite;
}
@keyframes sbPulse {
  0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(12, 163, 12, 0.7); }
  70% { transform: scale(1); box-shadow: 0 0 0 5px rgba(12, 163, 12, 0); }
  100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(12, 163, 12, 0); }
}
.sb-ver-tag {
  font-family: ui-monospace, Menlo, Consolas, monospace;
  font-size: 9.5px;
  color: #6e7681 !important;
  font-weight: 600;
}

/* Sidebar Section Headers */
.sb-sec-header {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #6e7681 !important;
  margin: 18px 0 9px 3px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.sb-sec-badge {
  font-size: 8.5px;
  font-weight: 700;
  color: #58a6ff !important;
  background: rgba(56, 139, 253, 0.12);
  border: 1px solid rgba(56, 139, 253, 0.28);
  border-radius: 4px;
  padding: 1px 5px;
  letter-spacing: 0.08em;
}

/* Sidebar Navigation Radio Transform */
div[data-testid="stRadio"] {
  width: 100% !important;
}
div[data-testid="stRadio"] [role="radiogroup"],
div[data-testid="stRadio"] [data-baseweb="radio-group"] {
  gap: 5px !important;
  display: flex !important;
  flex-direction: column !important;
}

/* Hide widget label (Section) */
div[data-testid="stRadio"] > label,
div[data-testid="stRadio"] label[data-testid="stWidgetLabel"] {
  display: none !important;
}

/* Hide default circular radio input inside data-baseweb="radio" */
div[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {
  display: none !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] div[data-testid="stMarkdownContainer"] {
  width: 100% !important;
}

/* Button style for navigation label */
div[data-testid="stRadio"] label[data-baseweb="radio"] {
  background: rgba(255, 255, 255, 0.025) !important;
  border: 1px solid rgba(255, 255, 255, 0.06) !important;
  border-radius: 8px !important;
  padding: 8px 12px !important;
  margin: 0 0 5px 0 !important;
  width: 100% !important;
  cursor: pointer !important;
  transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1) !important;
  display: flex !important;
  align-items: center !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"]:hover {
  background: rgba(255, 255, 255, 0.065) !important;
  border-color: rgba(255, 255, 255, 0.15) !important;
  transform: translateX(2px) !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] div[data-testid="stMarkdownContainer"] p {
  font-size: 12.5px !important;
  font-weight: 550 !important;
  color: #8b949e !important;
  margin: 0 !important;
  letter-spacing: 0.01em !important;
  transition: color 0.18s ease !important;
}

/* Active / Selected Nav Item */
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
  background: linear-gradient(90deg, rgba(57, 135, 229, 0.18) 0%, rgba(57, 135, 229, 0.04) 100%) !important;
  border: 1px solid rgba(57, 135, 229, 0.45) !important;
  border-left: 3.5px solid #3987e5 !important;
  box-shadow: 0 2px 12px rgba(57, 135, 229, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) div[data-testid="stMarkdownContainer"] p {
  color: #ffffff !important;
  font-weight: 650 !important;
}

/* ======== LAB INTERACTIVE BACKTEST STATION ======== */
div[data-testid="stPills"] {
  gap: 8px !important;
  margin-bottom: 14px !important;
}
div[data-testid="stPills"] button {
  background: rgba(22, 27, 38, 0.75) !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  border-radius: 20px !important;
  padding: 6px 18px !important;
  font-size: 12px !important;
  font-weight: 600 !important;
  color: #c9d1d9 !important;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
div[data-testid="stPills"] button:hover {
  border-color: rgba(88, 166, 255, 0.45) !important;
  background: rgba(30, 38, 54, 0.95) !important;
  color: #ffffff !important;
}
div[data-testid="stPills"] button[aria-checked="true"],
div[data-testid="stPills"] button[data-checked="true"] {
  background: linear-gradient(135deg, rgba(57, 135, 229, 0.35) 0%, rgba(25, 158, 112, 0.22) 100%) !important;
  border-color: #3987e5 !important;
  color: #ffffff !important;
  box-shadow: 0 0 14px rgba(57, 135, 229, 0.32) !important;
}

div[data-testid="stVerticalBlockBorderWrapper"],
.lab-card {
  background: linear-gradient(165deg, #131722 0%, #0c0e15 100%) !important;
  border: 1px solid rgba(88, 166, 255, 0.25) !important;
  border-radius: 12px !important;
  padding: 18px 22px 16px 22px !important;
  margin: 10px 0 20px 0 !important;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.07) !important;
  position: relative !important;
  overflow: hidden !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]::before,
.lab-card::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 2.5px;
  background: linear-gradient(90deg, #3987e5 0%, #199e70 50%, #d95926 100%);
  z-index: 1;
}
.lab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 16px;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
.lab-header-title {
  font-size: 11.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #c9d1d9;
  display: flex;
  align-items: center;
  gap: 8px;
}
.lab-col-header {
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  padding-bottom: 6px;
  margin-bottom: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  align-items: center;
  gap: 6px;
}
.lab-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  font-size: 11.5px;
}
div[data-testid="stSlider"] {
  padding-top: 2px !important;
  margin-bottom: 10px !important;
}
div[data-testid="stSlider"] label p,
div[data-testid="stSelectbox"] label p {
  font-size: 11.5px !important;
  font-weight: 600 !important;
  color: #c3c2b7 !important;
}

/* Elegant Sidebar Divider */
.sb-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.10), transparent);
  margin: 16px 0;
}

/* Sidebar Risk Tier Cards */
.sb-tier-card {
  background: linear-gradient(145deg, rgba(20, 25, 36, 0.80) 0%, rgba(13, 16, 24, 0.70) 100%);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-left: 3.5px solid var(--tier-col, #3987e5);
  border-radius: 9px;
  padding: 9px 12px;
  margin-bottom: 7px;
  transition: all 0.2s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
}
.sb-tier-card:hover {
  background: linear-gradient(145deg, rgba(26, 33, 48, 0.90) 0%, rgba(17, 21, 32, 0.80) 100%);
  border-color: rgba(255, 255, 255, 0.14);
  transform: translateY(-1px);
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
}
.sb-tier-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.sb-tier-name {
  font-size: 12.2px;
  font-weight: 700;
  color: #ffffff !important;
  letter-spacing: -0.01em;
}
.sb-tier-sharpe {
  font-size: 9.5px;
  font-weight: 700;
  font-family: ui-monospace, Menlo, Consolas, monospace;
  color: #ffd54f !important;
  background: rgba(250, 178, 25, 0.12);
  border: 1px solid rgba(250, 178, 25, 0.32);
  padding: 1px 6px;
  border-radius: 4px;
}
.sb-tier-metrics {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 10.5px;
  color: #8b949e !important;
}
.sb-tier-return {
  color: #38d39f !important;
  font-weight: 650;
  font-family: ui-monospace, Menlo, Consolas, monospace;
}
.sb-tier-dot {
  font-size: 8px;
  color: #484f58;
}

/* Sidebar Engine Specification Card */
.sb-spec-card {
  background: rgba(16, 20, 29, 0.65);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 9px;
  padding: 11px 12px;
  margin-top: 8px;
}
.sb-spec-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 3.5px 0;
  font-size: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}
.sb-spec-row:last-child {
  border-bottom: none;
}
.sb-spec-k {
  color: #6e7681 !important;
  font-weight: 550;
}
.sb-spec-v {
  color: #c9d1d9 !important;
  font-weight: 600;
  font-family: ui-monospace, Menlo, Consolas, monospace;
}
.sb-audit-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-top: 9px;
  padding: 5px 8px;
  background: rgba(57, 135, 229, 0.08);
  border: 1px solid rgba(57, 135, 229, 0.28);
  border-radius: 6px;
  font-size: 8.5px;
  font-weight: 750;
  letter-spacing: 0.07em;
  color: #79c0ff !important;
  text-transform: uppercase;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
div[data-testid="stDecoration"] { display: none !important; }

/* Keep sidebar toggle button visible and styled when collapsed */
header[data-testid="stHeader"] {
  background: transparent !important;
  pointer-events: none !important;
  z-index: 100000 !important;
}
header[data-testid="stHeader"] * {
  pointer-events: auto !important;
}

/* Streamlit 1.65+ expand sidebar button & legacy fallback controls */
button[data-testid="stExpandSidebarButton"],
div[data-testid="stSidebarCollapsedControl"],
button[data-testid="stSidebarCollapsedControl"],
div[data-testid="collapsedControl"] {
  visibility: visible !important;
  opacity: 1 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  position: fixed !important;
  top: 14px !important;
  left: 14px !important;
  width: 38px !important;
  height: 38px !important;
  background: #141824 !important;
  border: 1px solid rgba(88, 166, 255, 0.5) !important;
  border-radius: 8px !important;
  color: #79c0ff !important;
  cursor: pointer !important;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.65), 0 0 10px rgba(57, 135, 229, 0.3) !important;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
  z-index: 9999999 !important;
}
button[data-testid="stExpandSidebarButton"]:hover,
div[data-testid="stSidebarCollapsedControl"]:hover,
button[data-testid="stSidebarCollapsedControl"]:hover,
div[data-testid="collapsedControl"]:hover {
  background: #1c2333 !important;
  border-color: #58a6ff !important;
  color: #ffffff !important;
  box-shadow: 0 6px 22px rgba(57, 135, 229, 0.45) !important;
  transform: scale(1.06) !important;
}
button[data-testid="stExpandSidebarButton"] svg,
button[data-testid="stExpandSidebarButton"] span,
button[data-testid="stExpandSidebarButton"] i {
  color: #79c0ff !important;
  fill: #79c0ff !important;
  font-size: 20px !important;
}
button[data-testid="stExpandSidebarButton"]:hover svg,
button[data-testid="stExpandSidebarButton"]:hover span,
button[data-testid="stExpandSidebarButton"]:hover i {
  color: #ffffff !important;
  fill: #ffffff !important;
}

/* Ensure the collapse button inside the sidebar is always clean and visible */
div[data-testid="stSidebarCollapseButton"] {
  opacity: 0.85 !important;
  transition: opacity 0.2s ease !important;
}
div[data-testid="stSidebarCollapseButton"]:hover {
  opacity: 1 !important;
}
div[data-testid="stSidebarCollapseButton"] button {
  background: rgba(255, 255, 255, 0.05) !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  border-radius: 6px !important;
  color: #c9d1d9 !important;
}
div[data-testid="stSidebarCollapseButton"] button:hover {
  background: rgba(57, 135, 229, 0.2) !important;
  border-color: #3987e5 !important;
  color: #ffffff !important;
}

/* ---- Daily Signals Control Strip & Buttons ---- */
.sig-ctrl-strip {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  background: rgba(22, 27, 38, 0.65);
  border: 1px solid rgba(88, 166, 255, 0.2);
  border-radius: 9px;
  padding: 10px 16px;
  font-size: 11.5px;
  letter-spacing: 0.03em;
  backdrop-filter: blur(10px);
  min-height: 42px;
}
.sig-pulse-wrap {
  display: flex;
  align-items: center;
  gap: 7px;
}
.sig-pulse-dot {
  width: 7px;
  height: 7px;
  background-color: #3fb950;
  border-radius: 50%;
  box-shadow: 0 0 8px rgba(63, 185, 80, 0.7);
  animation: sigPulse 2s infinite ease-in-out;
}
@keyframes sigPulse {
  0% { transform: scale(0.95); opacity: 0.8; }
  50% { transform: scale(1.3); opacity: 1; box-shadow: 0 0 12px rgba(63, 185, 80, 0.9); }
  100% { transform: scale(0.95); opacity: 0.8; }
}
.sig-pulse-title {
  color: #3fb950;
  font-weight: 750;
  font-size: 10.5px;
  letter-spacing: 0.08em;
}
.sig-ctrl-sep {
  color: rgba(255, 255, 255, 0.18);
}
.sig-ctrl-item {
  color: #8b949e;
}
.sig-ctrl-item strong {
  color: #c9d1d9;
  font-weight: 600;
}

/* Institutional Button Styling */
div[data-testid="stButton"] > button {
  background: linear-gradient(180deg, #1f2736 0%, #161c28 100%) !important;
  border: 1px solid rgba(88, 166, 255, 0.35) !important;
  color: #c9d1d9 !important;
  font-weight: 600 !important;
  font-size: 12px !important;
  letter-spacing: 0.03em !important;
  border-radius: 8px !important;
  padding: 8px 16px !important;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35) !important;
}
div[data-testid="stButton"] > button:hover {
  background: linear-gradient(180deg, #25334a 0%, #1c2538 100%) !important;
  border-color: #58a6ff !important;
  color: #ffffff !important;
  box-shadow: 0 0 14px rgba(57, 135, 229, 0.35) !important;
  transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button:active {
  transform: translateY(0px) !important;
}
.block-container { padding-top: 1.5rem; max-width: 1560px; }

h1, h2, h3, h4 { color: __INK__; letter-spacing: -0.015em; font-weight: 650; }
h1 { font-size: 1.9rem; }
p, li, span, div { color: __INK2__; }

/* ---- eyebrow + section head ---- */
.eyebrow {
  font-size: 10.5px; font-weight: 700; letter-spacing: .14em;
  text-transform: uppercase; color: __MUTED__; margin: 0 0 7px 0;
}
.sec-head {
  display: flex; align-items: baseline; gap: 13px;
  border-bottom: 1px solid __BORDER__; padding-bottom: 10px; margin: 22px 0 18px 0;
}
.sec-head .t { font-size: 1.22rem; font-weight: 650; color: __INK__; }
.sec-head .s { font-size: 12.5px; color: __MUTED__; }

/* ---- hero ---- */
.hero {
  background:
    radial-gradient(900px 300px at 7% -35%, rgba(57,135,229,.17), transparent 70%),
    radial-gradient(760px 280px at 88% -45%, rgba(25,158,112,.12), transparent 70%),
    linear-gradient(180deg, #1d1d1c 0%, #161615 100%);
  border: 1px solid __BORDER__; border-radius: 14px;
  padding: 27px 31px; margin-bottom: 20px;
}
.hero h1 { font-size: 2.1rem; margin: 0 0 9px 0; letter-spacing: -.026em; line-height: 1.11; }
.hero .sub { font-size: 14px; color: __INK2__; line-height: 1.64; max-width: 1030px; }

/* ---- cards ---- */
.card {
  background: __SURFACE__; border: 1px solid __BORDER__; border-radius: 11px;
  padding: 17px 19px; margin-bottom: 14px;
}

/* ---- stat tiles ---- */
.tiles { display: grid; gap: 11px; margin-bottom: 8px; }
.tile {
  background: linear-gradient(170deg, #1f1f1e 0%, #191918 100%);
  border: 1px solid __BORDER__; border-radius: 11px;
  padding: 14px 16px; position: relative; overflow: hidden;
}
.tile:before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
  background: var(--accent, __MUTED__);
}
.tile .k {
  font-size: 10px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
  color: __MUTED__; margin-bottom: 8px; display: block; line-height: 1.3;
}
.tile .v {
  font-size: 1.62rem; font-weight: 660; color: __INK__; line-height: 1.04;
  display: block; margin-bottom: 5px; letter-spacing: -.02em;
}
.tile .v.sm { font-size: 1.16rem; }
.tile .d { font-size: 11.5px; color: __MUTED__; line-height: 1.4; display: block; }

/* ---- callouts ---- */
.callout {
  border-radius: 11px; padding: 15px 17px; margin: 6px 0 17px 0;
  border: 1px solid; display: flex; gap: 13px; align-items: flex-start;
}
.callout .ic { font-size: 15px; line-height: 1.45; flex-shrink: 0; opacity: .9; }
.callout .bd { font-size: 13.2px; line-height: 1.6; }
.callout .bd b { color: __INK__; }
.co-crit { background: rgba(208,59,59,.09); border-color: rgba(208,59,59,.40); }
.co-warn { background: rgba(250,178,25,.08); border-color: rgba(250,178,25,.35); }
.co-good { background: rgba(12,163,12,.08);  border-color: rgba(12,163,12,.35); }
.co-info { background: rgba(57,135,229,.08); border-color: rgba(57,135,229,.35); }

/* ---- pills ---- */
.pill {
  display: inline-block; font-size: 10px; font-weight: 700; letter-spacing: .08em;
  text-transform: uppercase; padding: 3px 9px; border-radius: 20px;
  border: 1px solid; margin-right: 6px;
}
.p-crit { color: __CRIT__; border-color: rgba(208,59,59,.5); background: rgba(208,59,59,.1); }
.p-good { color: __GOOD__; border-color: rgba(12,163,12,.5);  background: rgba(12,163,12,.1); }
.p-warn { color: __WARN__; border-color: rgba(250,178,25,.5); background: rgba(250,178,25,.1); }
.p-info { color: #3987e5;  border-color: rgba(57,135,229,.5); background: rgba(57,135,229,.1); }
.p-mute { color: __MUTED__; border-color: __BORDER__; }

/* ---- tables ---- */
div[data-testid="stDataFrame"] { border: 1px solid __BORDER__; border-radius: 9px; }
div[data-testid="stDataFrame"] * { font-variant-numeric: tabular-nums; }

/* ======== EQUATIONS — high-visibility glassmorphism display ======== */
div[data-testid="stLatex"] {
  background: linear-gradient(165deg, #161c28 0%, #0f131c 100%) !important;
  border: 1px solid rgba(88, 166, 255, 0.35) !important;
  border-left: 4px solid #3987e5 !important;
  border-radius: 10px !important;
  padding: 20px 26px !important;
  margin: 10px 0 12px 0 !important;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
  overflow-x: auto !important;
}
div[data-testid="stLatex"] .katex {
  font-size: 1.34em !important;
  color: #ffffff !important;
}
div[data-testid="stLatex"] .katex-display {
  margin: 0.2em 0 !important;
}
.eq-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 26px;
  margin-bottom: 4px;
}
.eq-title {
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #58a6ff;
  display: flex;
  align-items: center;
  gap: 6px;
}
.eqcap {
  font-size: 13.5px;
  color: #c9d1d9;
  padding: 11px 16px;
  line-height: 1.68;
  background: rgba(255, 255, 255, 0.025);
  border-left: 3px solid #3987e5;
  border-radius: 0 8px 8px 0;
  margin: 8px 0 12px 0;
  max-width: 1040px;
}
.eqcap b { color: #ffffff; }

/* ======== VARIABLE SPECIFICATION GRID ======== */
.var-box {
  background: linear-gradient(170deg, #141a27 0%, #0d111a 100%);
  border: 1px solid rgba(255, 255, 255, 0.10);
  border-left: 3px solid #fab219;
  border-radius: 9px;
  padding: 13px 18px;
  margin: 8px 0 28px 0;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
}
.var-header {
  margin-bottom: 10px;
}
.var-pill {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #ffd54f;
  background: rgba(250, 178, 25, 0.12);
  border: 1px solid rgba(250, 178, 25, 0.35);
  border-radius: 4px;
  padding: 2px 8px;
  display: inline-block;
}
.var-table {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 8px 20px;
}
.var-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  padding: 4px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}
.var-sym {
  font-family: "Cambria Math", "STIX Two Math", "KaTeX_Math", monospace;
  font-size: 13.5px;
  font-weight: 700;
  color: #ffffff;
  background: rgba(57, 135, 229, 0.18);
  border: 1px solid rgba(57, 135, 229, 0.4);
  padding: 2px 7px;
  border-radius: 4px;
  white-space: nowrap;
  flex-shrink: 0;
}
.var-sym sub, .var-sym sup {
  font-size: 0.78em;
  line-height: 0;
  position: relative;
  vertical-align: baseline;
  font-weight: 600;
  color: #79c0ff;
}
.var-sym sub { bottom: -0.25em; }
.var-sym sup { top: -0.42em; }
.var-desc {
  font-size: 12.4px;
  color: #c3c2b7;
  line-height: 1.5;
}
.var-desc b {
  color: #ffffff;
}

.mathlead {
  font-size: 13.6px; color: __INK2__; line-height: 1.7; max-width: 1010px;
  margin-bottom: 6px;
}

/* ======== ARCHITECTURE — HTML stages, real font sizes ======== */
.stage { display: flex; gap: 18px; }
.stage-rail { flex-shrink: 0; width: 70px; text-align: right; padding-top: 0; }
.stage-num {
  font-size: 2.4rem; font-weight: 750; line-height: .88; letter-spacing: -.04em;
  color: var(--sc, #3987e5);
  text-shadow: 0 0 26px color-mix(in srgb, var(--sc,#3987e5) 55%, transparent);
  font-variant-numeric: tabular-nums;
}
.stage-tick {
  font-size: 9.5px; font-weight: 700; color: __INK2__; letter-spacing: .15em;
  text-transform: uppercase; margin-top: 5px;
}
.stage-body {
  flex: 1; min-width: 0; padding-bottom: 26px; padding-left: 24px;
  border-left: 1px solid __BORDER__; position: relative;
}
.stage.last .stage-body { border-left-color: transparent; padding-bottom: 6px; }
.stage-body:before {
  content: ""; position: absolute; left: -5px; top: 7px; width: 9px; height: 9px;
  border-radius: 50%; background: var(--sc, #3987e5);
}
.stage.active-stage {
  border: 1px solid rgba(88, 166, 255, 0.45);
  box-shadow: 0 0 28px rgba(57, 135, 229, 0.22);
  border-radius: 12px;
  padding: 14px 16px 14px 8px;
  background: rgba(57, 135, 229, 0.04);
}
.stage-active-badge {
  display: inline-block;
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #58a6ff;
  background: rgba(56, 139, 253, 0.18);
  border: 1px solid #58a6ff;
  border-radius: 4px;
  padding: 2px 7px;
  margin-left: 10px;
}

/* ======== PIPELINE FLOWGRAPH & INSPECTOR ======== */
.flow-inspector {
  background: linear-gradient(165deg, #161c28 0%, #0d111a 100%);
  border: 1px solid rgba(88, 166, 255, 0.35);
  border-left: 5px solid var(--node-color, #3987e5);
  border-radius: 12px;
  padding: 22px 26px;
  margin: 16px 0 26px 0;
  box-shadow: 0 10px 34px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.flow-insp-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  padding-bottom: 14px;
}
.flow-insp-title {
  font-size: 1.35rem;
  font-weight: 750;
  color: #ffffff;
  display: flex;
  align-items: center;
  gap: 12px;
  letter-spacing: -0.015em;
}
.flow-insp-badge {
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  padding: 3px 10px;
  border-radius: 20px;
  color: var(--node-color, #3987e5);
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--node-color, #3987e5);
}
.flow-insp-grid {
  display: grid;
  grid-template-columns: 0.95fr 1.35fr;
  gap: 20px;
}
@media (max-width: 1080px) {
  .flow-insp-grid { grid-template-columns: 1fr; }
}
.flow-insp-col {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 10px;
  padding: 16px 18px;
}
.flow-insp-label {
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #898781;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 7px;
}
.flow-insp-body {
  font-size: 13px;
  color: #c3c2b7;
  line-height: 1.65;
}
.flow-insp-body b {
  color: #ffffff;
}
.flow-insp-val {
  color: #ffd54f;
  font-weight: 600;
}
.flow-value-box {
  margin-top: 14px;
  padding: 11px 14px;
  background: rgba(250, 178, 25, 0.07);
  border: 1px solid rgba(250, 178, 25, 0.28);
  border-left: 3px solid #fab219;
  border-radius: 6px;
}
.flow-value-tag {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.10em;
  text-transform: uppercase;
  color: #fab219;
  display: block;
  margin-bottom: 4px;
}
.flow-value-text {
  font-size: 12.5px;
  color: #ffffff;
  line-height: 1.5;
}
.flow-contract-box {
  margin-top: 12px;
  padding: 10px 14px;
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 6px;
}
.flow-contract-tag {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.10em;
  text-transform: uppercase;
  margin-bottom: 3px;
}

/* Big High-Visibility Math Display in Inspector */
.flow-math-card {
  background: linear-gradient(165deg, #172030 0%, #0d121c 100%);
  border: 1px solid rgba(88, 166, 255, 0.40);
  border-left: 4px solid var(--node-color, #3987e5);
  border-radius: 9px;
  padding: 16px 20px;
  margin-bottom: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.flow-math-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.flow-math-badge {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.10em;
  text-transform: uppercase;
  color: #79c0ff;
}
.flow-math-tag {
  font-family: ui-monospace, monospace;
  font-size: 10px;
  font-weight: 600;
  color: #ffd54f;
  background: rgba(250, 178, 25, 0.12);
  padding: 2px 7px;
  border-radius: 4px;
  border: 1px solid rgba(250, 178, 25, 0.28);
}
.flow-math-equation {
  font-family: "Cambria Math", "STIX Two Math", "KaTeX_Math", monospace;
  font-size: 15.5px;
  line-height: 1.9;
  color: #ffffff;
  font-weight: 550;
  letter-spacing: 0.015em;
  padding: 4px 0;
}
.flow-math-equation sub, .flow-math-equation sup {
  font-size: 0.78em;
  color: #79c0ff;
  font-weight: 600;
}
.flow-vars-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 8px 16px;
  margin-top: 10px;
}
.flow-var-item {
  display: flex;
  align-items: baseline;
  gap: 9px;
  padding: 5px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}
.flow-var-sym {
  font-family: "Cambria Math", "STIX Two Math", monospace;
  font-size: 13px;
  font-weight: 700;
  color: #ffffff;
  background: rgba(57, 135, 229, 0.22);
  border: 1px solid rgba(57, 135, 229, 0.45);
  padding: 2px 7px;
  border-radius: 4px;
  white-space: nowrap;
  flex-shrink: 0;
}
.flow-var-sym sub, .flow-var-sym sup {
  color: #79c0ff;
  font-size: 0.78em;
}
.flow-var-desc {
  font-size: 12.2px;
  color: #c3c2b7;
  line-height: 1.45;
}
.flow-var-desc b {
  color: #ffffff;
}
.stage-title {
  font-size: 1.08rem; font-weight: 650; color: __INK__; margin-bottom: 4px;
  letter-spacing: -.012em;
}
.stage-sub {
  font-size: 12.8px; color: __MUTED__; line-height: 1.6; margin-bottom: 15px;
  max-width: 900px;
}
.srow { display: grid; gap: 13px; }
.scard {
  background: linear-gradient(170deg, #201f1e 0%, #191918 100%);
  border: 1px solid __BORDER__; border-radius: 11px; padding: 15px 17px;
  position: relative; overflow: hidden;
  transition: border-color .16s ease, transform .16s ease;
}
.scard:hover { border-color: rgba(255,255,255,.22); transform: translateY(-1px); }
.scard:after {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
  background: var(--ac, #3987e5);
}
.scard h5 {
  font-size: 13.8px; font-weight: 650; color: __INK__; margin: 0 0 10px 0;
  display: flex; align-items: center; gap: 9px; flex-wrap: wrap;
}
.scard .tg {
  font-size: 9px; font-weight: 700; letter-spacing: .09em; text-transform: uppercase;
  padding: 3px 8px; border-radius: 20px; color: var(--ac, #3987e5);
  background: rgba(255,255,255,.05); border: 1px solid var(--acb, rgba(255,255,255,.2));
}
.scard ul { margin: 0; padding-left: 17px; }
.scard li { font-size: 12.4px; color: __INK2__; line-height: 1.66; margin-bottom: 3px; }

/* ======== ARCHITECTURE FORMULAS & MATH VISIBILITY ======== */
.scard .fml {
  font-family: "Cambria Math", "STIX Two Math", "KaTeX_Math", "Consolas", monospace;
  font-size: 14.5px;
  font-weight: 550;
  color: #ffffff;
  background: linear-gradient(165deg, #172133 0%, #0f1523 100%);
  border: 1px solid rgba(88, 166, 255, 0.42);
  border-left: 3.5px solid var(--ac, #3987e5);
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.12);
  border-radius: 9px;
  padding: 13px 16px;
  margin-top: 13px;
  line-height: 1.95;
  letter-spacing: 0.02em;
}
.scard .fml sub, .scard .fml sup {
  font-size: 0.78em;
  font-weight: 600;
  color: #79c0ff;
  line-height: 0;
  position: relative;
  vertical-align: baseline;
}
.scard .fml sub { bottom: -0.25em; }
.scard .fml sup { top: -0.42em; }
.scard .fml-badge {
  display: flex;
  align-items: center;
  gap: 5px;
  font-family: system-ui, sans-serif;
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #58a6ff;
  margin-bottom: 7px;
}
.scard .fml-vars {
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.scard .fml-vitem {
  display: flex;
  align-items: baseline;
  gap: 8px;
  font-size: 11.4px;
  line-height: 1.45;
}
.scard .fml-vsym {
  font-family: "Cambria Math", "STIX Two Math", monospace;
  font-size: 11.5px;
  font-weight: 700;
  color: #ffd54f;
  background: rgba(250, 178, 25, 0.12);
  border: 1px solid rgba(250, 178, 25, 0.3);
  padding: 1px 5px;
  border-radius: 3px;
  flex-shrink: 0;
}
.scard .fml-vdesc {
  color: #b5b5ad;
}
.scard .note {
  font-size: 11.6px; color: __MUTED__; line-height: 1.58; margin-top: 10px;
  padding-top: 10px; border-top: 1px solid rgba(255,255,255,.06);
}

/* ---- tabs ---- */
button[data-baseweb="tab"] { font-size: 13.2px !important; }
div[data-baseweb="tab-list"] { border-bottom: 1px solid __BORDER__; gap: 3px; }

/* ---- misc ---- */
hr { border-color: __BORDER__; }
code {
  background: #16161a; color: #9ec5f4; font-size: 12px; padding: 1.5px 6px;
  border-radius: 4px; font-family: __MONO__;
}
.kv {
  display: flex; justify-content: space-between; gap: 14px; padding: 7px 0;
  border-bottom: 1px solid rgba(255,255,255,.05); font-size: 12.6px;
}
.kv:last-child { border-bottom: none; }
.kv .k { color: __MUTED__; }
.kv .v { color: __INK__; font-variant-numeric: tabular-nums; font-weight: 600; }
</style>
"""

CSS = (_CSS
       .replace("__FONT__", FONT).replace("__MONO__", MONO)
       .replace("__SURFACE__", SURFACE).replace("__PLANE__", PLANE)
       .replace("__INK2__", INK_2).replace("__INK__", INK)
       .replace("__MUTED__", MUTED).replace("__BORDER__", BORDER)
       .replace("__AXIS__", AXIS).replace("__GRID__", GRID)
       .replace("__GOOD__", GOOD).replace("__WARN__", WARN).replace("__CRIT__", CRITICAL))


# ---------------------------------------------------------------- helpers
def layout(fig: go.Figure, title: str = "", height: int = 380,
           legend: bool = True, ytitle: str = "", xtitle: str = "",
           ypct: bool = False) -> go.Figure:
    """Recessive chrome, one axis, legend top-left outside the plot."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=13.5, color=INK, family=FONT),
                   x=0, xanchor="left", y=0.97, yanchor="top") if title else None,
        height=height, paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=FONT, size=11.5, color=INK_2),
        margin=dict(l=8, r=14, t=46 if title else 22, b=8),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
                    font=dict(size=11, color=INK_2), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#232321", bordercolor=BORDER, font_size=11.5,
                        font_family=FONT, font_color=INK),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=AXIS,
                     tickfont=dict(size=10.5, color=MUTED), title=xtitle,
                     title_font=dict(size=11, color=MUTED), automargin=True)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, gridwidth=1, zeroline=False,
                     linecolor="rgba(0,0,0,0)", tickfont=dict(size=10.5, color=MUTED),
                     title=ytitle, title_font=dict(size=11, color=MUTED),
                     ticksuffix="%" if ypct else None, automargin=True)
    return fig


def hero(eyebrow: str, title: str, sub: str) -> str:
    return (f'<div class="hero"><div class="eyebrow">{eyebrow}</div>'
            f'<h1>{title}</h1><div class="sub">{sub}</div></div>')


def tiles(items, cols: int = 4) -> str:
    cells = "".join(
        f'<div class="tile" style="--accent:{a}">'
        f'<span class="k">{k}</span>'
        f'<span class="v{" sm" if len(str(v)) > 10 else ""}">{v}</span>'
        f'<span class="d">{d}</span></div>'
        for k, v, d, a in items)
    return f'<div class="tiles" style="grid-template-columns:repeat({cols},1fr)">{cells}</div>'


def callout(kind: str, body: str, icon: str = "") -> str:
    ic = {"crit": "✕", "warn": "!", "good": "✓", "info": "i"}.get(kind, "i")
    return (f'<div class="callout co-{kind}"><div class="ic">{icon or ic}</div>'
            f'<div class="bd">{body}</div></div>')


def head(title: str, sub: str = "", eyebrow: str = "") -> str:
    e = f'<div class="eyebrow" style="margin-top:14px">{eyebrow}</div>' if eyebrow else ""
    s = f'<span class="s">{sub}</span>' if sub else ""
    return f'{e}<div class="sec-head"><span class="t">{title}</span>{s}</div>'


def kv(pairs) -> str:
    rows = "".join(f'<div class="kv"><span class="k">{k}</span>'
                   f'<span class="v">{v}</span></div>' for k, v in pairs)
    return f'<div class="card">{rows}</div>'


# ---------------------------------------------------------------- architecture
def scard(title: str, lines, accent: str, tag: str = "",
          formula: str = "", note: str = "", vars=None) -> str:
    """One architecture card: real HTML, so text stays at a readable size."""
    tg = f'<span class="tg">{tag}</span>' if tag else ""
    body = "".join(f"<li>{l}</li>" for l in lines)
    
    var_html = ""
    if vars:
        var_items = "".join(
            f'<div class="fml-vitem"><span class="fml-vsym">{v}</span><span class="fml-vdesc">{d}</span></div>'
            for v, d in vars
        )
        var_html = f'<div class="fml-vars">{var_items}</div>'
        
    fml = f'<div class="fml"><div class="fml-badge"><span>∑ MATHEMATICAL FORMULA</span></div>{formula}{var_html}</div>' if formula else ""
    nt = f'<div class="note">{note}</div>' if note else ""
    return (f'<div class="scard" style="--ac:{accent};--acb:{accent}66">'
            f'<h5>{title}{tg}</h5><ul>{body}</ul>{fml}{nt}</div>')


def stage(num: str, tick: str, title: str, sub: str, cards,
          accent: str, cols: int = 2, last: bool = False,
          highlight: bool = False) -> str:
    """One numbered pipeline stage containing a grid of cards."""
    row = (f'<div class="srow" style="grid-template-columns:repeat({cols},1fr)">'
           f'{"".join(cards)}</div>')
    act_cls = " active-stage" if highlight else ""
    act_bdg = '<span class="stage-active-badge">ACTIVE INSPECTION STAGE</span>' if highlight else ""
    return (f'<div class="stage{" last" if last else ""}{act_cls}" style="--sc:{accent}">'
            f'<div class="stage-rail"><div class="stage-num">{num}</div>'
            f'<div class="stage-tick">{tick}</div></div>'
            f'<div class="stage-body"><div class="stage-title">{title}{act_bdg}</div>'
            f'<div class="stage-sub">{sub}</div>{row}</div></div>')

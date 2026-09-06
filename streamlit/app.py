"""
Bradley Quant -- Interactive Streamlit Dashboard.

Run locally with:  streamlit run streamlit/app.py
Deploy for free at: https://streamlit.io/cloud (connects directly to this GitHub repo)
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))

import streamlit as st
import streamlit.components.v1 as components

from classical import tvm, bonds, capital_budgeting, options, taxes, risk_stats
from quant import portfolio_optimization, option_pricing, risk_analysis, performance_metrics
from personal import (retirement_planning, loan_amortization, debt_payoff, net_worth, budgeting,
                       debt_to_income, emergency_fund, savings_goal, traditional_vs_roth,
                       insurance_needs, asset_allocation_questionnaire, sequence_of_returns, disclaimer,
                       student_loans)
from valuation import dcf, ratios
from real_estate import real_estate
from visuals import charts, tables
from content_data import NAV_MAP, GLOSSARY_SECTIONS, GUIDE_SCENARIOS

st.set_page_config(page_title="Bradley Quant", page_icon=":bar_chart:", layout="wide", initial_sidebar_state="auto")

GOLD_GRADIENT = "linear-gradient(135deg, #B8860B, #F5D370, #B8860B)"
# A more dramatic variant for animated/counting numbers specifically -- darker
# dark end, paired with a soft glow, so short numeric strings read as a real
# gradient instead of looking flat (approved in the "example 8" review pass).
GOLD_GRADIENT_DRAMATIC = "linear-gradient(135deg, #8a6508, #F5D370, #8a6508)"
# A horizontal, seamlessly-repeating pattern (unlike the two above, which are
# only ever meant to span exactly one element edge-to-edge) for text that
# should shimmer -- paired with background-repeat:repeat-x and a fixed-pixel
# background-size, matching the same technique already proven on the
# website's own animated gold text, so panning it never shows a visible
# reset/jump the way panning a plain 3-stop gradient would.
GOLD_SHIMMER = ("linear-gradient(90deg, #8a6410 0%, #D4AF37 18%, #FFF0B8 34%, "
                 "#F5D370 50%, #D4AF37 66%, #B8860B 82%, #8a6410 100%)")
# Same repeating-tile shimmer technique, but built from GOLD_GRADIENT_DRAMATIC's
# darker stops specifically, so the animated count-up numbers keep their
# distinctive darker "dramatic" look (already approved in the "example 8"
# review pass) while also gaining the shimmer motion.
GOLD_SHIMMER_DRAMATIC = ("linear-gradient(90deg, #5c4207 0%, #8a6508 18%, #F5D370 34%, "
                          "#FFF0B8 50%, #F5D370 66%, #8a6508 82%, #5c4207 100%)")

# Load the circular toggle icon once, base64-encoded for inline embedding in custom HTML/JS
import base64
_icon_path = os.path.join(os.path.dirname(__file__), "..", "assets", "toggle_icon.png")
with open(_icon_path, "rb") as _f:
    TOGGLE_ICON_B64 = base64.b64encode(_f.read()).decode()

# SVG gradient definition merged into the same markdown call as the main
# CSS block -- each separate st.markdown() call, even one producing zero
# visible height, still consumes a full 16px flexbox gap in the main
# content area, which was pushing every page's title down well below
# where the sidebar's own content starts.
st.markdown(f"""
<svg width="0" height="0" style="position:absolute">
  <defs>
    <linearGradient id="goldIconGradient" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#B8860B" />
      <stop offset="50%" stop-color="#F5D370" />
      <stop offset="100%" stop-color="#B8860B" />
    </linearGradient>
  </defs>
</svg>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500&display=swap" rel="stylesheet">
<style>
    /* Playfair Display renders every character EXCEPT digits (the Google
       Fonts <link> above provides it). This extra @font-face, under the
       SAME family name, tells the browser to use Times New Roman
       specifically for digit characters (U+0030-0039) instead -- letters
       stay Playfair Display, numbers render in Times New Roman. */
    @font-face {{
        font-family: "Playfair Display";
        src: local("Times New Roman");
        unicode-range: U+0030-0039;
        font-weight: 500;
    }}

    .stApp {{
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%);
        background-attachment: fixed;
        background-size: 100vw 100vh;
        font-family: Arial, sans-serif;
    }}
    section[data-testid="stSidebar"] {{
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%);
        background-attachment: fixed;
        background-size: 100vw 100vh;
        border-right: 1px solid #2a2a2a;
    }}

    h1, h2, h3, h4, h5, h6 {{
        font-family: "Playfair Display", serif !important;
        font-weight: 500 !important;
        color: #ffffff;
    }}

    /* Gold-gradient text accent -- the ONLY accent color in this app.
       Numbers/results use bold Times New Roman, never white Arial. Uses the
       more dramatic gradient variant since these are the animated
       (count-up) numbers -- approved in the "example 8" review pass. */
    div[data-testid="stMetricValue"] {{
        background: {GOLD_SHIMMER_DRAMATIC};
        background-size: 320px 100%;
        background-repeat: repeat-x;
        animation: bqGoldTextShimmer 5s linear infinite;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-family: "Times New Roman", serif;
        font-weight: bold;
        filter: drop-shadow(0 0 8px rgba(245, 211, 112, 0.35));
    }}
    div[data-testid="stMetricLabel"] {{ color: #c9c9c9; }}
    /* Every widget's own label (the text above a text box, selectbox,
       slider, etc.) -- matches Bradley Analytics' styling: bold,
       dark grey, applied globally via Streamlit's consistent
       stWidgetLabel structure. */
    [data-testid="stWidgetLabel"] p {{
        color: #888888 !important;
        font-weight: bold !important;
    }}

    /* Sidebar category nav -- text-link style matching the GitHub Pages nav,
       no bubble/dot indicator. Selected = gold gradient text. Hover on an
       unselected item = lighter gold. */
    label[data-testid="stRadioOption"] > div > div > div:first-child {{
        display: none !important;
    }}
    label[data-testid="stRadioOption"] {{
        position: relative;
        padding: 6px 4px;
        border-radius: 4px;
        cursor: pointer;
    }}
    /* Sidebar radio options shrink-to-fit their own text by default,
       which is exactly why the two gold dividers below were different
       lengths -- a border-top on a shrink-wrapped element is only as
       wide as that element's own content, so a divider sitting before
       a short label like "Guide" naturally came out shorter than one
       before a long label like "Classical Finance". Scoped to the
       sidebar specifically so other st.radio() widgets elsewhere in
       the app (e.g. inline method toggles) aren't forced full-width too. */
    section[data-testid="stSidebar"] label[data-testid="stRadioOption"] {{
        display: block;
        width: 100%;
    }}
    label[data-testid="stRadioOption"]::after {{
        content: "";
        position: absolute;
        left: 4px;
        right: 4px;
        bottom: 2px;
        height: 2px;
        background: {GOLD_GRADIENT};
        transform: scaleX(0);
        transform-origin: left;
        transition: transform 0.3s ease;
    }}
    label[data-testid="stRadioOption"]:hover::after {{
        transform: scaleX(1);
    }}
    label[data-testid="stRadioOption"] p {{
        color: #c9c9c9;
        font-family: Arial, sans-serif;
        transition: color 0.15s ease;
        margin: 0;
    }}
    label[data-testid="stRadioOption"]:hover p {{
        color: #F5D370;
    }}
    label[data-testid="stRadioOption"][data-selected="true"] p {{
        background: {GOLD_SHIMMER};
        background-size: 320px 100%;
        background-repeat: repeat-x;
        animation: bqGoldTextShimmer 5s linear infinite;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-weight: bold;
    }}

    /* Divider between Home/AI Financial Guide and the main tools group.
       Scoped to the sidebar specifically -- same real bug found and
       fixed on Bradley Analytics: without this scoping, it applies to
       every st.radio() in the app (e.g. the Historical/Monte Carlo
       method toggle), putting a stray divider line above whichever
       option happens to be 3rd or 11th in that unrelated group. */
    section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:nth-of-type(3) {{
        border-top: 1px solid transparent;
        border-image: {GOLD_GRADIENT} 1;
        margin-top: 10px;
        padding-top: 16px;
    }}

    /* Divider between Stock Market and Guide/Glossary at the bottom */
    section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:nth-of-type(11) {{
        border-top: 1px solid transparent;
        border-image: {GOLD_GRADIENT} 1;
        margin-top: 10px;
        padding-top: 16px;
    }}

    /* Buttons: full width, gradient-gold border AND text, glow on hover
       (not a solid fill) */
    div[data-testid="stElementContainer"]:has(div[data-testid="stButton"]) {{
        width: 100% !important;
    }}
    div[data-testid="stButton"] {{
        width: 100% !important;
    }}
    div[data-testid="stButton"] button {{
        width: 100% !important;
        background: transparent !important;
        border: none;
        border-radius: 10px;
        position: relative;
        font-family: Arial, sans-serif;
        transition: box-shadow 0.2s ease;
    }}
    div[data-testid="stButton"] button::before {{
        content: "";
        position: absolute;
        inset: 0;
        border-radius: 10px;
        padding: 2px;
        background: {GOLD_GRADIENT};
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }}
    div[data-testid="stButton"] button p {{
        background: {GOLD_SHIMMER};
        background-size: 320px 100%;
        background-repeat: repeat-x;
        animation: bqGoldTextShimmer 5s linear infinite;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-weight: bold;
    }}
    div[data-testid="stButton"] button:hover {{
        box-shadow: 0 0 14px 2px rgba(212, 175, 55, 0.55);
    }}

    /* Number input +/- steppers: the +/- SYMBOL turns gradient gold on
       hover -- explicitly kill Streamlit's native theme-color hover
       background first, since it would otherwise show through as a flat fill */
    button[data-testid="stNumberInputStepUp"]:hover,
    button[data-testid="stNumberInputStepDown"]:hover {{
        background: transparent !important;
    }}
    button[data-testid="stNumberInputStepUp"]:hover svg,
    button[data-testid="stNumberInputStepDown"]:hover svg {{
        fill: url(#goldIconGradient) !important;
    }}

    /* Inputs, selects: neutral dark, no navy */
    input, textarea, select,
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"],
    div[data-testid="stNumberInputContainer"],
    div[data-testid="stSelectbox"] div[role="group"],
    div[data-testid="stTextInputRootElement"] {{
        background-color: rgba(255, 255, 255, 0.04) !important;
        border-color: #2a2a2a !important;
        color: #f0f0f0 !important;
    }}

    /* AI chat input: gradient-black fill, gradient-gold border */
    div[data-testid="stChatInput"] {{
        background: transparent !important;
        border: none !important;
    }}
    textarea[data-testid="stChatInputTextArea"] {{
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%) !important;
        color: #999999 !important;
    }}
    textarea[data-testid="stChatInputTextArea"]::placeholder {{
        color: #888888 !important;
        opacity: 1 !important;
    }}
    div[data-testid="stChatInput"] > div {{
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%) !important;
        border: none !important;
        border-radius: 24px !important;
        position: relative !important;
    }}
    div[data-testid="stChatInput"] > div::before {{
        content: "";
        position: absolute;
        inset: 0;
        border-radius: 24px;
        padding: 2px;
        background: {GOLD_GRADIENT};
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }}
    /* Sliders: track fill and thumb were flat Streamlit-theme orange
       (#D4AF37), not gradient. Uses structural selectors (role, testid,
       first-child, inline-style presence) instead of emotion-generated
       class names, since those hashes aren't stable to target directly. */
    [data-testid="stSlider"] [role="group"] > div > div:first-child {{
        background: {GOLD_GRADIENT} !important;
    }}
    [data-testid="stSlider"] [role="group"] > div > div[style*="left"] {{
        background: {GOLD_GRADIENT} !important;
    }}
    /* The min/max value labels shown above the slider handles -- plain
       <p> tags with no stable class. Scoped to [role="group"]
       specifically (not the whole stSlider container), matching
       Bradley Analytics, since the wider selector would also catch
       the widget's own title label. */
    [data-testid="stSlider"] [role="group"] p {{
        color: #ffffff !important;
    }}

    /* Submit (send) button: transparent fill, gradient-gold rounded border,
       gradient-gold icon (matching the "Calculate" button style) */
    button[data-testid="stChatInputSubmitButton"] {{
        background: transparent !important;
        border: none !important;
        border-radius: 8px !important;
        position: relative !important;
    }}
    button[data-testid="stChatInputSubmitButton"]::before {{
        content: "";
        position: absolute;
        inset: 0;
        border-radius: 8px;
        padding: 1.5px;
        background: {GOLD_GRADIENT};
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }}
    button[data-testid="stChatInputSubmitButton"] svg {{
        fill: url(#goldIconGradient) !important;
    }}

    /* Titled gradient-gold-bordered info card -- replaces st.info()/st.warning()
       everywhere, matching the feature-card style used on the GitHub Pages site */
    .bq-info-card {{
        position: relative;
        border-radius: 10px;
        padding: 16px 20px;
        margin: 12px 0;
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%);
    }}
    .bq-info-card::before {{
        content: "";
        position: absolute;
        inset: 0;
        border-radius: 10px;
        padding: 1.5px;
        background: {GOLD_GRADIENT};
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }}
    .bq-info-card-title {{
        display: inline-block;
        font-family: "Playfair Display", serif;
        font-weight: 500;
        font-size: 1.1rem;
        background: {GOLD_SHIMMER};
        background-size: 320px 100%;
        background-repeat: repeat-x;
        animation: bqGoldTextShimmer 5s linear infinite;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        margin-bottom: 6px;
    }}
    .bq-info-card-body {{
        color: #c9c9c9;
        text-align: left;
        font-family: Arial, sans-serif;
        font-size: 0.95rem;
        line-height: 1.5;
    }}

    /* Chat messages: no avatar icons, user right-aligned, assistant left-aligned */
    div[data-testid="stChatMessage"] {{
        background: transparent !important;
    }}
    div[data-testid^="stChatMessageAvatar"] {{
        display: none !important;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{
        flex-direction: row-reverse;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"])
        div[data-testid="stChatMessageContent"] {{
        text-align: right;
        margin-left: auto !important;
        margin-right: 0 !important;
        max-width: 75%;
        flex-grow: 0 !important;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"])
        div[data-testid="stChatMessageContent"] {{
        text-align: left;
        margin-left: 0 !important;
        margin-right: auto !important;
        max-width: 75%;
        flex-grow: 0 !important;
    }}

    /* Selectbox dropdown popup: gradient black background, gold-gradient
       text on the selected option, lighter gold on hover */
    div[data-testid="stSelectboxVirtualDropdown"] {{
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%) !important;
    }}
    div[role="listbox"] [role="option"] {{
        background: transparent !important;
        color: #c9c9c9;
    }}
    div[role="listbox"] [role="option"]:hover {{
        background: transparent !important;
        color: #F5D370 !important;
    }}
    div[role="listbox"] [role="option"][aria-selected="true"] {{
        background: transparent !important;
    }}
    div[role="listbox"] [role="option"][aria-selected="true"] div {{
        background: {GOLD_SHIMMER};
        background-size: 320px 100%;
        background-repeat: repeat-x;
        animation: bqGoldTextShimmer 5s linear infinite;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-weight: bold;
    }}

    /* Alert boxes: dark, gold-outlined instead of colored fills */
    div[data-testid="stAlertContainer"] {{
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid #5c4608 !important;
    }}

    a {{
        background: {GOLD_SHIMMER};
        background-size: 320px 100%;
        background-repeat: repeat-x;
        animation: bqGoldTextShimmer 5s linear infinite;
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
    }}

    /* Hide the default top toolbar (Deploy button, hamburger menu) */
    header[data-testid="stHeader"] {{
        display: none !important;
    }}
    div[data-testid="stToolbar"] {{
        display: none !important;
    }}
    /* Hide the native "<<" collapse arrow -- our custom glowing icon replaces
       it. Uses opacity/position rather than display:none, since display:none
       breaks our JS-triggered .click() on this element. */
    div[data-testid="stSidebarCollapseButton"] {{
        opacity: 0 !important;
        pointer-events: none !important;
        position: absolute !important;
        width: 1px !important;
        height: 1px !important;
        overflow: hidden !important;
    }}

    /* Force expanders (used heavily on the Guide page, uniquely among all
       pages) to mount instantly -- Streamlit's own native open/close
       transition applies on initial mount too, and with many expanders
       rendering at once this reads as "the whole page is animated"
       specifically on this page, unlike everywhere else. Scoped to the
       expander's own container only, not its descendants, so button
       hover effects inside expanders still work normally. */
    div[data-testid="stExpander"] {{
        transition: none !important;
        animation: none !important;
    }}
    div[data-testid="stExpander"] > details {{
        transition: none !important;
        animation: none !important;
    }}

    /* Reclaim the vertical space that was reserved for the now-hidden header.
       Also compensates for invisible zero-height elements (the merged
       CSS/SVG markdown block, the components.html JS injection) that
       each still consume a full 16px flexbox gap in the main content
       area, even though they render nothing. */
    div[data-testid="stMainBlockContainer"] {{
        padding-top: 0.1rem !important;
        margin-top: -32px !important;
    }}

    /* Every real st.title() page had ~20px of Streamlit's own default
       padding-top baked into the h1 element itself, which the custom
       Stock Market title (a plain span, no such padding) never had --
       confirmed via direct measurement: identical container top
       position (1.59375px) on every page, but the h1's own text sat
       visibly lower due to this padding, while its line-height also
       differed (52.8px vs the span's 50.6px). Removing the padding and
       matching the line-height makes every title's spacing consistent
       with Stock Market's. */
    div[data-testid="stMainBlockContainer"] h1 {{
        padding-top: 0 !important;
        line-height: 1.15 !important;
    }}
    /* Desktop only: nudges every page title down to sit level with the
       sidebar's own "Bradley Quant" header text specifically (not just
       the first nav item) -- removing the h1's default padding above
       fixed spacing consistency between titles, but also shifted every
       title up relative to the sidebar header by that same amount
       (confirmed via direct measurement: 24px). Scoped to desktop only
       so mobile's already-correct spacing is untouched. */
    @media (min-width: 641px) {{
        div[data-testid="stMainBlockContainer"] h1 {{
            margin-top: 24px !important;
        }}
        .bq-stock-header-row {{
            margin-top: 24px !important;
        }}
    }}
    section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] {{
        padding-top: 0.1rem !important;
    }}
    /* The real source of the big sidebar gap: stSidebarHeader (60px) and its
       stLogoSpacer child (32px) reserve space above the content regardless of
       the padding fix above. Shrink both instead of hiding the header
       entirely, since the (invisible) native collapse button lives inside it
       and display:none on an ancestor would break our JS click-forwarding. */
    div[data-testid="stSidebarHeader"] {{
        height: auto !important;
        min-height: 0 !important;
        padding: 4px 0 !important;
    }}
    div[data-testid="stLogoSpacer"] {{
        height: 0 !important;
        min-height: 0 !important;
        width: 0 !important;
    }}

    /* The fixed bottom bar that holds the chat input has no data-testid of
       its own -- target it via its child instead. Anchored to the viewport
       (background-attachment: fixed) so it shows the correctly-aligned
       continuation of the same gradient as .stApp, instead of each element
       computing its own independent gradient and creating a visible seam. */
    div:has(> div[data-testid="stBottomBlockContainer"]) {{
        background: linear-gradient(135deg, #1A1A1A 0%, #070707 73%) !important;
        background-attachment: fixed !important;
        background-size: 100vw 100vh !important;
    }}

    /* Custom sidebar toggle icon -- glow via pure CSS, no inline JS handlers
       (inline onclick/onmouseover HTML attributes crash Streamlit's React
       renderer with a fatal error, so all interactivity here is done via
       addEventListener in the script block below instead) */
    .bq-toggle-icon, #bq-expand-icon {{
        width: 34px;
        height: 34px;
        border-radius: 50%;
        cursor: pointer;
        flex-shrink: 0;
        animation: bqLogoBreathe 2.6s ease-in-out infinite;
        transition: transform 0.5s ease;
    }}
    @keyframes bqLogoBreathe {{
        0%, 100% {{ filter: drop-shadow(0 0 2px rgba(212, 175, 55, 0.35)); }}
        50% {{ filter: drop-shadow(0 0 7px rgba(245, 211, 112, 0.75)); }}
    }}

    /* Shared shimmer for every gradient-gold TEXT element in the
       dashboard (metric numbers, buttons, links, selected states) --
       background-size wider than the text plus a panning
       background-position is what makes a gradient text-fill actually
       move, rather than sitting static. */
    @keyframes bqGoldTextShimmer {{
        from {{ background-position: 0px 0; }}
        to {{ background-position: -320px 0; }}
    }}

    /* Mobile: logo stacks above the "Bradley Quant" title in the sidebar's
       own header, top-left, instead of sitting inline beside it. */
    @media (max-width: 640px) {{
        .bq-sidebar-header {{
            flex-direction: column !important;
            align-items: flex-start !important;
            gap: 4px !important;
        }}
    }}

    /* Mobile only: the floating logo + "SIDE BAR" button (shown when the
       sidebar is collapsed, which is the default on mobile) sit at a
       fixed position over the top-left of the page content, covering
       whatever's there -- confirmed via screenshot overlapping the
       banner and page title. Adds clearance above the main content on
       mobile only; desktop already has the expanded sidebar itself
       providing separation, so this would be an unwanted gap there. */
    @media (max-width: 640px) {{
        div[data-testid="stMainBlockContainer"] {{
            padding-top: 52px !important;
        }}
    }}

    /* ===== Animations ===== */

    /* #3: verdict badge fades into its color */
    .bq-verdict-badge {{
        display: inline-block;
        animation: bqFadeIn 1.7s ease forwards;
    }}
    @keyframes bqFadeIn {{
        from {{ opacity: 0; }}
        to {{ opacity: 1; }}
    }}

    /* #6: gold shimmer sweeps across the button border on hover */
    div[data-testid="stButton"] button::before {{
        background-size: 200% 100%;
        background-position: 0% 0;
        transition: background-position 1s ease;
    }}
    div[data-testid="stButton"] button:hover::before {{
        background-position: 100% 0;
    }}

    /* #7: metric cards lift on hover */
    div[data-testid="stMetric"] {{
        border-radius: 8px;
        padding: 6px 10px !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }}
    div[data-testid="stMetric"]:hover {{
        transform: translateY(-4px);
        box-shadow: 0 8px 20px rgba(184, 134, 11, 0.3);
    }}


    /* #8 and #9 were removed: gating the entire main content panel and the
       info card border/title behind opacity:0-until-observed was a real
       risk -- if the scroll observer ever failed to fire in some
       rendering context (confirmed happening: a real screenshot showed
       the sidebar rendering fine while the whole main content panel and
       the AI disclaimer's border/title stayed completely invisible),
       there was no fallback. Both are always visible now. */

    /* #10: custom gold-gradient thinking spinner, replacing Streamlit's default */
    div[data-testid="stSpinner"] > div:first-child {{
        border-color: #2a2a2a !important;
        border-top-color: #F5D370 !important;
    }}

    /* #11: chat bubbles slide in from their own side */
    div[data-testid="stChatMessage"] {{
        animation: bqFadeIn 0.4s ease;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{
        animation: bqSlideRight 0.4s ease;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {{
        animation: bqSlideLeft 0.4s ease;
    }}
    @keyframes bqSlideRight {{
        from {{ transform: translateX(30px); opacity: 0; }}
        to {{ transform: translateX(0); opacity: 1; }}
    }}
    @keyframes bqSlideLeft {{
        from {{ transform: translateX(-30px); opacity: 0; }}
        to {{ transform: translateX(0); opacity: 1; }}
    }}

    /* #12: the most extreme verdicts pulse; a plain Hold/middling verdict stays still */
    @keyframes bqPulse {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(0, 200, 5, 0.5); }}
        50% {{ box-shadow: 0 0 0 10px rgba(0, 200, 5, 0); }}
    }}
    @keyframes bqPulseRed {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(255, 80, 0, 0.5); }}
        50% {{ box-shadow: 0 0 0 10px rgba(255, 80, 0, 0); }}
    }}
    .bq-pulse-buy {{ animation: bqFadeIn 1.7s ease forwards, bqPulse 1.8s ease-in-out infinite 1.7s; }}
    .bq-pulse-sell {{ animation: bqFadeIn 1.7s ease forwards, bqPulseRed 1.8s ease-in-out infinite 1.7s; }}

    /* #1 / #5: every generated chart (bar, line, radar, etc.) grows in --
       scroll-repeat via .bq-inview. Opacity + transform only, never
       clip-path (see #9 note above for why). Excludes the home banner
       (.st-key-home_banner), which should never animate. */
    div[data-testid="stImage"] img {{
        opacity: 0;
        transform: scaleY(0.4);
        transform-origin: bottom center;
        transition: opacity 0.7s cubic-bezier(.2,.8,.3,1), transform 0.7s cubic-bezier(.2,.8,.3,1);
    }}
    div[data-testid="stImage"] img.bq-inview {{
        opacity: 1;
        transform: scaleY(1);
    }}
    .st-key-home_banner img {{
        opacity: 1 !important;
        transform: none !important;
        transition: none !important;
    }}

    /* #4: sidebar collapses/expands with a smooth slide instead of an
       instant cut. Streamlit's real collapse mechanism changes transform
       (translateX) together with width/max-width, not just width alone. */
    section[data-testid="stSidebar"] {{
        transition: transform 0.35s cubic-bezier(.2,.8,.3,1),
                    width 0.35s cubic-bezier(.2,.8,.3,1),
                    max-width 0.35s cubic-bezier(.2,.8,.3,1),
                    min-width 0.35s cubic-bezier(.2,.8,.3,1) !important;
    }}

    /* #14: current price flashes green on an uptick, red on a downtick */
    @keyframes bqFlashUp {{
        0% {{ color: #00C805; -webkit-text-fill-color: #00C805; }}
        100% {{ color: #F5D370; -webkit-text-fill-color: #F5D370; }}
    }}
    @keyframes bqFlashDown {{
        0% {{ color: #FF5000; -webkit-text-fill-color: #FF5000; }}
        100% {{ color: #F5D370; -webkit-text-fill-color: #F5D370; }}
    }}
    .bq-flash-up {{ animation: bqFlashUp 1.2s ease forwards; }}
    .bq-flash-down {{ animation: bqFlashDown 1.2s ease forwards; }}

    /* Page-fade overlay fade-out, defined as a pure CSS animation
       (ported from Bradley Analytics) rather than a JS-toggled opacity
       transition -- the browser's own rendering engine carries this
       through to completion regardless of whether any JS is still
       around to orchestrate it, so an overlay that's ended up
       invisible/inert by the browser's own doing is harmless to leave
       in the DOM even if its own removal (a JS-timer-dependent step)
       never fires. */
    @keyframes bqFadeOverlayOut {{
        from {{ opacity: 1; }}
        to {{ opacity: 0; }}
    }}
    .bq-fade-overlay {{
        animation: bqFadeOverlayOut 0.5s ease forwards;
        pointer-events: none;
    }}

    /* Removes the +/- step buttons from every number input in the app --
       nobody uses them to click $1,000 up to $1,001 one dollar at a time,
       and they were a little glitchy. Widening the input to reclaim the
       space the buttons used to occupy. */
    [data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] {{
        display: none !important;
    }}
    [data-testid="stNumberInputContainer"] input {{
        width: 100% !important;
    }}
</style>
""", unsafe_allow_html=True)

# Custom sidebar toggle: a glowing circular icon replaces Streamlit's default
# arrows. Clicking it spins the icon, then programmatically clicks Streamlit's
# real native collapse/expand button underneath -- so the actual show/hide
# logic is Streamlit's own (guaranteed correct), just with fully custom UI.
components.html(rf"""
<script>
(function() {{
    const parentDoc = window.parent.document;
    if (parentDoc.__bqSidebarToggleInit) return;
    parentDoc.__bqSidebarToggleInit = true;

    const ICON_SRC = "data:image/png;base64,{TOGGLE_ICON_B64}";

    const fixedIcon = parentDoc.createElement('img');
    fixedIcon.id = 'bq-expand-icon';
    fixedIcon.src = ICON_SRC;
    fixedIcon.title = 'Show sidebar';
    fixedIcon.className = 'bq-toggle-icon';

    // A small labeled button under the floating logo, shown only when the
    // sidebar is closed (same condition, same visibility toggle as the
    // logo itself) -- the logo alone isn't obviously a sidebar toggle to
    // a first-time visitor, so this makes the affordance explicit.
    // Clicking either the logo or this button opens the sidebar; the logo
    // keeps its own spin/breathing animation regardless.
    // The logo and the "SIDE BAR" button are wrapped in one container that
    // acts as a single clickable unit (not just visually adjacent) --
    // clicking anywhere in the wrapper, icon or button, triggers the same
    // expand action. Only one click listener is needed on the wrapper
    // itself rather than checking multiple separate element IDs.
    const toggleWrapper = parentDoc.createElement('div');
    toggleWrapper.id = 'bq-toggle-wrapper';
    toggleWrapper.style.cssText = 'position: fixed; top: 8px; left: 8px; z-index: 999999; display: none; ' +
        'flex-direction: column; align-items: center; gap: 3px; cursor: pointer;';
    toggleWrapper.appendChild(fixedIcon);
    fixedIcon.style.cssText = 'display: block;';

    const sidebarBtn = parentDoc.createElement('div');
    sidebarBtn.id = 'bq-sidebar-btn';
    sidebarBtn.textContent = 'SIDE BAR';
    sidebarBtn.style.cssText = 'margin-top: -9px; padding: 1px 6px; border-radius: 999px; border: 1px solid transparent; ' +
        'background: linear-gradient(135deg, #1a1a1a, #050505) padding-box, ' +
        'linear-gradient(135deg, #B8860B, #F5D370, #B8860B) border-box; ' +
        'color: #ffffff; font-family: Arial, sans-serif; font-weight: bold; font-size: 6px; ' +
        'white-space: nowrap; text-align: center; position: relative; z-index: 1;';
    toggleWrapper.appendChild(sidebarBtn);
    parentDoc.body.appendChild(toggleWrapper);

    function simulateRealClick(el) {{
        const rect = el.getBoundingClientRect();
        const opts = {{ bubbles: true, cancelable: true, view: window.parent,
                        clientX: rect.x + rect.width / 2, clientY: rect.y + rect.height / 2 }};
        el.dispatchEvent(new PointerEvent('pointerdown', opts));
        el.dispatchEvent(new MouseEvent('mousedown', opts));
        el.dispatchEvent(new PointerEvent('pointerup', opts));
        el.dispatchEvent(new MouseEvent('mouseup', opts));
        el.dispatchEvent(new MouseEvent('click', opts));
    }}

    function toggleSidebar(iconEl, action) {{
        if (action === 'collapse') {{
            // Position the fixed icon exactly where the sidebar icon
            // currently sits, so it visually "stays put" as the sidebar
            // disappears rather than jumping to a different spot.
            const rect = iconEl.getBoundingClientRect();
            fixedIcon.style.top = rect.top + 'px';
            fixedIcon.style.left = rect.left + 'px';
        }}
        iconEl.style.transform = action === 'collapse' ? 'rotate(-360deg)' : 'rotate(360deg)';
        setTimeout(() => {{
            iconEl.style.transform = 'rotate(0deg)';
            const selector = action === 'collapse'
                ? '[data-testid="stSidebarCollapseButton"] button'
                : '[data-testid="stExpandSidebarButton"]';
            const btn = parentDoc.querySelector(selector);
            if (btn) simulateRealClick(btn);
        }}, 350);
    }}

    // Event delegation on the PARENT document, in the CAPTURE phase --
    // Streamlit's own radio option component calls stopPropagation() on
    // its click handling (confirmed via direct testing: an identical
    // listener in the bubble phase never fires at all for radio label
    // clicks, while the same listener in the capture phase does), so
    // bubble-phase delegation silently misses these clicks entirely.
    parentDoc.addEventListener('click', function(e) {{
        window.parent.__bqTopTrace = window.parent.__bqTopTrace || [];
        window.parent.__bqTopTrace.push({{targetTag: e.target.tagName, targetId: e.target.id}});
        if (e.target && e.target.id === 'bq-collapse-icon') {{
            toggleSidebar(e.target, 'collapse');
        }} else if (e.target && e.target.closest('#bq-toggle-wrapper')) {{
            toggleSidebar(fixedIcon, 'expand');
        }} else if (e.target) {{
            // Mobile only: auto-close the sidebar after selecting a
            // category, so the user doesn't have to manually collapse it
            // every time to see the page they just navigated to.
            const radioLabel = e.target.closest('label[data-testid="stRadioOption"]');
            if (radioLabel && radioLabel.closest('[data-testid="stSidebar"]') && window.parent.innerWidth <= 640) {{
                // Calls Streamlit's native collapse button directly and
                // synchronously, bypassing toggleSidebar() entirely --
                // that helper has its own internal 350ms delay for a
                // rotation animation that isn't even visible here anyway
                // (the icon is hidden while the sidebar is open), and
                // confirmed via tracing that ANY delay here, whether
                // from this code or from toggleSidebar's own internal
                // timer, never fires: the radio click immediately
                // triggers a Streamlit rerun that recreates this iframe,
                // destroying pending timers before they can run. A
                // synchronous, same-tick call has no such window.
                const nativeBtn = parentDoc.querySelector('[data-testid="stSidebarCollapseButton"] button');
                if (nativeBtn) simulateRealClick(nativeBtn);
            }}
        }}
    }}, true);

    function watchSidebar() {{
        const sidebar = parentDoc.querySelector('[data-testid="stSidebar"]');
        if (!sidebar) {{ setTimeout(watchSidebar, 300); return; }}
        const update = () => {{
            const expanded = sidebar.getAttribute('aria-expanded') === 'true';
            toggleWrapper.style.display = expanded ? 'none' : 'flex';
        }};
        update();
        new MutationObserver(update).observe(sidebar, {{ attributes: true, attributeFilter: ['aria-expanded'] }});
    }}
    watchSidebar();

    // #2: animate every metric value counting up from 0 to its real value,
    // preserving whatever prefix/suffix formatting Streamlit gave it
    // ($, %, commas, decimals).
    function animateMetric(el) {{
        if (el.dataset.bqAnimated) return;
        el.dataset.bqAnimated = '1';
        const raw = el.textContent;
        const match = raw.match(/-?[\d,]+\.?\d*/);
        if (!match) return;
        const target = parseFloat(match[0].replace(/,/g, ''));
        if (isNaN(target)) return;
        const prefix = raw.slice(0, match.index);
        const suffix = raw.slice(match.index + match[0].length);
        const decimals = (match[0].split('.')[1] || '').length;
        const hasComma = match[0].includes(',');
        const start = performance.now();
        const duration = 2000;
        function frame(now) {{
            const p = Math.min(1, (now - start) / duration);
            const eased = 1 - Math.pow(1 - p, 3);
            const val = target * eased;
            const formatted = hasComma
                ? val.toLocaleString(undefined, {{ minimumFractionDigits: decimals, maximumFractionDigits: decimals }})
                : val.toFixed(decimals);
            el.textContent = prefix + formatted + suffix;
            if (p < 1) requestAnimationFrame(frame);
            else el.textContent = raw;
        }}
        requestAnimationFrame(frame);
        // Guarantees the exact correct final text even if the last RAF
        // frame gets skipped or delayed for any reason (confirmed
        // happening: settled value was off by one, e.g. "24+" instead of
        // "25+", with the animated flag still set -- meaning the loop had
        // started but its completing frame never fired).
        setTimeout(() => {{ el.textContent = raw; }}, duration + 50);
    }}
    function scanMetrics(root) {{
        root.querySelectorAll('[data-testid="stMetricValue"]').forEach(animateMetric);
    }}
    scanMetrics(parentDoc);

    // #1/#5/#8/#9: scroll-repeat -- toggles .bq-inview every time the
    // element enters or leaves view, so scrolling away and back replays
    // the animation, instead of the common "only once" pattern.
    // root must be Streamlit's actual scrollable container
    // ([data-testid="stMain"]), not the window -- Streamlit scrolls an
    // inner container, and IntersectionObserver's default root (the
    // viewport) never detects that inner scrolling at all (confirmed
    // via testing).
    function initScrollObserver() {{
        const scrollRoot = parentDoc.querySelector('[data-testid="stMain"]');
        if (!scrollRoot) {{ setTimeout(initScrollObserver, 200); return; }}
        const scrollObserver = new IntersectionObserver((entries) => {{
            entries.forEach((entry) => {{
                entry.target.classList.toggle('bq-inview', entry.isIntersecting);
            }});
        }}, {{ root: scrollRoot, threshold: 0.15 }});
        function watchScrollTargets(root) {{
            const selectors = '[data-testid="stImage"] img';
            root.querySelectorAll(selectors).forEach((el) => scrollObserver.observe(el));
        }}
        watchScrollTargets(parentDoc);
        window.bqScrollObserver = scrollObserver;
        window.bqWatchScrollTargets = watchScrollTargets;
    }}
    initScrollObserver();

    // Streamlit's sidebar is user-resizable by dragging its right edge,
    // and that resized width persists locally for whoever dragged it --
    // this locks it so the width in the CSS above (the native default)
    // can never be changed by anyone.
    function lockSidebarWidth() {{
        const sidebar = parentDoc.querySelector('section[data-testid="stSidebar"]');
        if (!sidebar) return;
        sidebar.querySelectorAll('*').forEach((el) => {{
            if (getComputedStyle(el).cursor === 'col-resize') {{
                el.style.setProperty('pointer-events', 'none', 'important');
                el.style.setProperty('cursor', 'default', 'important');
            }}
        }});
    }}
    lockSidebarWidth();

    // Streamlit's own CSS can't express "gold between two dynamic
    // positions, grey outside them" for a range slider, so this
    // computes the gradient in JS from the handles' own live left%
    // and applies it directly to the track background -- matches
    // Bradley Analytics' identical slider treatment.
    function updateSliderGradient(sliderEl) {{
        const track = sliderEl.querySelector('[role="group"] > div > div:first-child');
        const handles = sliderEl.querySelectorAll('[role="group"] > div > div[style*="left"]');
        if (!track || handles.length < 1) return;
        const positions = Array.from(handles).map(h => parseFloat(h.style.left)).filter(n => !isNaN(n));
        if (positions.length < 1) return;
        if (positions.length === 1) {{
            // Single-value slider (e.g. Risk Analysis' Confidence
            // Level) -- confirmed via screenshot that these have only
            // one handle, which the range-slider logic below requires
            // two of, so this case was silently never gradient-fixed
            // and stayed solid gold end to end instead of grey past
            // the selected value. Filled from 0 to the handle, grey
            // beyond it.
            const hi = positions[0];
            track.style.setProperty('background',
                `linear-gradient(to right, #B8860B 0%, #F5D370 ${{hi/2}}%, #B8860B ${{hi}}%, #3a3a3a ${{hi}}%, #3a3a3a 100%)`,
                'important');
            return;
        }}
        const lo = Math.min(...positions);
        const hi = Math.max(...positions);
        track.style.setProperty('background',
            `linear-gradient(to right, #3a3a3a 0%, #3a3a3a ${{lo}}%, #B8860B ${{lo}}%, #F5D370 ${{(lo+hi)/2}}%, #B8860B ${{hi}}%, #3a3a3a ${{hi}}%, #3a3a3a 100%)`,
            'important');
    }}
    function scanSliders(root) {{
        root.querySelectorAll('[data-testid="stSlider"]').forEach(updateSliderGradient);
    }}
    scanSliders(parentDoc);
    parentDoc.addEventListener('mousemove', () => scanSliders(parentDoc));
    parentDoc.addEventListener('touchmove', () => scanSliders(parentDoc));
    parentDoc.addEventListener('mouseup', () => scanSliders(parentDoc));

    // A separate, permanent interval (not subject to any tick limit
    // elsewhere), since a Streamlit rerun on any widget interaction
    // could recreate the resize handle element.
    setInterval(lockSidebarWidth, 1000);

    // Reports this page's actual content height to whatever page is
    // embedding it (the GitHub Pages site) via postMessage, so that page
    // can resize its iframe to exactly fit the current section instead
    // of using one fixed height for every page. Sent to window.top so it
    // reaches the outermost page regardless of nesting depth.
    function reportHeight() {{
        const container = parentDoc.querySelector('[data-testid="stMainBlockContainer"]');
        const sidebar = parentDoc.querySelector('section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"]');
        if (!container) return;
        const mainHeight = Math.ceil(container.getBoundingClientRect().height) + 60;
        // The sidebar's width is checked first -- confirmed via direct
        // measurement (on the sibling Bradley Analytics project) that a
        // collapsed/hidden sidebar (mobile default) isn't display:none,
        // it's squeezed to ~0px width while still laid out, which wraps
        // every word onto its own line and inflates its content height
        // to 4000+px. Without this check, a hidden sidebar would make
        // the whole page report as far taller than either its visible
        // content or the sidebar actually is.
        const sidebarRect = sidebar ? sidebar.getBoundingClientRect() : null;
        const sidebarHeight = (sidebarRect && sidebarRect.width > 50) ? Math.ceil(sidebarRect.height) + 100 : 0;
        const height = Math.max(mainHeight, sidebarHeight);
        window.top.postMessage({{ type: 'bq-resize', height: height }}, '*');
    }}
    function initHeightReporter() {{
        const container = parentDoc.querySelector('[data-testid="stMainBlockContainer"]');
        const sidebar = parentDoc.querySelector('section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"]');
        if (!container) {{ setTimeout(initHeightReporter, 200); return; }}
        const resizeObserver = new ResizeObserver(() => reportHeight());
        resizeObserver.observe(container);
        if (sidebar) resizeObserver.observe(sidebar);
        reportHeight();
    }}
    initHeightReporter();

    // Category switches (clicking a different sidebar item) re-render the
    // whole main content area over several ticks -- images, fonts, and any
    // freshly-generated chart can each settle a little after the initial
    // DOM swap. ResizeObserver alone can catch most of that, but a
    // switch-triggered burst of re-checks (rather than relying only on
    // whatever resize events happen to fire) makes sure the iframe never
    // gets stuck reporting an in-between height from mid-render. Watches
    // the same radio group's selected option instead of aria-expanded,
    // since that's what actually changes on a category switch.
    function watchCategorySwitch() {{
        const sidebar = parentDoc.querySelector('section[data-testid="stSidebar"]');
        if (!sidebar) {{ setTimeout(watchCategorySwitch, 300); return; }}
        let lastSelected = null;
        const checkSwitch = () => {{
            const selected = sidebar.querySelector('label[data-testid="stRadioOption"][data-selected="true"] p');
            const text = selected ? selected.textContent : null;
            if (text !== lastSelected) {{
                lastSelected = text;
                [100, 400, 900, 1600].forEach((delay) => setTimeout(reportHeight, delay));

                // Re-plays the page fade-in on every switch, including
                // repeat visits to an already-seen page -- same overlay
                // approach as Bradley Analytics (ported from there): a
                // same-color overlay laid directly on top of the content
                // fades itself out via a pure CSS animation (see
                // .bq-fade-overlay in the stylesheet above), rather than
                // depending on stMainBlockContainer's own opacity, which
                // direct testing on the Analytics side found completely
                // unresponsive to JS-driven changes for reasons that
                // never turned up under inspection.
                const freshContainer = parentDoc.querySelector('[data-testid="stMainBlockContainer"]');
                if (freshContainer) {{
                    // Removes any overlay left over from a previous switch
                    // first -- if the component iframe this script itself
                    // runs in gets torn down and recreated by Streamlit's
                    // own re-render, any setTimeout scheduled by the
                    // *previous* instance to remove its own overlay is
                    // lost with it, while the overlay itself (appended to
                    // the parent document, not the iframe's own) survives.
                    parentDoc.querySelectorAll('[data-bq-fade-overlay]').forEach((el) => el.remove());

                    const rect = freshContainer.getBoundingClientRect();
                    const overlay = parentDoc.createElement('div');
                    overlay.setAttribute('data-bq-fade-overlay', '1');
                    overlay.className = 'bq-fade-overlay';
                    // Measured at switch time, before the new page's
                    // content has actually rendered -- padded generously
                    // below (extra 800px) since a taller new page is the
                    // only direction this can go wrong in.
                    overlay.style.cssText = `
                        position: fixed; left: ${{rect.left}}px; top: ${{rect.top}}px;
                        width: ${{rect.width}}px; height: ${{rect.height + 800}}px;
                        background: #0d0d0d; z-index: 9999;
                    `;
                    parentDoc.body.appendChild(overlay);
                    // Best-effort DOM cleanup only -- correctness doesn't
                    // depend on this firing, since the CSS animation above
                    // already guarantees the overlay lands at opacity:0
                    // (invisible, inert) on its own.
                    parentDoc.defaultView.setTimeout(() => overlay.remove(), 650);
                }}
            }}
        }};
        new MutationObserver(checkSwitch).observe(sidebar, {{ subtree: true, attributes: true, attributeFilter: ['data-selected'] }});
    }}
    watchCategorySwitch();

    // Dollar-amount fields: strip "$" out of the label text and show it as
    // a real prefix INSIDE the left edge of the box instead.
    function fixDollarLabels(root) {{
        root.querySelectorAll('[data-testid="stNumberInput"]').forEach((widget) => {{
            const labelP = widget.querySelector('[data-testid="stWidgetLabel"] p');
            const inputContainer = widget.querySelector('[data-testid="stNumberInputContainer"]');
            const input = widget.querySelector('[data-testid="stNumberInputField"]');
            if (!labelP || !inputContainer || !input) return;

            const hasDollarInLabel = labelP.textContent.includes('$');
            const wasMarkedDollar = widget.dataset.bqIsDollarField === '1';
            if (!hasDollarInLabel && !wasMarkedDollar) return;

            if (hasDollarInLabel) {{
                widget.dataset.bqIsDollarField = '1';
                labelP.textContent = labelP.textContent
                    .replace(/\s*\([^)]*\$[^)]*\)/g, '')
                    .replace(/\$/g, '')
                    .trim();
            }}

            // Idempotent by actual DOM state, not a flag -- a flag set
            // before confirming the append actually succeeded permanently
            // blocked every retry on a silent failure (Streamlit briefly
            // replacing the container mid-operation, confirmed happening).
            if (inputContainer.querySelector('.bq-dollar-prefix')) return;
            inputContainer.style.position = 'relative';
            input.style.paddingLeft = '24px';
            const dollarSpan = parentDoc.createElement('span');
            dollarSpan.className = 'bq-dollar-prefix';
            dollarSpan.textContent = '$';
            dollarSpan.style.cssText = 'position:absolute; left:12px; top:50%; ' +
                'transform:translateY(calc(-50% - 1.5px)); color:#f0f0f0; font:14px "Source Sans", sans-serif; ' +
                'pointer-events:none; z-index:2;';
            inputContainer.appendChild(dollarSpan);
        }});
    }}
    fixDollarLabels(parentDoc);
    // The component iframe itself loads asynchronously after the main
    // Streamlit app renders, so number inputs can briefly show raw
    // values (1000 instead of $1,000) before this script's first pass
    // catches them -- previously only caught by the next 400ms poll
    // tick, occasionally visible long enough that a refresh felt
    // needed. These staggered early retries catch it much sooner.
    [0, 50, 150, 300, 600].forEach((delay) => {{
        setTimeout(() => {{
            fixDollarLabels(parentDoc);
            fixPercentSuffixes(parentDoc);
            addCommaFormattingToAll(parentDoc);
        }}, delay);
    }});

    // Percent fields: position "%" right after the digits, measuring the
    // actual rendered text width (fixed positions don't work since values
    // like "6.00" and "100.00" have very different widths).
    const bqMeasureCanvas = parentDoc.createElement('canvas');
    const bqMeasureCtx = bqMeasureCanvas.getContext('2d');
    function measureTextWidth(text, font) {{
        bqMeasureCtx.font = font;
        return bqMeasureCtx.measureText(text).width;
    }}
    function positionPercentSuffix(input, suffixSpan) {{
        const font = getComputedStyle(input).font || '16px sans-serif';
        const width = measureTextWidth(input.value || '0', font);
        const inputPaddingLeft = parseFloat(getComputedStyle(input).paddingLeft) || 12;
        suffixSpan.style.left = (inputPaddingLeft + width + 3) + 'px';
    }}
    function fixPercentSuffixes(root) {{
        root.querySelectorAll('.bq-pct-marker').forEach((marker) => {{
            const key = marker.getAttribute('data-target-key');
            const container = parentDoc.querySelector('.st-key-' + key);
            if (!container) return;
            const input = container.querySelector('[data-testid="stNumberInputField"]');
            const numInputContainer = container.querySelector('[data-testid="stNumberInputContainer"]');
            if (!input || !numInputContainer) return;
            if (numInputContainer.querySelector('.bq-pct-suffix')) return;
            input.style.paddingRight = '30px';
            const suffixSpan = parentDoc.createElement('span');
            suffixSpan.className = 'bq-pct-suffix';
            suffixSpan.textContent = '%';
            suffixSpan.style.cssText = 'position:absolute; top:50%; transform:translateY(calc(-50% - 1.5px)); ' +
                'color:#f0f0f0; font:14px "Source Sans", sans-serif; pointer-events:none; z-index:2;';
            numInputContainer.style.position = 'relative';
            numInputContainer.appendChild(suffixSpan);
            positionPercentSuffix(input, suffixSpan);
            if (!input.dataset.bqPctListenerAttached) {{
                input.dataset.bqPctListenerAttached = '1';
                input.addEventListener('input', () => positionPercentSuffix(input, suffixSpan));
            }}
        }});
    }}
    fixPercentSuffixes(parentDoc);

    // Thousands-separator commas ($7000.00 -> $7,000.00). native
    // type="number" inputs reject any value containing commas outright,
    // so commas can never be written into the real input directly. Uses a
    // display-only overlay showing the comma-formatted text instead: the
    // real input's own text is made transparent while the overlay shows
    // on top; focusing the field swaps back to the real, plain-digit text
    // so editing is never disrupted by commas appearing mid-edit.
    function formatWithCommas(value) {{
        const parts = value.split('.');
        parts[0] = parts[0].replace(/\B(?=(\d{{3}})+(?!\d))/g, ',');
        return parts.join('.');
    }}
    function addCommaFormatting(input) {{
        if (input.dataset.bqCommaSetup) return;
        input.dataset.bqCommaSetup = '1';
        const overlay = parentDoc.createElement('div');
        overlay.className = 'bq-comma-overlay';
        const cs = getComputedStyle(input);
        overlay.style.cssText = 'position:absolute; top:0; left:0; width:100%; height:100%; ' +
            'pointer-events:none; color:' + cs.color + '; font:' + cs.font + '; ' +
            'padding-top:' + cs.paddingTop + '; padding-right:' + cs.paddingRight + '; ' +
            'padding-bottom:' + cs.paddingBottom + '; padding-left:' + cs.paddingLeft + '; ' +
            'box-sizing:' + cs.boxSizing + '; line-height:' + cs.lineHeight + '; ' +
            'display:block; white-space:nowrap; text-align:' + cs.textAlign + '; z-index:1;';
        const parent = input.parentElement;
        if (getComputedStyle(parent).position === 'static') parent.style.position = 'relative';
        parent.insertBefore(overlay, input);
        function showFormatted() {{
            overlay.textContent = formatWithCommas(input.value || '0');
            overlay.style.visibility = 'visible';
            input.style.setProperty('color', 'transparent', 'important');
        }}
        function showRaw() {{
            overlay.style.visibility = 'hidden';
            input.style.removeProperty('color');
        }}
        input.addEventListener('focus', showRaw);
        input.addEventListener('blur', showFormatted);
        if (parentDoc.activeElement !== input) showFormatted();
        else showRaw();
    }}
    function addCommaFormattingToAll(root) {{
        root.querySelectorAll('[data-testid="stNumberInputField"]').forEach(addCommaFormatting);
    }}
    addCommaFormattingToAll(parentDoc);

    let bqScanCount = 0;
    const bqScanInterval = setInterval(() => {{
        fixDollarLabels(parentDoc);
        fixPercentSuffixes(parentDoc);
        addCommaFormattingToAll(parentDoc);
        scanSliders(parentDoc);
        bqScanCount++;
        if (bqScanCount > 300) clearInterval(bqScanInterval);
    }}, 400);

    new MutationObserver((mutations) => {{
        for (const m of mutations) {{
            m.addedNodes.forEach((node) => {{
                if (node.nodeType !== 1) return;
                if (node.matches && node.matches('[data-testid="stMetricValue"]')) animateMetric(node);
                if (node.querySelectorAll) scanMetrics(node);
                if (node.matches && node.matches('[data-testid="stImage"] img')) {{
                    if (window.bqScrollObserver) window.bqScrollObserver.observe(node);
                }}
                if (node.querySelectorAll && window.bqWatchScrollTargets) window.bqWatchScrollTargets(node);
                if (node.matches && node.matches('[data-testid="stNumberInput"]')) fixDollarLabels(node.parentElement || parentDoc);
                if (node.querySelectorAll) fixDollarLabels(node);
                if (node.querySelectorAll) fixPercentSuffixes(node);
                if (node.querySelectorAll) addCommaFormattingToAll(node);
                if (node.querySelectorAll) scanSliders(node);
            }});
        }}
    }}).observe(parentDoc.body, {{ childList: true, subtree: true }});
}})();
</script>
""", height=0)


def stock_market_header():
    """
    One line: a small breathing green dot, the "Stock Market" title (sized
    to match every other page's st.title() exactly -- 44px Playfair
    Display, weight 500, white), and the volume equalizer bars, all
    inline together via flexbox rather than Streamlit's own st.title()
    (which can't share a line with other elements).
    """
    gold = "linear-gradient(180deg,#F5D370,#B8860B)"
    bar_colors = [gold, gold, "#00C805", gold, "#FF5000", gold, "#00C805", gold]
    bars_html = "".join(
        f'<div style="width:5px;background:{c};border-radius:2px;'
        f'animation:bqEqBar 1.2s ease-in-out infinite {i * 0.15}s;"></div>'
        for i, c in enumerate(bar_colors)
    )
    st.markdown(f"""
    <div class="bq-stock-header-row" style="display:flex; align-items:center; gap:16px; margin-bottom:8px;">
      <div class="bq-stock-header-dot" style="width:17px; height:17px; border-radius:50%; background:#00C805;
                  animation: bqGreenDotBreathe 2.6s ease-in-out infinite; flex-shrink:0;"></div>
      <span style="font-family:'Playfair Display', serif; font-weight:500; font-size:44px; color:#ffffff; line-height:1.15;">Stock Market</span>
      <div class="bq-stock-header-eq" style="display:flex; align-items:flex-end; gap:4px; height:34px; margin-left:8px;">{bars_html}</div>
    </div>
    <style>
    @media (max-width: 640px) {{
        .bq-stock-header-dot, .bq-stock-header-eq {{ display: none !important; }}
    }}
    @keyframes bqGreenDotBreathe {{
        0%, 100% {{ filter: drop-shadow(0 0 2px rgba(0, 200, 5, 0.4)); opacity: 0.8; }}
        50% {{ filter: drop-shadow(0 0 8px rgba(0, 200, 5, 0.9)); opacity: 1; }}
    }}
    @keyframes bqEqBar {{ 0%, 100% {{ height:20%; }} 50% {{ height:90%; }} }}
    </style>
    """, unsafe_allow_html=True)


def stock_ticker():
    """
    A continuously, seamlessly scrolling ticker tape -- double the
    original height (34px -> 68px) with proportionally larger text,
    Playfair Display Medium instead of Times New Roman, showing percent
    change (e.g. "SPY ^ 3.73%"). Uses a single set of symbols duplicated
    exactly once, translated exactly -100% -- the standard technique for
    a genuinely gapless infinite loop.

    Fetches real percent changes server-side via yfinance (the same
    proven data source already used successfully elsewhere in this app,
    e.g. Stock Trend Analysis). Uses the last two available trading days'
    closing prices rather than a simple "current vs previous close"
    snapshot -- this handles weekends correctly on its own: checked on a
    Saturday or Sunday, the last two available closes are Thursday's and
    Friday's, so the computed change naturally IS Friday's actual daily
    change, without needing explicit day-of-week branching. On a trading
    day it naturally gives the current day's change so far. Cached for 5
    minutes so the ticker doesn't trigger a fresh fetch on every rerun.
    Any symbol whose fetch fails falls back to a clearly-different static
    value individually, without blocking the others.
    """
    symbols = ["AAPL", "TSLA", "SPY", "VOO", "IVV", "BTC-USD", "NVDA", "MSFT", "AMZN", "GOOGL"]
    display_names = {"BTC-USD": "BTC"}
    fallback_pcts = {"AAPL": 0.42, "TSLA": -1.15, "SPY": 0.31, "VOO": 0.30, "IVV": 0.32,
                      "BTC-USD": -0.85, "NVDA": 0.95, "MSFT": 0.28, "AMZN": -0.36, "GOOGL": 0.51}

    @st.cache_data(ttl=300, show_spinner=False)
    def fetch_ticker_data(syms: tuple) -> dict:
        import yfinance as yf
        results = {}
        for sym in syms:
            try:
                hist = yf.Ticker(sym).history(period="5d")
                closes = hist["Close"].dropna()
                if len(closes) >= 2:
                    prev, current = closes.iloc[-2], closes.iloc[-1]
                    results[sym] = ((current - prev) / prev) * 100
            except Exception:
                pass  # this symbol falls back individually below
        return results

    live_data = fetch_ticker_data(tuple(symbols))

    def render_item(sym):
        pct = live_data.get(sym, fallback_pcts[sym])
        up = pct >= 0
        color = "#00C805" if up else "#FF5000"
        arrow = "▲" if up else "▼"
        name = display_names.get(sym, sym)
        return (f'<span style="color:#f0f0f0;margin-right:48px">{name} '
                f'<span style="color:{color}">{arrow} {abs(pct):.2f}%</span></span>')

    row_html = "".join(render_item(sym) for sym in symbols)
    st.markdown(f"""
    <div style="height:68px;background:#050505;border-radius:8px;overflow:hidden;
                display:flex;align-items:center;margin-bottom:12px;width:100%;">
      <div style="display:flex;animation:bqTickerScroll 22s linear infinite;">
        <div style="white-space:nowrap;font-family:'Playfair Display',serif;font-weight:500;font-size:26px;">{row_html}</div>
        <div style="white-space:nowrap;font-family:'Playfair Display',serif;font-weight:500;font-size:26px;">{row_html}</div>
      </div>
    </div>
    <style>
    @keyframes bqTickerScroll {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-50%); }} }}
    </style>
    """, unsafe_allow_html=True)


def news_crawl():
    """
    A secondary, slower ticker crawl for market headlines -- double the
    original height (24px -> 48px) with proportionally larger text. Most
    free news APIs either require a key or block direct browser fetches
    via CORS (confirmed as a real, common restriction, not a hypothetical
    one) -- this cannot be tested end to end from the development
    sandbox either, which has no general internet access. Falls back to
    a small set of clearly-labeled illustrative headlines if no live,
    keyless, CORS-open source is reachable, rather than silently failing
    or overclaiming.
    """
    st.markdown("""
    <div style="height:48px;background:#050505;border-radius:8px;overflow:hidden;
                display:flex;align-items:center;margin-bottom:12px;width:100%;">
      <div id="bqNewsCrawl" style="display:flex;animation:bqTickerScroll 26s linear infinite;">
        <div style="white-space:nowrap;color:#c9c9c9;font-size:20px;padding-right:60px;">Loading market headlines...</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    components.html("""
    <script>
    (function() {
        const parentDoc = window.parent.document;
        if (parentDoc.__bqNewsCrawlInit) return;
        parentDoc.__bqNewsCrawlInit = true;
        const fallback = "Markets react to the latest Fed commentary \u00b7 Big tech earnings season " +
            "in focus \u00b7 Treasury yields hold steady \u00b7 Energy sector sees renewed volatility " +
            "\u00b7 (Illustrative headlines -- live feed unavailable)";
        function setCrawl(text) {
            const el = parentDoc.getElementById('bqNewsCrawl');
            if (!el) return;
            el.innerHTML =
                '<div style="white-space:nowrap;color:#c9c9c9;font-size:20px;padding-right:60px;">' + text + '</div>' +
                '<div style="white-space:nowrap;color:#c9c9c9;font-size:20px;padding-right:60px;">' + text + '</div>';
        }
        // Attempt real, recent headlines via Yahoo Finance's public search
        // endpoint (returns a newsCount of recent articles, no key
        // required). Falls back to the static illustrative set above if
        // this fails or returns nothing usable -- this specific endpoint
        // and its CORS behavior could not be verified end to end from the
        // development sandbox, which has no general internet access.
        fetch("https://query1.finance.yahoo.com/v1/finance/search?q=stock%20market&newsCount=6&quotesCount=0")
            .then((r) => r.json())
            .then((data) => {
                const news = data.news || [];
                const headlines = news.map((n) => n.title).filter(Boolean).slice(0, 6);
                if (headlines.length >= 3) {
                    setCrawl(headlines.join(" \u00b7 "));
                } else {
                    setCrawl(fallback);
                }
            })
            .catch(() => setCrawl(fallback));
    })();
    </script>
    """, height=0)


def simulated_price_params(ticker: str) -> tuple:
    """
    Returns (daily_drift, daily_volatility) for the offline simulated-data
    fallback, classified by ticker so a crypto symbol and a broad index
    fund don't get identical statistical characteristics just because they
    share the same fallback code path -- only the specific random sequence
    should differ by ticker, not the underlying volatility regime.
    """
    t = ticker.upper().replace("-USD", "").replace("-USDT", "")
    crypto = {"BTC", "ETH", "DOGE", "SOL", "XRP", "ADA", "AVAX", "SHIB", "LTC", "BNB", "MATIC", "DOT"}
    broad_index = {"SPY", "VOO", "IVV", "VTI", "QQQ", "DIA", "IWM", "^GSPC", "^DJI", "^IXIC"}
    if t in crypto:
        return 0.0012, 0.045  # crypto: high drift, high volatility
    if t in broad_index:
        return 0.0003, 0.009  # broad index: low drift, low volatility
    return 0.0004, 0.018  # individual stock: moderate, the old default


def show_image_if_exists(path: str, caption: str = ""):
    if path and os.path.exists(path):
        st.image(path, caption=caption, width="stretch")


def _save_to_tableau_slot(chart_path: str, source_label: str):
    """Actually writes the chart into a slot -- shared by the manual
    'Add to Tableau Dashboard' button and the '+' auto-generate flow,
    so both paths save identically rather than duplicating this logic."""
    with open(chart_path, "rb") as f:
        image_bytes = f.read()

    target_slot = st.session_state.get("tableau_target_slot")
    if target_slot is not None and st.session_state.tableau_slots[target_slot] is None:
        slot_idx = target_slot
    else:
        empty_slots = [i for i, s in enumerate(st.session_state.tableau_slots) if s is None]
        if not empty_slots:
            st.warning("All 6 Tableau Dashboard slots are full -- remove one first (on the Tableau Dashboard page) to add this.")
            return
        slot_idx = empty_slots[0]

    st.session_state.tableau_slots[slot_idx] = {"image_bytes": image_bytes, "source": source_label}
    st.session_state["tableau_target_slot"] = None


def add_to_tableau_dashboard(chart_path: str, source_label: str, widget_key: str):
    """
    A button that saves this chart into the Tableau Dashboard collage --
    either a specific slot (if the person arrived here via the '+'
    button on an empty slot, which remembers which one to fill) or the
    first open slot otherwise. Reads the chart's PNG bytes directly
    from its saved file path, since Bradley Quant's charts are saved
    to disk (see charts.py / show_image_if_exists() above) rather than
    kept as figure objects the way Bradley Analytics' are.

    Also auto-fires (skipping the button entirely) when the person
    arrived via the Tableau Dashboard "+" button and picked this exact
    tool -- tableau_auto_generate carries the tool name they picked, so
    this only auto-adds for the one tool actually requested, not every
    chart on the page.
    """
    if "tableau_slots" not in st.session_state:
        st.session_state.tableau_slots = [None] * 6

    if not chart_path or not os.path.exists(chart_path):
        return

    auto_tool = st.session_state.get("tableau_auto_generate")
    if auto_tool == widget_key:
        _save_to_tableau_slot(chart_path, source_label)
        st.session_state["tableau_auto_generate"] = None
        st.session_state["tableau_return_to_dashboard"] = True
        st.rerun()

    if st.button("Add to Tableau Dashboard", key=f"{widget_key}_tableau_btn", use_container_width=True):
        _save_to_tableau_slot(chart_path, source_label)
        st.success("Added to Tableau Dashboard.")


def info_card(title: str, body: str):
    """
    Replaces st.info()/st.warning() with a titled, gradient-gold-bordered
    card matching the site's feature-card style, instead of Streamlit's
    default flat blue/olive fill boxes.
    """
    body_clean = " ".join(body.split())  # collapse newlines/indentation into flowing text
    st.markdown(f"""
    <div class="bq-info-card">
      <div class="bq-info-card-title">{title}</div>
      <div class="bq-info-card-body">{body_clean}</div>
    </div>
    """, unsafe_allow_html=True)


def score_ring(score: float, label: str = ""):
    """
    An animated circular progress ring filling from 0 to the given 0-100
    score, with the number itself in bold Times New Roman gradient gold at
    the center -- an alternative/companion to the radar chart for a single
    headline composite score.
    """
    circumference = 289  # 2 * pi * r, r=46
    offset = circumference - (circumference * min(max(score, 0), 100) / 100)
    st.markdown(f"""
    <div style="display:flex; flex-direction:column; align-items:center; gap:6px; margin: 12px 0;">
      <svg width="120" height="120" viewBox="0 0 110 110">
        <circle cx="55" cy="55" r="46" fill="none" stroke="#222" stroke-width="8"/>
        <circle cx="55" cy="55" r="46" fill="none" stroke="url(#bqRingGrad)" stroke-width="8"
                stroke-linecap="round" stroke-dasharray="{circumference}"
                stroke-dashoffset="{circumference}" transform="rotate(-90 55 55)">
          <animate attributeName="stroke-dashoffset" from="{circumference}" to="{offset}"
                    dur="1.2s" fill="freeze" calcMode="spline" keySplines="0.2 0.8 0.3 1"/>
        </circle>
        <defs>
          <linearGradient id="bqRingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#8a6508"/>
            <stop offset="50%" stop-color="#F5D370"/>
            <stop offset="100%" stop-color="#8a6508"/>
          </linearGradient>
        </defs>
        <text x="55" y="62" text-anchor="middle" font-family="'Times New Roman', serif"
              font-weight="bold" font-size="24" fill="url(#bqRingGrad)">{score:.0f}</text>
      </svg>
      {f'<div style="font-size:0.85rem; color:#c9c9c9;">{label}</div>' if label else ''}
    </div>
    """, unsafe_allow_html=True)


def pct_input(container, label: str, value_as_percent: float, key: str = None, decimals: int = 2):
    """
    A percent-style number input: shown as e.g. "6.00" with a "%" suffix
    rendered INSIDE the box, positioned dynamically right after the digits
    (via JS measuring the actual rendered text width, since the number's
    length varies), but returns the 0-1 fraction (0.06) that the
    calculation functions expect. value_as_percent is the DISPLAY value,
    e.g. pass 6.0 for a 6% default. Steps by 1.0 so the +/- buttons move
    by whole percentage points.
    """
    auto_key = key or f"pct_{re.sub(r'[^a-zA-Z0-9]+', '_', label).strip('_').lower()}"
    raw = container.number_input(label, value=value_as_percent, format=f"%.{decimals}f",
                                  step=1.0, key=auto_key)
    container.markdown(f"""
    <style>
    div[data-testid="stElementContainer"].st-key-{auto_key} {{ position: relative; }}
    </style>
    <div class="bq-pct-marker" data-target-key="{auto_key}" style="display:none"></div>
    """, unsafe_allow_html=True)
    return raw / 100


CATEGORIES = [
    "Home",
    "AI Financial Guide",
    "Classical Finance",
    "Quant Finance",
    "Personal Finance & Planning",
    "Corporate Finance & Valuation",
    "Real Estate",
    "Personal Finance Guide",
    "Stock Market",
    "Tableau Dashboard",
    "Guide",
    "Glossary",
]

st.sidebar.markdown(f"""
<div class="bq-sidebar-header" style="display:flex; align-items:center; gap:10px; margin-bottom:0.1rem;">
  <img id="bq-collapse-icon" src="data:image/png;base64,{TOGGLE_ICON_B64}" title="Hide sidebar"
       class="bq-toggle-icon">
  <span class="bq-sidebar-title" style="font-family:'Playfair Display', serif; font-weight:500; font-size:1.75rem; color:#ffffff;">Bradley Quant</span>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown(
    '<p style="font-size:0.95rem; font-weight:300; line-height:1.5; color:#9a9a9a; '
    'margin-top:-8px; margin-bottom:0.6rem;">Bradley Quant Finance Software Engine</p>',
    unsafe_allow_html=True,
)
# Applies any pending programmatic navigation (from nav_to(), called on
# a later page) before the radio widget instantiates -- confirmed via
# direct testing (both here and on the sibling Bradley Analytics
# project) that Streamlit blocks ANY assignment to a widget-backed
# session_state key once that widget already exists in the current
# run. This was a real, pre-existing bug in nav_to() -- it directly
# set category_radio, which would have thrown the same exception for
# the existing Guide/Glossary link buttons too, not just the new
# Tableau Dashboard "+" button that surfaced it.
if st.session_state.get("pending_nav_target"):
    st.session_state["category_radio"] = st.session_state.pop("pending_nav_target")
    pending_tool = st.session_state.pop("pending_nav_tool", None)
    if pending_tool:
        st.session_state[f"tool_select__{st.session_state['category_radio']}"] = pending_tool
category = st.sidebar.radio("Category", CATEGORIES, label_visibility="collapsed", key="category_radio")


def nav_to(target_category: str, target_tool: str = None):
    """Used by Guide/Glossary link buttons to jump straight to a calculator."""
    st.session_state["pending_nav_target"] = target_category
    if target_tool:
        st.session_state["pending_nav_tool"] = target_tool
    st.rerun()


# After the "+" button's auto-generate flow finishes (add_to_tableau_dashboard
# saved the chart and set this flag), bounces straight back to the Tableau
# Dashboard page so the person sees their new chart in place, instead of
# being left sitting on whatever tool's page just ran.
if st.session_state.get("tableau_return_to_dashboard"):
    st.session_state["tableau_return_to_dashboard"] = False
    nav_to("Tableau Dashboard")


def nav_to_id(nav_id: str):
    """Looks up a short nav id in NAV_MAP and jumps there."""
    target_category, target_tool = NAV_MAP[nav_id]
    nav_to(target_category, target_tool)


# =============================================================================
# HOME
# =============================================================================
if category == "Home":
    banner_path = os.path.join(os.path.dirname(__file__), "..", "assets", "banner.png")
    if os.path.exists(banner_path):
        with st.container(key="home_banner"):
            st.image(banner_path, use_container_width=True)
    st.subheader("Bradley Quant Finance Software Engine")
    st.write(
        "An interactive dashboard covering classical finance, quantitative finance, "
        "personal financial planning, corporate valuation, real estate, and live stock "
        "market analysis, all built on the same calculation engine."
    )
    col1, col2, col3 = st.columns(3)
    col1.metric("Calculators", "25+")
    col2.metric("Visualization Types", "20+")
    col3.metric("Categories", "7")
    info_card("Getting Started",
        "Pick a category from the sidebar to get started. Every calculator here uses the "
        "exact same underlying Python functions as the terminal version of this project -- "
        "same formulas, same results, just with an interactive interface and inline charts.")
    info_card("A Note on Advice",
        "Several tools in this dashboard (Personal Finance Guide especially) are standard "
        "textbook math, not advice from a licensed financial advisor, CFP, or tax professional. "
        "Verify anything real against current rules or a licensed professional before acting on it.")


# =============================================================================
# CLASSICAL FINANCE
# =============================================================================
elif category == "Classical Finance":
    st.title("Classical Finance")
    tool = st.selectbox("Choose a tool", [
        "Time Value of Money", "Bond Pricing / YTM", "Capital Budgeting (NPV/IRR)",
        "Options Payoff", "Progressive Tax Calculator", "Risk & Portfolio Statistics",
    ], key="tool_select__Classical Finance")

    if tool == "Time Value of Money":
        st.write("FV = PV(1+r)^n -- the foundational time-value-of-money formula.")
        c1, c2, c3 = st.columns(3)
        pv = c1.number_input("Present Value ($)", value=1000.0, step=1.0)
        r = pct_input(c2, "Annual Rate", 6.0)
        n = c3.number_input("Years", value=10.0, step=1.0)
        if st.button("Calculate", key="tvm") or st.session_state.get("tableau_auto_generate") == "tableau_time_value_of_money":
            fv = tvm.fv_lump_sum(pv, r, n)
            st.metric("Future Value", f"${fv:,.2f}")
            path = tables.transparent_table(
                ["Metric", "Value"], [["PV", f"${pv:,.2f}"], ["Rate", f"{r:.2%}"], ["Years", f"{n:.0f}"],
                                       ["Future Value", f"${fv:,.2f}"]],
                title="Time Value of Money", filename="st_tvm_table.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Time Value of Money", "tableau_time_value_of_money")

    elif tool == "Bond Pricing / YTM":
        st.write("Prices a coupon-paying bond and shows its yield sensitivity.")
        c1, c2, c3, c4 = st.columns(4)
        face = c1.number_input("Face Value ($)", value=1000.0, step=1.0)
        coupon_rate = pct_input(c2, "Coupon Rate", 6.25)
        ytm = pct_input(c3, "YTM", 5.5)
        n = c4.number_input("Years to Maturity", value=18.0, step=1.0)
        if st.button("Calculate", key="bonds") or st.session_state.get("tableau_auto_generate") == "tableau_bond_pricing_ytm":
            price = bonds.bond_price(face, coupon_rate, ytm, n)
            st.metric("Bond Price", f"${price:,.2f}")

            duration_result = bonds.bond_duration_convexity(face, coupon_rate, ytm, n)
            c1, c2, c3 = st.columns(3)
            c1.metric("Macaulay Duration", f"{duration_result['macaulay_duration']:.2f} yrs")
            c2.metric("Modified Duration", f"{duration_result['modified_duration']:.2f}")
            c3.metric("Convexity", f"{duration_result['convexity']:.2f}")
            st.caption(
                f"A quick estimate: a 1% rise in rates moves this bond's price by roughly "
                f"{-duration_result['modified_duration']:.2f}% (modified duration alone) -- "
                f"convexity refines that further for bigger rate moves."
            )

            ytms = [ytm + d for d in [-0.02, -0.01, -0.005, 0, 0.005, 0.01, 0.02]]
            prices = [bonds.bond_price(face, coupon_rate, y, n) for y in ytms]
            path = charts.line_trend_chart(ytms, {"Bond Price": prices}, "Bond Price Sensitivity to Yield",
                                            "YTM", "Price ($)", filename="st_bond_sensitivity.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Bond Pricing / YTM", "tableau_bond_pricing_ytm")

    elif tool == "Capital Budgeting (NPV/IRR)":
        st.write("Decide whether a project is worth funding.")
        c1, c2, c3, c4 = st.columns(4)
        initial = c1.number_input("Initial Investment ($, negative)", value=-350.0, step=1.0)
        cf = c2.number_input("Annual Cash Flow ($)", value=115.5, step=1.0)
        n = c3.number_input("Number of Years", value=10, step=1)
        rate = pct_input(c4, "Discount Rate", 8.0)
        if st.button("Calculate", key="capbud") or st.session_state.get("tableau_auto_generate") == "tableau_capital_budgeting_npv_irr":
            cash_flows = [initial] + [cf] * int(n)
            npv = capital_budgeting.npv(rate, cash_flows)
            irr = capital_budgeting.irr(cash_flows)
            c1, c2 = st.columns(2)
            c1.metric("NPV", f"${npv:,.2f}")
            c2.metric("IRR", f"{irr:.2%}")
            path = charts.waterfall_chart([str(y) for y in range(int(n) + 1)], cash_flows,
                                           "Cash Flow Build-Up", filename="st_capbud_waterfall.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Capital Budgeting (NPV/IRR)", "tableau_capital_budgeting_npv_irr")

    elif tool == "Options Payoff":
        st.write("Profit/loss diagram for buying or writing a call or put.")
        c1, c2 = st.columns(2)
        option_type = c1.selectbox("Option Type", ["call", "put"])
        position = c2.selectbox("Position", ["long", "short"])
        c1, c2, c3 = st.columns(3)
        strike = c1.number_input("Strike Price ($)", value=40.85, step=1.0)
        spot = c2.number_input("Spot Price at Expiration ($)", value=50.0, step=1.0)
        premium = c3.number_input("Premium ($)", value=1.35, step=1.0)
        if st.button("Calculate", key="options") or st.session_state.get("tableau_auto_generate") == "tableau_options_payoff":
            fn_map = {
                ("call", "long"): options.long_call_profit, ("call", "short"): options.short_call_profit,
                ("put", "long"): options.long_put_profit, ("put", "short"): options.short_put_profit,
            }
            profit = fn_map[(option_type, position)](strike, spot, premium)
            st.metric("Profit / Loss", f"${profit:,.2f}")
            path = charts.plot_option_payoff(strike, premium, option_type, position,
                                              filename="st_option_payoff.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Options Payoff", "tableau_options_payoff")

    elif tool == "Progressive Tax Calculator":
        st.write("2024 single-filer federal brackets (illustrative -- update for the current tax year).")
        income = st.number_input("Taxable Income ($)", value=140000.0, step=1.0)
        if st.button("Calculate", key="taxes") or st.session_state.get("tableau_auto_generate") == "tableau_progressive_tax_calculator":
            brackets = [(11600, 0.10), (47150, 0.12), (100525, 0.22), (191950, 0.24),
                        (243725, 0.32), (609350, 0.35), (float("inf"), 0.37)]
            result = taxes.progressive_tax(income, brackets)
            c1, c2 = st.columns(2)
            c1.metric("Total Tax", f"${result['total_tax']:,.2f}")
            c2.metric("Effective Rate", f"{result['effective_rate']:.2%}")
            labels = [f"{b['rate']:.0%} bracket" for b in result["breakdown"]]
            values = [b["tax"] for b in result["breakdown"]]
            path = charts.bar_chart(labels, values, "Tax Owed by Bracket", "$", filename="st_taxes_bar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Progressive Tax Calculator", "tableau_progressive_tax_calculator")

    elif tool == "Risk & Portfolio Statistics":
        st.write("Expected return, variance, and standard deviation from economic scenarios.")
        n = st.number_input("Number of Scenarios", value=3, min_value=2, step=1)
        rets, probs = [], []
        for i in range(int(n)):
            c1, c2 = st.columns(2)
            rets.append(pct_input(c1, f"Scenario {i+1} Return", 0.0, key=f"ret{i}"))
            probs.append(pct_input(c2, f"Scenario {i+1} Probability", 0.0, key=f"prob{i}"))
        if st.button("Calculate", key="riskstats"):
            er = risk_stats.expected_return(rets, probs)
            sd = risk_stats.std_dev(rets, probs)
            c1, c2 = st.columns(2)
            c1.metric("Expected Return", f"{er:.2%}")
            c2.metric("Std Dev", f"{sd:.2%}")


# =============================================================================
# QUANT FINANCE
# =============================================================================
elif category == "Quant Finance":
    st.title("Quant Finance")
    tool = st.selectbox("Choose a tool", [
        "Portfolio Optimization (Markowitz)", "Option Pricing (Black-Scholes vs Monte Carlo)",
        "Risk Analysis (VaR/CVaR)", "Risk-Adjusted Performance",
        "Option Greeks", "CAPM Expected Return", "Kelly Criterion",
        "Black-Litterman Model", "Merton Credit Risk Model",
    ], key="tool_select__Quant Finance")

    if tool == "Portfolio Optimization (Markowitz)":
        st.write("Classical mean-variance optimization using mock 4-asset data "
                 "(wire in real data via the Stock Market section for live analysis).")
        if st.button("Run Optimization", key="portopt") or st.session_state.get("tableau_auto_generate") == "tableau_portfolio_optimization_markowi":
            import numpy as np
            mean_returns = np.array([0.08, 0.12, 0.10, 0.15])
            vols = np.array([0.15, 0.25, 0.18, 0.30])
            corr = np.array([[1.0, 0.3, 0.2, 0.1], [0.3, 1.0, 0.4, 0.2],
                              [0.2, 0.4, 1.0, 0.3], [0.1, 0.2, 0.3, 1.0]])
            cov_matrix = np.outer(vols, vols) * corr
            result = portfolio_optimization.classical_min_variance(mean_returns, cov_matrix)
            frontier = portfolio_optimization.efficient_frontier(mean_returns, cov_matrix)
            c1, c2 = st.columns(2)
            c1.metric("Expected Return", f"{result['expected_return']:.2%}")
            c2.metric("Volatility", f"{result['volatility']:.2%}")
            st.write("Optimal Weights:", {a: round(float(w), 4) for a, w in
                                           zip(["Asset A", "Asset B", "Asset C", "Asset D"], result["weights"])})
            path = charts.plot_efficient_frontier(frontier, filename="st_efficient_frontier.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Portfolio Optimization (Markowitz)", "tableau_portfolio_optimization_markowi")

    elif tool == "Option Pricing (Black-Scholes vs Monte Carlo)":
        st.write("Three different pricing methods that should agree with each other (for a European option).")
        c1, c2, c3, c4, c5 = st.columns(5)
        spot = c1.number_input("Spot Price ($)", value=100.0, step=1.0)
        strike = c2.number_input("Strike Price ($)", value=105.0, step=1.0)
        r = pct_input(c3, "Risk-Free Rate", 5.0)
        sigma = pct_input(c4, "Volatility", 20.0)
        t = c5.number_input("Time to Expiration (yrs)", value=1.0, step=1.0)
        american = st.checkbox(
            "American-style (early exercise allowed)",
            help="Black-Scholes and Monte Carlo below can only price European options -- "
                 "this only affects the Binomial Tree result, the one method here that can "
                 "actually represent the option to exercise before expiration.",
        )
        if st.button("Calculate", key="optprice") or st.session_state.get("tableau_auto_generate") == "tableau_option_pricing_black_scholes_v":
            bs = option_pricing.black_scholes_call(spot, strike, r, sigma, t)
            mc = option_pricing.monte_carlo_call(spot, strike, r, sigma, t)
            tree = option_pricing.binomial_tree_option(spot, strike, r, sigma, t, n_steps=200, option_type="call", american=american)
            c1, c2, c3 = st.columns(3)
            c1.metric("Black-Scholes Price", f"${bs:,.4f}")
            c2.metric("Monte Carlo Price", f"${mc['price']:,.4f}", delta=f"+/- {mc['std_error']:.4f}")
            c3.metric("Binomial Tree Price", f"${tree['price']:,.4f}", help="200-step Cox-Ross-Rubinstein tree")
            if american:
                st.caption(
                    "American-style is enabled -- but for a call on a non-dividend-paying "
                    "stock, this correctly comes out identical to the European price. It's "
                    "never optimal to exercise early and give up the remaining time value when "
                    "there's no dividend to capture, so American and European calls are worth "
                    "the same here; the difference shows up on puts instead, where early "
                    "exercise (locking in cash now) can genuinely be worth more."
                )
            path = charts.bar_chart(["Black-Scholes", "Monte Carlo", "Binomial Tree"], [bs, mc["price"], tree["price"]],
                                     "Option Price Comparison", "$", filename="st_optprice_bar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Option Pricing (Black-Scholes vs Monte Carlo)", "tableau_option_pricing_black_scholes_v")

    elif tool == "Risk Analysis (VaR/CVaR)":
        st.write("Using a mock daily return series for demonstration.")
        method = st.radio("Method", ["Historical", "Monte Carlo"], horizontal=True)
        conf = st.slider("Confidence Level", 0.80, 0.99, 0.95)
        if st.button("Calculate", key="riskanalysis") or st.session_state.get("tableau_auto_generate") == "tableau_risk_analysis_var_cvar":
            import numpy as np
            rng = np.random.default_rng(42)
            daily_returns = rng.normal(loc=0.0005, scale=0.015, size=1000)
            if method == "Historical":
                var = risk_analysis.historical_var(daily_returns, conf)
                cvar = risk_analysis.historical_cvar(daily_returns, conf)
            else:
                mc_result = risk_analysis.monte_carlo_var(
                    daily_returns.mean(), daily_returns.std(), conf, n_simulations=100_000,
                )
                var = mc_result["var"]
                cvar = mc_result["cvar"]
            c1, c2 = st.columns(2)
            c1.metric(f"VaR ({conf:.0%})", f"{var:.4f}")
            c2.metric(f"CVaR ({conf:.0%})", f"{cvar:.4f}")
            path = charts.histogram(list(daily_returns), "Return Distribution", "Daily Return",
                                     filename="st_risk_hist.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Risk Analysis (VaR/CVaR)", "tableau_risk_analysis_var_cvar")


# =============================================================================
# PERSONAL FINANCE & PLANNING
# =============================================================================
elif category == "Personal Finance & Planning":
    st.title("Personal Finance & Planning")
    tool = st.selectbox("Choose a tool", [
        "Retirement Projection", "Loan / Mortgage Amortization", "Debt Payoff Strategy",
        "Net Worth Calculator", "Asset Allocation Questionnaire",
    ], key="tool_select__Personal Finance & Planning")

    if tool == "Retirement Projection":
        st.caption("Educational projection, not personalized financial advice.")
        c1, c2 = st.columns(2)
        age = c1.number_input("Current Age", value=30, step=1)
        retire_age = c2.number_input("Target Retirement Age", value=65, step=1)
        c1, c2, c3 = st.columns(3)
        balance = c1.number_input("Current Balance ($)", value=10000.0, step=1.0)
        annual_contribution = c2.number_input("Annual Contribution ($)", value=15000.0, step=1.0)
        match = pct_input(c3, "Employer Match", 50.0)
        ret = pct_input(st, "Expected Annual Return", 7.0)
        run_monte_carlo = st.checkbox(
            "Run as a Monte Carlo simulation instead",
            help="The deterministic projection above assumes the exact same return every year. "
                 "This instead runs thousands of simulations with random year-to-year returns "
                 "(more realistic -- markets don't return the same amount every year) and shows "
                 "the actual range of outcomes that produces.",
        )
        volatility = None
        target_balance = None
        if run_monte_carlo:
            c1, c2 = st.columns(2)
            volatility = pct_input(c1, "Return Volatility (annual std. dev.)", 15.0)
            target_balance = c2.number_input("Target Balance for 'probability of success' ($, optional)", value=0.0, step=10000.0)
        if st.button("Project", key="retirement") or st.session_state.get("tableau_auto_generate") == "tableau_retirement_projection":
            warning = retirement_planning.check_contribution_realism(annual_contribution, int(age))
            if warning:
                info_card("Contribution Limit Check", warning)
            contribution = annual_contribution / 12
            st.caption(f"-> ${contribution:,.2f}/month, used in the calculation below")

            if run_monte_carlo:
                mc_result = retirement_planning.monte_carlo_retirement_simulation(
                    int(age), int(retire_age), balance, contribution, match, ret, volatility,
                    n_simulations=2000, target_balance=target_balance if target_balance > 0 else None,
                )
                c1, c2, c3 = st.columns(3)
                c1.metric("Median Outcome", f"${mc_result['median_balance']:,.2f}")
                c2.metric("10th Percentile (pessimistic)", f"${mc_result['p10_balance']:,.2f}")
                c3.metric("90th Percentile (optimistic)", f"${mc_result['p90_balance']:,.2f}")
                if target_balance and target_balance > 0:
                    st.metric(f"Probability of reaching ${target_balance:,.0f}", f"{mc_result['probability_of_success']:.1%}")
                st.caption(
                    "2,000 simulated paths, each with a different random sequence of annual "
                    "returns drawn around your expected return -- this is why the median differs "
                    "slightly from the deterministic projection's fixed-return math above, and "
                    "why the actual range matters more than either single number."
                )
                path = charts.histogram(
                    mc_result["final_balances"].tolist(), "Distribution of Simulated Final Balances",
                    "Final Balance ($)", filename="st_retirement_mc_hist.png",
                )
                show_image_if_exists(path)
                add_to_tableau_dashboard(path, "Retirement Projection (Monte Carlo)", "tableau_retirement_projection")
            else:
                result = retirement_planning.project_retirement_balance(
                    int(age), int(retire_age), balance, contribution, match, ret)
                c1, c2, c3 = st.columns(3)
                c1.metric("Final Balance", f"${result['final_balance']:,.2f}")
                c2.metric("Total Contributed", f"${result['total_contributed']:,.2f}")
                c3.metric("Growth from Compounding", f"${result['total_growth']:,.2f}")
                path = charts.plot_retirement_growth(result["yearly_balances"], int(age),
                                                      filename="st_retirement_growth.png")
                show_image_if_exists(path)
                add_to_tableau_dashboard(path, "Retirement Projection", "tableau_retirement_projection")

    elif tool == "Loan / Mortgage Amortization":
        c1, c2, c3 = st.columns(3)
        principal = c1.number_input("Loan Amount ($)", value=400000.0, step=1.0)
        rate = pct_input(c2, "Annual Interest Rate", 6.5)
        years = c3.number_input("Loan Term (years)", value=30.0, step=1.0)
        if st.button("Calculate", key="loan") or st.session_state.get("tableau_auto_generate") == "tableau_loan_mortgage_amortization":
            pmt = loan_amortization.monthly_payment(principal, rate, years)
            total_interest = loan_amortization.total_interest_paid(principal, rate, years)
            c1, c2 = st.columns(2)
            c1.metric("Monthly Payment", f"${pmt:,.2f}")
            c2.metric("Total Interest Paid", f"${total_interest:,.2f}")
            schedule = loan_amortization.amortization_schedule(principal, rate, years)
            path = charts.plot_amortization_balance(schedule, filename="st_amortization.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Loan / Mortgage Amortization", "tableau_loan_mortgage_amortization")

    elif tool == "Debt Payoff Strategy":
        st.write("Avalanche (highest rate first) vs. Snowball (smallest balance first).")
        n = st.number_input("Number of Debts", value=2, min_value=1, step=1)
        debts = []
        for i in range(int(n)):
            st.markdown(f"**Debt {i+1}**")
            c1, c2, c3, c4 = st.columns(4)
            name = c1.text_input("Name", value=f"Debt {i+1}", key=f"dname{i}")
            bal = c2.number_input("Balance ($)", value=5000.0, step=1.0, key=f"dbal{i}")
            rate = pct_input(c3, "Rate", 15.0, key=f"drate{i}")
            min_pmt = c4.number_input("Min Payment ($)", value=150.0, key=f"dmin{i}")
            debts.append({"name": name, "balance": bal, "rate": rate, "min_payment": min_pmt})
        extra = st.number_input("Extra Monthly Payment ($)", value=300.0, step=1.0)
        if st.button("Compare Strategies", key="debtpayoff") or st.session_state.get("tableau_auto_generate") == "tableau_debt_payoff_strategy":
            avalanche = debt_payoff.simulate_payoff(debts, extra, "avalanche")
            snowball = debt_payoff.simulate_payoff(debts, extra, "snowball")
            c1, c2 = st.columns(2)
            c1.metric("Avalanche", f"{avalanche['months_to_payoff']} months",
                      f"${avalanche['total_interest_paid']:,.2f} interest")
            c2.metric("Snowball", f"{snowball['months_to_payoff']} months",
                      f"${snowball['total_interest_paid']:,.2f} interest")
            path = charts.plot_debt_payoff_comparison(
                avalanche["months_to_payoff"], snowball["months_to_payoff"],
                avalanche["total_interest_paid"], snowball["total_interest_paid"],
                filename="st_debt_comparison.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Debt Payoff Strategy", "tableau_debt_payoff_strategy")

    elif tool == "Net Worth Calculator":
        st.write("Enter your assets and liabilities as comma-separated Name: Value pairs, e.g. Cash: 10000, 401k: 40000")
        assets_text = st.text_input("Assets", value="Cash: 10000, 401k: 40000")
        liabilities_text = st.text_input("Liabilities", value="Credit Card: 3000")
        if st.button("Calculate", key="networth") or st.session_state.get("tableau_auto_generate") == "tableau_net_worth_calculator":
            def parse(text):
                result = {}
                for pair in text.split(","):
                    if ":" in pair:
                        name, val = pair.split(":")
                        result[name.strip()] = float(val.strip())
                return result
            assets = parse(assets_text)
            liabilities = parse(liabilities_text)
            result = net_worth.calculate_net_worth(assets, liabilities)
            st.metric("Net Worth", f"${result['net_worth']:,.2f}")
            path = charts.bar_chart(
                list(assets.keys()) + list(liabilities.keys()),
                list(assets.values()) + [-v for v in liabilities.values()],
                "Assets vs. Liabilities", "$", filename="st_networth_bar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Net Worth Calculator", "tableau_net_worth_calculator")

    elif tool == "Asset Allocation Questionnaire":
        st.caption("Maps your answers to a GENERIC textbook model portfolio -- educational, not personalized advice.")
        total_score = 0
        for q in asset_allocation_questionnaire.QUESTIONS:
            choice = st.radio(q["prompt"], [o[0] for o in q["options"]], key=q["prompt"])
            total_score += dict(q["options"])[choice]
        if st.button("See My Profile", key="assetalloc") or st.session_state.get("tableau_auto_generate") == "tableau_asset_allocation_questionnaire":
            result = asset_allocation_questionnaire.score_to_portfolio(total_score)
            st.metric("Risk Profile", f"{result['risk_profile']} (score {result['score']}/9)")
            labels = list(result["allocation"].keys())
            values = [v * 100 for v in result["allocation"].values()]
            path = charts.bar_chart(labels, values, f"{result['risk_profile']} Allocation", "%",
                                     filename="st_assetalloc_bar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Asset Allocation Questionnaire", "tableau_asset_allocation_questionnaire")


# =============================================================================
# CORPORATE FINANCE & VALUATION
# =============================================================================
elif category == "Corporate Finance & Valuation":
    st.title("Corporate Finance & Valuation")
    tool = st.selectbox("Choose a tool", ["DCF Company Valuation", "Fundamental Ratio Analysis", "WACC Calculator"],
                         key="tool_select__Corporate Finance & Valuation")

    if tool == "DCF Company Valuation":
        n = st.number_input("Number of Forecast Years", value=5, min_value=1, step=1)
        fcfs = []
        cols = st.columns(int(n))
        for i in range(int(n)):
            fcfs.append(cols[i].number_input(f"Year {i+1} FCF ($M)", value=50.0 + i * 5, key=f"fcf{i}"))
        c1, c2, c3, c4 = st.columns(4)
        discount_rate = pct_input(c1, "Discount Rate / WACC", 9.0)
        terminal_growth = pct_input(c2, "Terminal Growth Rate", 2.5)
        shares = c3.number_input("Shares Outstanding (M)", value=100.0, step=1.0)
        net_debt = c4.number_input("Net Debt ($M)", value=150.0, step=1.0)
        if st.button("Value Company", key="dcf") or st.session_state.get("tableau_auto_generate") == "tableau_dcf_company_valuation":
            result = dcf.dcf_valuation(fcfs, discount_rate, terminal_growth, shares, net_debt)
            c1, c2, c3 = st.columns(3)
            c1.metric("Enterprise Value", f"${result['enterprise_value']:,.2f}M")
            c2.metric("Equity Value", f"${result['equity_value']:,.2f}M")
            c3.metric("Implied Share Price", f"${result['implied_share_price']:,.2f}")
            path = charts.waterfall_chart(
                ["PV of FCFs", "PV of Terminal Value", "Net Debt"],
                [result["pv_of_forecast_fcfs"], result["pv_of_terminal_value"],
                 -abs(result["enterprise_value"] - result["equity_value"])],
                "Enterprise Value to Equity Value Bridge", filename="st_dcf_waterfall.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "DCF Company Valuation", "tableau_dcf_company_valuation")

    elif tool == "Fundamental Ratio Analysis":
        c1, c2, c3, c4 = st.columns(4)
        price = c1.number_input("Price per Share ($)", value=150.0, step=1.0)
        eps = c2.number_input("EPS ($)", value=6.0, step=1.0)
        bvps = c3.number_input("Book Value per Share ($)", value=25.0, step=1.0)
        rev_ps = c4.number_input("Revenue per Share ($)", value=40.0, step=1.0)
        if st.button("Calculate", key="ratios") or st.session_state.get("tableau_auto_generate") == "tableau_fundamental_ratio_analysis":
            result = ratios.valuation_ratios(price, eps, bvps, rev_ps)
            cols = st.columns(len(result))
            for col, (k, v) in zip(cols, result.items()):
                col.metric(k, f"{v:.2f}" if v is not None else "N/A")
            labels = list(result.keys())
            values = [v if v is not None else 0 for v in result.values()]
            path = charts.bar_chart(labels, values, "Valuation Ratios", "Multiple", filename="st_ratios_bar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Fundamental Ratio Analysis", "tableau_fundamental_ratio_analysis")

    elif tool == "WACC Calculator":
        st.write(
            "Weighted Average Cost of Capital -- the blended required return across a company's "
            "equity and debt, and the standard discount rate for DCF valuation (feed the result "
            "into DCF Company Valuation's own Discount Rate / WACC field above)."
        )
        c1, c2 = st.columns(2)
        equity_value = c1.number_input("Market Value of Equity ($M)", value=700.0, step=10.0)
        debt_value = c2.number_input("Market Value of Debt ($M)", value=300.0, step=10.0)
        c3, c4, c5 = st.columns(3)
        cost_of_equity = pct_input(c3, "Cost of Equity", 10.0)
        cost_of_debt = pct_input(c4, "Cost of Debt (pre-tax)", 5.0)
        tax_rate = pct_input(c5, "Tax Rate", 21.0)
        st.caption("Need a cost of equity? Use Quant Finance's CAPM Expected Return tool, then bring that number back here.")
        if st.button("Calculate", key="wacc") or st.session_state.get("tableau_auto_generate") == "tableau_wacc_calculator":
            result = dcf.wacc(equity_value, debt_value, cost_of_equity, cost_of_debt, tax_rate)
            c1, c2, c3 = st.columns(3)
            c1.metric("WACC", f"{result['wacc']:.2%}")
            c2.metric("Equity Weight", f"{result['weight_equity']:.1%}")
            c3.metric("Debt Weight", f"{result['weight_debt']:.1%}")
            st.caption(f"After-tax cost of debt: {result['after_tax_cost_of_debt']:.2%} (the tax shield on interest lowers debt's effective cost)")
            path = charts.bar_chart(
                ["Cost of Equity", "After-Tax Cost of Debt", "WACC (Blended)"],
                [cost_of_equity * 100, result["after_tax_cost_of_debt"] * 100, result["wacc"] * 100],
                "WACC Components", "Rate (%)", filename="st_wacc_bar.png",
            )
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "WACC Calculator", "tableau_wacc_calculator")


# =============================================================================
# REAL ESTATE
# =============================================================================
elif category == "Real Estate":
    st.title("Real Estate")
    tool = st.selectbox("Choose a tool", ["Rental Property Analysis", "Bradley Rent Rating"],
                         key="tool_select__Real Estate")

    if tool == "Rental Property Analysis":
        st.write("Rental property investment analysis: cap rate and cash-on-cash return.")
        c1, c2, c3 = st.columns(3)
        price = c1.number_input("Purchase Price ($)", value=350000.0, step=1.0)
        down_pct = pct_input(c2, "Down Payment %", 20.0)
        closing = c3.number_input("Closing Costs ($)", value=8000.0, step=1.0)
        c1, c2, c3 = st.columns(3)
        rate = pct_input(c1, "Mortgage Rate", 6.5)
        years = c2.number_input("Loan Term (years)", value=30.0, step=1.0)
        gross_rent = c3.number_input("Gross Annual Rental Income ($)", value=36000.0, step=1.0)
        c1, c2 = st.columns(2)
        vacancy = pct_input(c1, "Vacancy Rate", 5.0)
        opex = c2.number_input("Annual Operating Expenses ($)", value=9000.0, step=1.0)
        multi_year = st.checkbox(
            "Also project a multi-year sale/total return",
            help="The metrics above are a single-year snapshot. This instead projects the "
                 "property forward through a full holding period -- appreciation, a sale, and "
                 "every year's cash flow along the way -- and solves for the investment's "
                 "actual IRR across that whole timeline.",
        )
        hold_years, appreciation, selling_cost_pct = None, None, None
        if multi_year:
            c1, c2, c3 = st.columns(3)
            hold_years = c1.number_input("Holding Period (years)", value=5, min_value=1, step=1)
            appreciation = pct_input(c2, "Annual Appreciation Rate", 3.0)
            selling_cost_pct = pct_input(c3, "Selling Costs (agent commission, etc.)", 6.0)

        if st.button("Analyze Property", key="realestate") or st.session_state.get("tableau_auto_generate") == "tableau_rental_property_analysis":
            result = real_estate.rental_property_summary(price, down_pct, closing, rate, years,
                                                           gross_rent, vacancy, opex)
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("NOI", f"${result['noi']:,.2f}")
            c2.metric("Cap Rate", f"{result['cap_rate']:.2%}")
            c3.metric("Annual Cash Flow ($)", f"${result['annual_cash_flow']:,.2f}")
            c4.metric("Cash-on-Cash Return", f"{result['cash_on_cash_return']:.2%}")
            path = charts.bar_chart(
                ["NOI", "Mortgage Payments", "Cash Flow"],
                [result["noi"], -result["annual_mortgage_payments"], result["annual_cash_flow"]],
                "Rental Property Cash Flow", "$", filename="st_realestate_bar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Rental Property Analysis", "tableau_rental_property_analysis")

            if multi_year:
                # Actual remaining loan balance at the sale month, pulled
                # from the real month-by-month amortization schedule
                # rather than a rough approximation.
                schedule = loan_amortization.amortization_schedule(result["loan_amount"], rate, years)
                sale_month = min(int(hold_years) * 12, len(schedule)) - 1
                remaining_balance = schedule[sale_month]["balance"] if schedule else 0.0

                mc_result = real_estate.multi_year_total_return(
                    result["total_cash_invested"], [result["annual_cash_flow"]] * int(hold_years),
                    price, appreciation, remaining_balance, selling_cost_pct,
                )
                st.markdown("#### Multi-Year Total Return")
                c1, c2, c3 = st.columns(3)
                c1.metric("Projected Sale Price", f"${mc_result['projected_sale_price']:,.2f}")
                c2.metric("Net Sale Proceeds", f"${mc_result['net_sale_proceeds']:,.2f}")
                c3.metric("IRR (whole holding period)", f"{mc_result['irr']:.2%}")
                st.caption(
                    f"Total cash received over {int(hold_years)} years (cash flow + sale proceeds): "
                    f"\\${mc_result['total_cash_received']:,.2f} on \\${result['total_cash_invested']:,.2f} invested "
                    f"-- a total profit of \\${mc_result['total_profit']:,.2f}."
                )
                path2 = charts.waterfall_chart(
                    [f"Year {i+1} CF" for i in range(int(hold_years) - 1)] + ["Final Year CF", "Sale Proceeds"],
                    [result["annual_cash_flow"]] * (int(hold_years) - 1) + [result["annual_cash_flow"], mc_result["net_sale_proceeds"]],
                    "Cumulative Return", filename="st_realestate_multiyear.png",
                )
                show_image_if_exists(path2)
                add_to_tableau_dashboard(path2, "Rental Property Analysis (Multi-Year)", "tableau_realestate_multiyear")

    elif tool == "Bradley Rent Rating":
        st.caption(
            "A composite score estimating how strong a property is as a short-term rental "
            "investment, factoring in price, location, estimated revenue, and the actual "
            "short-term rental regulations in that city. This is informational only, not "
            "legal or investment advice -- always verify current local law directly."
        )
        c1, c2 = st.columns(2)
        price = c1.number_input("Purchase Price ($)", value=450000.0, step=1.0, key="rr_price")
        sqft = c2.number_input("Square Footage", value=900.0, step=1.0, key="rr_sqft")
        comps_text = st.text_input("Nearby comparable $/sqft (comma-separated)", value="550, 600, 580, 620")
        c1, c2, c3 = st.columns(3)
        walkability = c1.slider("Walkability (0-10)", 0.0, 10.0, 7.0, step=0.1)
        safety = c2.slider("Safety (0-10)", 0.0, 10.0, 7.0, step=0.1)
        demand = c3.slider("Proximity to Demand Drivers (0-10)", 0.0, 10.0, 7.0, step=0.1,
                            help="Attractions, transit, event venues, downtown/waterfront -- what "
                                 "actually drives short-term rental bookings, not school quality.")
        c1, c2, c3 = st.columns(3)
        nightly_rate = c1.number_input("Estimated Nightly Rate ($)", value=220.0, step=1.0)
        occupancy = pct_input(c2, "Estimated Occupancy", 60.0)
        city = c3.selectbox("City", ["Boston", "New York City", "Los Angeles", "Austin", "Miami", "Other"])
        if city == "Other":
            city = st.text_input("City name", value="")

        if st.button("Rate Property", key="rentrating") or st.session_state.get("tableau_auto_generate") == "tableau_bradley_rent_rating":
            from real_estate.bradley_rent_rating import bradley_rent_rating
            comps = [float(c.strip()) for c in comps_text.split(",") if c.strip()]
            result = bradley_rent_rating(price, sqft, comps, walkability, safety, demand,
                                          nightly_rate, occupancy * 100, city)

            verdict_color = {"Excellent STR Candidate": "#00C805", "Strong Candidate": "#00C805",
                              "Worth Further Diligence": "#DAA520", "Weak Candidate": "#FF5000",
                              "Poor Candidate": "#FF5000"}.get(result["verdict"], "#DAA520")
            pulse_class = ("bq-pulse-buy" if result["verdict"] == "Excellent STR Candidate"
                           else "bq-pulse-sell" if result["verdict"] == "Poor Candidate" else "")
            st.markdown(f"""
            <div class="bq-info-card">
              <div class="bq-info-card-title">Bradley Rent Rating: {city}</div>
              <div class="bq-info-card-body">
                <span class="bq-verdict-badge {pulse_class}"
                      style="color:{verdict_color}; font-weight:bold; font-size:1.3rem;">{result['verdict']}</span>
                &nbsp;&mdash;&nbsp;composite score {result['composite_score']} / 100
              </div>
            </div>
            """, unsafe_allow_html=True)

            score_ring(result["composite_score"], "Bradley Rent Rating")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Value", result["value_score"])
            c2.metric("Location", result["location_score"])
            c3.metric("Revenue", result["revenue_score"])
            c4.metric("Legal Risk Penalty", result["risk_penalty"])

            info_card(f"Short-Term Rental Law in {city}", result["regulation_summary"])

            path = charts.radar_chart(
                ["Value", "Location", "Revenue", "Legal Safety"],
                {"Score": [result["value_score"], result["location_score"], result["revenue_score"],
                           100 - result["risk_penalty"]]},
                f"{city} STR Property Profile", color_mode="redgreen", filename="st_rentrating_radar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Bradley Rent Rating", "tableau_bradley_rent_rating")


# =============================================================================
# PERSONAL FINANCE GUIDE
# =============================================================================
elif category == "Personal Finance Guide":
    st.title("Personal Finance Guide")
    info_card("Disclaimer", disclaimer.DISCLAIMER)
    tool = st.selectbox("Choose a tool", [
        "Budgeting (50/30/20)", "Emergency Fund", "Savings Goal (+ Rule of 72)",
        "Traditional vs. Roth", "Sequence-of-Returns Risk Demo", "Life Insurance Needs (DIME)",
        "Debt-to-Income Ratio", "Student Loan Repayment Strategy",
    ], key="tool_select__Personal Finance Guide")

    if tool == "Budgeting (50/30/20)":
        income = st.number_input("Monthly Take-Home Pay ($)", value=5000.0, step=1.0)
        if st.button("Calculate", key="budget") or st.session_state.get("tableau_auto_generate") == "tableau_budgeting_50_30_20":
            result = budgeting.fifty_thirty_twenty(income)
            c1, c2, c3 = st.columns(3)
            c1.metric("Needs (50%)", f"${result['needs']:,.2f}")
            c2.metric("Wants (30%)", f"${result['wants']:,.2f}")
            c3.metric("Savings (20%)", f"${result['savings_and_debt_payoff']:,.2f}")
            path = charts.sankey_diagram(
                [("Take-Home Pay", "Needs", result["needs"]), ("Take-Home Pay", "Wants", result["wants"]),
                 ("Take-Home Pay", "Savings", result["savings_and_debt_payoff"])],
                "Money Flow", filename="st_budget_sankey.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Budgeting (50/30/20)", "tableau_budgeting_50_30_20")

    elif tool == "Emergency Fund":
        c1, c2 = st.columns(2)
        monthly_expenses = c1.number_input("Monthly Essential Expenses ($)", value=3500.0, step=1.0)
        months = c2.number_input("Target Months of Coverage", value=6.0, step=1.0)
        c1, c2 = st.columns(2)
        current = c1.number_input("Current Emergency Savings ($)", value=5000.0, step=1.0)
        contribution = c2.number_input("Monthly Contribution ($)", value=400.0, step=1.0)
        if st.button("Calculate", key="emergency"):
            target = emergency_fund.emergency_fund_target(monthly_expenses, months)
            covered = emergency_fund.months_covered_by_current_savings(current, monthly_expenses)
            to_go = emergency_fund.months_to_reach_target(current, target, contribution)
            c1, c2, c3 = st.columns(3)
            c1.metric("Target Fund Size", f"${target:,.2f}")
            c2.metric("Currently Covers", f"{covered:.1f} months")
            c3.metric("Months to Target", f"{to_go:.1f}")

    elif tool == "Savings Goal (+ Rule of 72)":
        c1, c2 = st.columns(2)
        goal = c1.number_input("Goal Amount ($)", value=30000.0, step=1.0)
        months = c2.number_input("Months Until Needed", value=36.0, step=1.0)
        c1, c2 = st.columns(2)
        ret = pct_input(c1, "Expected Annual Return", 4.0)
        current = c2.number_input("Current Savings ($)", value=5000.0, step=1.0)
        if st.button("Calculate", key="savingsgoal"):
            monthly = savings_goal.monthly_savings_needed(goal, months, ret, current)
            st.metric("Monthly Savings Needed", f"${monthly:,.2f}")
            if ret > 0:
                st.caption(f"Rule of 72: at {ret:.1%}, money roughly doubles every "
                           f"{savings_goal.rule_of_72(ret):.1f} years")

    elif tool == "Traditional vs. Roth":
        info_card("Tax Treatment Note", disclaimer.TAX_TREATMENT_NOTE)
        c1, c2 = st.columns(2)
        contribution = c1.number_input("Annual Contribution", value=7000.0, step=1.0)
        years = c2.number_input("Years Until Retirement", value=30.0, step=1.0)
        c1, c2, c3 = st.columns(3)
        ret = pct_input(c1, "Expected Annual Return", 7.0)
        current_tax = pct_input(c2, "Current Tax Rate", 24.0)
        retirement_tax = pct_input(c3, "Assumed Retirement Tax Rate", 22.0)
        if st.button("Compare", key="tradroth") or st.session_state.get("tableau_auto_generate") == "tableau_traditional_vs_roth":
            result = traditional_vs_roth.compare_traditional_vs_roth(
                contribution, years, ret, current_tax, retirement_tax)
            c1, c2 = st.columns(2)
            c1.metric("Traditional After-Tax Value", f"${result['traditional_after_tax_value']:,.2f}")
            c2.metric("Roth After-Tax Value", f"${result['roth_after_tax_value']:,.2f}")
            path = tables.head_to_head_table(
                "Traditional", "Roth",
                {"After-Tax Value": (result["traditional_after_tax_value"], result["roth_after_tax_value"])},
                title="Traditional vs. Roth", filename="st_tradroth_table.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Traditional vs. Roth", "tableau_traditional_vs_roth")

    elif tool == "Sequence-of-Returns Risk Demo":
        info_card("Sequence-of-Returns Risk", disclaimer.SEQUENCE_OF_RETURNS_NOTE)
        c1, c2 = st.columns(2)
        starting_balance = c1.number_input("Starting Retirement Balance ($)", value=1000000.0, step=1.0)
        withdrawal = c2.number_input("Fixed Annual Withdrawal ($)", value=50000.0, step=1.0)
        if st.button("Run Demo", key="seqreturns") or st.session_state.get("tableau_auto_generate") == "tableau_sequence_of_returns_risk_demo":
            returns = [-0.20, -0.10, 0.08, 0.12, 0.10, 0.09, 0.07, 0.11, 0.06, 0.08]
            result = sequence_of_returns.compare_forward_vs_reverse_sequence(
                starting_balance, returns, withdrawal)
            c1, c2 = st.columns(2)
            c1.metric("Forward Order Ending Balance", f"${result['forward_order']['ending_balance']:,.2f}")
            c2.metric("Reversed Order Ending Balance", f"${result['reversed_order']['ending_balance']:,.2f}")
            path = charts.plot_sequence_of_returns(
                result["forward_order"]["balances"], result["reversed_order"]["balances"],
                filename="st_sequence.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Sequence-of-Returns Risk Demo", "tableau_sequence_of_returns_risk_demo")

    elif tool == "Life Insurance Needs (DIME)":
        c1, c2 = st.columns(2)
        debt = c1.number_input("Non-Mortgage Debt ($)", value=15000.0, step=1.0)
        income = c2.number_input("Annual Income ($)", value=80000.0, step=1.0)
        c1, c2, c3 = st.columns(3)
        years = c1.number_input("Years of Income Replacement", value=10.0, step=1.0)
        mortgage = c2.number_input("Remaining Mortgage Balance ($)", value=250000.0, step=1.0)
        education = c3.number_input("Future Education Costs ($)", value=100000.0, step=1.0)
        if st.button("Calculate", key="insurance") or st.session_state.get("tableau_auto_generate") == "tableau_life_insurance_needs_dime":
            result = insurance_needs.dime_method(debt, income, years, mortgage, education)
            st.metric("Total Estimated Coverage Need", f"${result['total_coverage_need']:,.2f}")
            path = charts.waterfall_chart(
                ["Debt", "Income Replacement", "Mortgage", "Education"],
                [result["debt"], result["income_replacement"], result["mortgage"], result["education"]],
                "DIME Coverage Build-Up", filename="st_insurance_waterfall.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Life Insurance Needs (DIME)", "tableau_life_insurance_needs_dime")

    elif tool == "Debt-to-Income Ratio":
        c1, c2 = st.columns(2)
        monthly_debt = c1.number_input("Total Monthly Debt Payments ($)", value=1800.0, step=1.0)
        gross_income = c2.number_input("Gross Monthly Income ($)", value=6000.0, step=1.0)
        if st.button("Calculate", key="dti") or st.session_state.get("tableau_auto_generate") == "tableau_debt_to_income_ratio":
            result = debt_to_income.dti_ratio(monthly_debt, gross_income)
            st.metric("DTI Ratio", f"{result['dti_ratio']:.2%}")
            st.write(f"Assessment: **{result['assessment']}**")
            path = tables.color_coded_metric_table(
                {"DTI Ratio": result["dti_ratio"]}, {"DTI Ratio": (0.36, 0.43, False)},
                title="Debt-to-Income Ratio", filename="st_dti_table.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Debt-to-Income Ratio", "tableau_debt_to_income_ratio")

    elif tool == "Student Loan Repayment Strategy":
        st.write("Compares the Standard 10-year plan against an Income-Driven Repayment (IDR) plan.")
        c1, c2 = st.columns(2)
        principal = c1.number_input("Loan Balance ($)", value=30000.0, step=1000.0)
        rate = pct_input(c2, "Interest Rate", 6.0)
        c1, c2, c3 = st.columns(3)
        agi = c1.number_input("Adjusted Gross Income ($)", value=45000.0, step=1000.0)
        family_size = c2.number_input("Family Size", value=1, min_value=1, step=1)
        income_pct = pct_input(c3, "% of Discretionary Income (IDR)", 10.0)
        if st.button("Compare", key="studentloans") or st.session_state.get("tableau_auto_generate") == "tableau_student_loan_repayment":
            std = student_loans.standard_repayment(principal, rate)
            idr = student_loans.income_driven_repayment(principal, rate, agi, int(family_size), income_pct)

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("##### Standard (10-year)")
                st.metric("Monthly Payment", f"${std['monthly_payment']:,.2f}")
                st.metric("Total Paid", f"${std['total_paid']:,.2f}")
                st.metric("Total Interest", f"${std['total_interest']:,.2f}")
            with c2:
                st.markdown("##### Income-Driven Repayment")
                st.metric("Monthly Payment", f"${idr['monthly_payment']:,.2f}")
                st.metric("Total Paid", f"${idr['total_paid']:,.2f}")
                if idr["forgiven_amount"] > 0:
                    st.metric("Forgiven After 20 Years", f"${idr['forgiven_amount']:,.2f}")
                else:
                    st.metric("Years to Payoff", f"{idr['years_to_payoff_or_forgiveness']:.1f}")

            if idr["monthly_payment"] < principal * (rate / 12):
                st.caption(
                    "Note: the IDR payment here is smaller than the interest accruing each "
                    "month -- the balance will actually grow for a while before it starts "
                    "shrinking (or gets forgiven), which the chart below shows directly."
                )

            path = charts.line_trend_chart(
                list(range(len(idr["balance_over_time"]))), {"IDR Balance Over Time": idr["balance_over_time"]},
                "Income-Driven Repayment: Balance Over Time", "Month", "$", filename="st_studentloan_idr.png",
            )
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Student Loan Repayment Strategy", "tableau_student_loan_repayment")


# =============================================================================
# STOCK MARKET
# =============================================================================
elif category == "Stock Market":
    stock_market_header()
    stock_ticker()
    news_crawl()
    tool = st.selectbox("Choose a tool",
                         ["Stock Trend Analysis", "Stock Comparison (Multi-Ticker)", "Bradley Timing Rating"],
                         key="tool_select__Stock Market")

    if tool == "Stock Trend Analysis":
        c1, c2 = st.columns(2)
        ticker = c1.text_input("Ticker", value="AAPL")
        days = c2.number_input("Days of History", value=180, step=1)
        if st.button("Analyze", key="stocktrend") or st.session_state.get("tableau_auto_generate") == "tableau_stock_trend_analysis":
            from stock_market import trend_analysis
            with st.spinner("Fetching price data..."):
                try:
                    from stock_market import live_quotes
                    history = live_quotes.get_price_history(ticker, period=f"{max(int(days) // 21, 1)}mo")
                    prices = history["Close"]
                    if hasattr(prices, "ndim") and prices.ndim > 1:
                        prices = prices.iloc[:, 0]
                    if prices.isna().all() or prices.dropna().empty:
                        raise ValueError("price data is all NaN -- likely a blocked/failed network request")
                    is_real = True
                except Exception:
                    import numpy as np
                    import pandas as pd
                    rng = np.random.default_rng(abs(hash(ticker)) % (2**32))
                    drift, vol = simulated_price_params(ticker)
                    prices = pd.Series(100 * np.cumprod(1 + rng.normal(drift, vol, int(days))))
                    is_real = False

            if not is_real:
                info_card("Using Simulated Data",
                          "Could not reach Yahoo Finance (no internet access) -- using simulated "
                          "price data for demonstration. Run locally with internet for real data.")

            sma = trend_analysis.simple_moving_average(prices, window=20)
            bands = trend_analysis.bollinger_bands(prices, window=20)
            rsi = trend_analysis.relative_strength_index(prices, window=14)
            vol = trend_analysis.volatility(prices)

            current_price = float(prices.iloc[-1])
            price_key = f"bq_last_price_{ticker.upper()}"
            previous_price = st.session_state.get(price_key)
            flash_class = ""
            if previous_price is not None:
                flash_class = "bq-flash-up" if current_price >= previous_price else "bq-flash-down"
            st.session_state[price_key] = current_price
            st.markdown(f"""
            <div class="{flash_class}" style="font-family:'Times New Roman', serif; font-weight:bold;
                        font-size:1.8rem; margin-bottom:8px;">${current_price:,.2f}</div>
            """, unsafe_allow_html=True)

            st.metric("Annualized Volatility", f"{vol:.2%}")

            x = list(range(len(prices)))
            path = charts.line_trend_chart(
                x, {"Price": list(prices), "SMA(20)": list(sma), "Upper Band": list(bands["upper"]),
                    "Lower Band": list(bands["lower"])},
                f"{ticker} Price with Trendlines", "Day", "$", filled=False, filename="st_stock_trend.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Stock Trend Analysis", "tableau_stock_trend_analysis")
            path2 = charts.line_trend_chart(list(range(len(rsi.dropna()))), {"RSI": list(rsi.dropna())},
                                             f"{ticker} RSI (14-day)", "Day", "RSI", filename="st_stock_rsi.png")
            show_image_if_exists(path2)

            macd_result = trend_analysis.macd(prices)
            macd_dropna_idx = macd_result["macd_line"].dropna().index
            macd_line = macd_result["macd_line"].loc[macd_dropna_idx]
            signal_line = macd_result["signal_line"].loc[macd_dropna_idx]
            crossover = "bullish (MACD above signal)" if macd_line.iloc[-1] > signal_line.iloc[-1] else "bearish (MACD below signal)"
            st.caption(f"MACD reading: currently {crossover}.")
            path3 = charts.line_trend_chart(
                list(range(len(macd_line))), {"MACD Line": list(macd_line), "Signal Line": list(signal_line)},
                f"{ticker} MACD (12/26/9)", "Day", "MACD", filled=False, filename="st_stock_macd.png",
            )
            show_image_if_exists(path3)
            add_to_tableau_dashboard(path3, f"{ticker} MACD", "tableau_stock_macd")

    elif tool == "Stock Comparison (Multi-Ticker)":
        tickers_text = st.text_input("Tickers (comma-separated)", value="AAPL, MSFT, GOOGL")
        if st.button("Compare", key="stockcompare") or st.session_state.get("tableau_auto_generate") == "tableau_stock_comparison_multi_ticker":
            import pandas as pd
            tickers = [t.strip() for t in tickers_text.split(",") if t.strip()]
            price_data = {}
            any_real = False
            with st.spinner("Fetching price data..."):
                for t in tickers:
                    try:
                        from stock_market import live_quotes
                        history = live_quotes.get_price_history(t, period="6mo")
                        prices = history["Close"]
                        if hasattr(prices, "ndim") and prices.ndim > 1:
                            prices = prices.iloc[:, 0]
                        if prices.isna().all() or prices.dropna().empty:
                            raise ValueError("price data is all NaN -- likely a blocked/failed network request")
                        price_data[t] = list(prices)
                        any_real = True
                    except Exception:
                        import numpy as np
                        rng = np.random.default_rng(abs(hash(t)) % (2**32))
                        drift, vol = simulated_price_params(t)
                        price_data[t] = list(100 * np.cumprod(1 + rng.normal(drift, vol, 180)))

            if not any_real:
                info_card("Using Simulated Data",
                          "Could not reach Yahoo Finance (no internet access) -- using simulated "
                          "price data for demonstration. Run locally with internet for real data.")

            min_len = min(len(v) for v in price_data.values())
            df = pd.DataFrame({t: v[:min_len] for t, v in price_data.items()})
            returns_df = df.pct_change().dropna()
            corr = returns_df.corr().values
            avg_returns = list(returns_df.mean().values * 252)
            vols = list(returns_df.std().values * (252 ** 0.5))

            path = charts.scatter_plot(vols, avg_returns, tickers, "Risk vs Return", "Volatility", "Return",
                                        filename="st_stockcompare_scatter.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Stock Comparison (Multi-Ticker)", "tableau_stock_comparison_multi_ticker")
            path2 = charts.small_multiples(list(range(min_len)), {t: v[:min_len] for t, v in price_data.items()},
                                            "Price Trends", filename="st_stockcompare_multiples.png")
            show_image_if_exists(path2)

    elif tool == "Bradley Timing Rating":
        st.caption(
            "A statistics-only estimate of whether current conditions favor buying, holding, or "
            "selling -- based entirely on the stock's own price history and the broader market. "
            "This is not investment advice and does not predict future returns."
        )
        ticker = st.text_input("Ticker", value="AAPL", key="timing_ticker")
        if st.button("Rate Timing", key="timingrating") or st.session_state.get("tableau_auto_generate") == "tableau_bradley_timing_rating":
            from stock_market.bradley_timing_rating import bradley_timing_rating
            with st.spinner("Fetching price data..."):
                try:
                    from stock_market import live_quotes
                    history = live_quotes.get_price_history(ticker, period="2y")
                    prices = history["Close"]
                    if hasattr(prices, "ndim") and prices.ndim > 1:
                        prices = prices.iloc[:, 0]
                    if prices.isna().all() or prices.dropna().empty:
                        raise ValueError("price data is all NaN -- likely a blocked/failed network request")
                    market_history = live_quotes.get_price_history("^GSPC", period="2y")
                    market_prices = market_history["Close"]
                    if hasattr(market_prices, "ndim") and market_prices.ndim > 1:
                        market_prices = market_prices.iloc[:, 0]
                    is_real = True
                except Exception:
                    import numpy as np
                    import pandas as pd
                    rng = np.random.default_rng(abs(hash(ticker)) % (2**32))
                    drift, vol = simulated_price_params(ticker)
                    prices = pd.Series(100 * np.cumprod(1 + rng.normal(drift, vol, 500)))
                    market_rng = np.random.default_rng(abs(hash("^GSPC")) % (2**32))
                    market_prices = pd.Series(100 * np.cumprod(1 + market_rng.normal(0.0003, 0.009, 500)))
                    is_real = False

            if not is_real:
                info_card("Using Simulated Data",
                          "Could not reach Yahoo Finance (no internet access) -- using simulated "
                          "price data for demonstration. Run locally with internet for real data.")

            result = bradley_timing_rating(prices.iloc[-1], prices, market_prices)

            verdict_color = {"Strong Buy": "#00C805", "Buy": "#00C805", "Hold": "#DAA520",
                              "Sell": "#FF5000", "Strong Sell": "#FF5000"}.get(result["verdict"], "#DAA520")
            pulse_class = ("bq-pulse-buy" if result["verdict"] == "Strong Buy"
                           else "bq-pulse-sell" if result["verdict"] == "Strong Sell" else "")
            st.markdown(f"""
            <div class="bq-info-card">
              <div class="bq-info-card-title">Bradley Timing Rating: {ticker.upper()}</div>
              <div class="bq-info-card-body">
                <span class="bq-verdict-badge {pulse_class}"
                      style="color:{verdict_color}; font-weight:bold; font-size:1.3rem;">{result['verdict']}</span>
                &nbsp;&mdash;&nbsp;composite score {result['composite_score']} / 100
              </div>
            </div>
            """, unsafe_allow_html=True)

            score_ring(result["composite_score"], f"{ticker.upper()} Timing Score")

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Valuation", result["valuation_score"])
            c2.metric("Momentum", result["momentum_score"])
            c3.metric("Mean Reversion", result["mean_reversion_score"])
            c4.metric("Volatility", result["volatility_score"])
            c5.metric("Macro Context", result["macro_context_score"])

            path = charts.radar_chart(
                ["Valuation", "Momentum", "Mean Reversion", "Volatility", "Macro Context"],
                {"Score": [result["valuation_score"], result["momentum_score"], result["mean_reversion_score"],
                           result["volatility_score"], result["macro_context_score"]]},
                f"{ticker.upper()} Timing Components", color_mode="redgreen", filename="st_timing_radar.png")
            show_image_if_exists(path)
            add_to_tableau_dashboard(path, "Bradley Timing Rating", "tableau_bradley_timing_rating")


# =============================================================================
# AI FINANCIAL GUIDE
# =============================================================================
elif category == "AI Financial Guide":
    st.title("AI Financial Guide")
    st.caption(
        "Chat with Bradley, your financial advisor -- describe your situation in plain language, "
        "including the numbers you already know. Bradley will name the equation, walk through the "
        "math step by step, and generate the relevant chart(s)."
    )
    info_card("Disclaimer", disclaimer.DISCLAIMER)

    # ---- API key resolution: Streamlit secrets first, then environment variable ----
    # Groq (not Anthropic): free API access, no credit card required to start,
    # and it supports the same tool-calling mechanism this page relies on to
    # actually run the calculators. Get a free key at https://console.groq.com
    try:
        api_key = st.secrets.get("GROQ_API_KEY", None)
    except Exception:
        # st.secrets raises (rather than returning None) when no secrets.toml
        # exists at all -- that's the normal case for anyone who hasn't set
        # up the AI Guide yet, so treat it the same as "no key configured."
        api_key = None
    if not api_key:
        api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        st.markdown(f"""
        <div class="bq-info-card">
          <div class="bq-info-card-title">AI Setup Required</div>
          <div class="bq-info-card-body">
            Bradley needs a Groq API key to run live. Groq is free -- get a key at
            <a href="https://console.groq.com/keys" target="_blank">console.groq.com</a>,
            no credit card required. You can still type a message below to see how this
            works, but Bradley won't get a live response until a key is added:
            <ul style="margin: 8px 0 0 0; padding-left: 20px;">
              <li><strong>Local run:</strong> create <code>.streamlit/secrets.toml</code> with
                  <code>GROQ_API_KEY = "your-key-here"</code></li>
              <li><strong>Streamlit Community Cloud:</strong> add <code>GROQ_API_KEY</code>
                  under your app's Settings -> Secrets</li>
            </ul>
          </div>
        </div>
        """, unsafe_allow_html=True)

    import json
    import re

    tools_schema_path = os.path.join(os.path.dirname(__file__), "..", "ai_assistant", "tools_schema.json")
    system_prompt_path = os.path.join(os.path.dirname(__file__), "..", "ai_assistant", "system_prompt.md")
    with open(tools_schema_path) as f:
        TOOLS = json.load(f)["tools"]
    with open(system_prompt_path) as f:
        SYSTEM_PROMPT = f.read()

    # Groq's tool-calling format is OpenAI-compatible: {"type": "function",
    # "function": {name, description, parameters}} -- different shape than
    # Anthropic's {name, description, input_schema}, so we convert here.
    api_tools = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                     "parameters": t["input_schema"]}} for t in TOOLS]

    def dispatch_tool_call(tool_name: str, tool_input: dict):
        """Maps each tool name to a real call into this project's calculator functions."""
        if tool_name == "time_value_of_money":
            return {"future_value": tvm.fv_lump_sum(tool_input["pv"], tool_input["r"], tool_input["n"])}

        if tool_name == "bond_price":
            return {"price": bonds.bond_price(tool_input["face_value"], tool_input["coupon_rate"],
                                               tool_input["ytm"], tool_input["n"])}

        if tool_name == "npv_irr":
            cfs = tool_input["cash_flows"]
            return {"npv": capital_budgeting.npv(tool_input["discount_rate"], cfs),
                    "irr": capital_budgeting.irr(cfs)}

        if tool_name == "portfolio_optimization":
            import numpy as np
            mean_returns = np.array(tool_input["mean_returns"])
            cov_matrix = np.array(tool_input["covariance_matrix"])
            result = portfolio_optimization.classical_min_variance(mean_returns, cov_matrix)
            return {"weights": {name: float(w) for name, w in
                                 zip(tool_input["asset_names"], result["weights"])},
                    "expected_return": float(result["expected_return"]),
                    "volatility": float(result["volatility"])}

        if tool_name == "option_pricing":
            bs = option_pricing.black_scholes_call(tool_input["spot"], tool_input["strike"],
                                                    tool_input["risk_free_rate"], tool_input["volatility"],
                                                    tool_input["time_to_expiration_years"])
            mc = option_pricing.monte_carlo_call(tool_input["spot"], tool_input["strike"],
                                                  tool_input["risk_free_rate"], tool_input["volatility"],
                                                  tool_input["time_to_expiration_years"])
            return {"black_scholes_price": bs, "monte_carlo_price": mc["price"]}

        if tool_name == "retirement_projection":
            result = retirement_planning.project_retirement_balance(
                tool_input["current_age"], tool_input["retirement_age"], tool_input["current_balance"],
                tool_input["monthly_contribution"], tool_input["employer_match_pct"], tool_input["annual_return"])
            return {"final_balance": result["final_balance"], "total_contributed": result["total_contributed"],
                    "total_growth": result["total_growth"]}

        if tool_name == "traditional_vs_roth":
            result = traditional_vs_roth.compare_traditional_vs_roth(
                tool_input["annual_contribution"], tool_input["years"], tool_input["annual_return"],
                tool_input["current_tax_rate"], tool_input["retirement_tax_rate"])
            return {"traditional_after_tax_value": result["traditional_after_tax_value"],
                    "roth_after_tax_value": result["roth_after_tax_value"]}

        if tool_name == "debt_payoff_strategy":
            avalanche = debt_payoff.simulate_payoff(tool_input["debts"], tool_input["extra_monthly_payment"],
                                                     "avalanche")
            snowball = debt_payoff.simulate_payoff(tool_input["debts"], tool_input["extra_monthly_payment"],
                                                    "snowball")
            return {"avalanche": {"months": avalanche["months_to_payoff"],
                                   "total_interest": avalanche["total_interest_paid"]},
                    "snowball": {"months": snowball["months_to_payoff"],
                                 "total_interest": snowball["total_interest_paid"]}}

        if tool_name == "dcf_valuation":
            result = dcf.dcf_valuation(tool_input["free_cash_flows"], tool_input["discount_rate"],
                                        tool_input["terminal_growth_rate"], tool_input["shares_outstanding"],
                                        tool_input.get("net_debt", 0.0))
            return {"enterprise_value": result["enterprise_value"], "equity_value": result["equity_value"],
                    "implied_share_price": result["implied_share_price"]}

        if tool_name == "financial_health_scorecard":
            dti = debt_to_income.dti_ratio(tool_input["monthly_debt_payments"],
                                            tool_input["gross_monthly_income"])
            ef_months = emergency_fund.months_covered_by_current_savings(
                tool_input["current_emergency_savings"], tool_input["monthly_essential_expenses"])
            savings_rate = (tool_input["monthly_savings_amount"] / tool_input["gross_monthly_income"]
                             if tool_input["gross_monthly_income"] else 0)
            return {"dti_ratio": dti["dti_ratio"], "emergency_fund_months": ef_months,
                    "savings_rate": savings_rate}

        if tool_name == "generate_visualization":
            chart_fn = getattr(charts, tool_input["chart_type"], None) or getattr(tables, tool_input["chart_type"], None)
            if not chart_fn:
                return {"error": f"Unknown chart_type: {tool_input['chart_type']}"}
            try:
                path = chart_fn(**tool_input["data"], color_mode=tool_input.get("color_mode", "default"))
                return {"chart_path": path, "is_primary": bool(tool_input.get("is_primary", False))}
            except TypeError as e:
                # The model guessed at this chart function's actual Python
                # argument names and got at least one wrong -- report that
                # back as a tool result (so the model can retry or just
                # continue without the chart) instead of crashing the whole
                # conversation turn over a visualization failing.
                return {"error": f"Couldn't generate that chart -- {e}. "
                                  "The numeric answer above is still correct either way."}

        return {"error": f"Tool '{tool_name}' is not yet wired up in dispatch_tool_call()."}

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        if msg["role"] in ("user", "assistant") and isinstance(msg["content"], str):
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

    user_input = st.chat_input("Tell Bradley, your financial advisor, your situation including all of the numbers you know")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            if not api_key:
                final_text = (
                    "I'm Bradley, your financial advisor, but I can't run live yet -- no Groq API key "
                    "is configured. See the note above this chat for how to add one (it's free)."
                )
                st.write(final_text)
            else:
                from groq import Groq
                import groq as groq_module

                # Confirmed working on this account via console.groq.com/playground
                # (openai/gpt-oss-120b supports tool calling, which this page needs)
                MODEL = "openai/gpt-oss-120b"
                client = Groq(api_key=api_key)

                with st.spinner("Thinking..."):
                    # Cap history to the last 10 messages -- an unbounded, ever-growing
                    # history means every request in a long conversation gets more
                    # expensive in tokens, which makes hitting the free-tier rate
                    # limit more likely the longer you chat.
                    history = [m for m in st.session_state.messages if isinstance(m["content"], str)][-10:]
                    conversation = [{"role": "system", "content": SYSTEM_PROMPT}] + history
                    final_text = ""
                    generated_images = []
                    primary_chart_path = None
                    api_error = None
                    used_calculation_tool = False

                    try:
                        # Tool-use loop: keep calling the model until it stops requesting tools
                        for _ in range(6):
                            response = client.chat.completions.create(
                                model=MODEL, max_tokens=3000, messages=conversation, tools=api_tools,
                            )
                            choice_msg = response.choices[0].message
                            if choice_msg.content:
                                final_text = choice_msg.content

                            if not choice_msg.tool_calls:
                                break

                            conversation.append({
                                "role": "assistant", "content": choice_msg.content,
                                "tool_calls": [tc.model_dump() for tc in choice_msg.tool_calls],
                            })
                            for tool_call in choice_msg.tool_calls:
                                if tool_call.function.name != "generate_visualization":
                                    used_calculation_tool = True
                                tool_args = json.loads(tool_call.function.arguments)
                                result = dispatch_tool_call(tool_call.function.name, tool_args)
                                if isinstance(result, dict) and "chart_path" in result and os.path.exists(result["chart_path"]):
                                    generated_images.append(result["chart_path"])
                                    if result.get("is_primary") and primary_chart_path is None:
                                        primary_chart_path = result["chart_path"]
                                conversation.append({
                                    "role": "tool", "tool_call_id": tool_call.id,
                                    "content": json.dumps(result, default=str),
                                })

                        # Safety net: the model sometimes computes an answer but
                        # skips the chart step it was instructed to do. If that
                        # happened, force one more call that MUST call
                        # generate_visualization, rather than just hoping it
                        # remembers next time.
                        if used_calculation_tool and not generated_images:
                            conversation.append({
                                "role": "user",
                                "content": "Now call generate_visualization for the result above.",
                            })
                            response = client.chat.completions.create(
                                model=MODEL, max_tokens=3000, messages=conversation, tools=api_tools,
                                tool_choice={"type": "function", "function": {"name": "generate_visualization"}},
                            )
                            choice_msg = response.choices[0].message
                            if choice_msg.tool_calls:
                                for tool_call in choice_msg.tool_calls:
                                    tool_args = json.loads(tool_call.function.arguments)
                                    result = dispatch_tool_call(tool_call.function.name, tool_args)
                                    if isinstance(result, dict) and "chart_path" in result and os.path.exists(result["chart_path"]):
                                        generated_images.append(result["chart_path"])
                                        if result.get("is_primary") and primary_chart_path is None:
                                            primary_chart_path = result["chart_path"]
                    except groq_module.NotFoundError:
                        api_error = (
                            f"Groq says the model `{MODEL}` doesn't exist or isn't available anymore "
                            "(Groq changes its hosted models fairly often). Check "
                            "[console.groq.com/docs/models](https://console.groq.com/docs/models) for a "
                            "current model that supports tool calling, then update the `MODEL` variable "
                            "in `streamlit/app.py`."
                        )
                    except groq_module.AuthenticationError:
                        api_error = "Groq rejected the API key -- double check `GROQ_API_KEY` is set correctly."
                    except groq_module.RateLimitError:
                        api_error = "Hit Groq's rate limit -- wait a moment and try again."
                    except groq_module.BadRequestError as e:
                        if "tool_use_failed" in str(e):
                            api_error = ("The model's chart request got cut off mid-generation (usually from "
                                          "trying to cram in too many data points) and came back as broken "
                                          "JSON. Your calculation above is still correct -- try asking again "
                                          "and it may generate a shorter, valid chart this time.")
                        else:
                            api_error = f"Groq rejected the request: {e}"
                    except Exception as e:
                        api_error = f"Something went wrong calling Groq: {e}"

                    if api_error:
                        final_text = api_error
                        info_card("Error", final_text)
                    else:
                        # Defensive cleanup: strip any fake tool-call JSON blocks or
                        # narration lines the model might still write as plain text
                        # despite the system prompt instructing it not to.
                        final_text = re.sub(r"```(?:json)?\s*\{[^`]*?chart_type[^`]*?\}\s*```", "",
                                             final_text, flags=re.DOTALL)
                        final_text = re.sub(r"(?im)^.*\bgenerating chart\b.*$", "", final_text)
                        final_text = re.sub(r"(?im)^.*\[chart generated.*?\].*$", "", final_text)
                        final_text = re.sub(r"\n{3,}", "\n\n", final_text).strip()

                        st.write(final_text)
                        for img_path in generated_images:
                            show_image_if_exists(img_path)

                        # If more than one chart was generated, combine them into
                        # one dashboard image using the existing dashboard composer.
                        if len(generated_images) > 1:
                            try:
                                from visuals import dashboard
                                dash_path = dashboard.build_dashboard(
                                    generated_images, title="Combined View",
                                    filename=f"ai_dashboard_{len(st.session_state.messages)}.png")
                                show_image_if_exists(dash_path)
                            except Exception:
                                pass  # if the dashboard fails to build, the individual charts above still stand

                        # Gold gradient divider, then the single most central
                        # chart shown again on its own, if one was flagged.
                        if primary_chart_path and os.path.exists(primary_chart_path):
                            st.markdown(
                                f"<hr style='border: none; height: 2px; background: {GOLD_GRADIENT}; "
                                f"margin: 1.5rem 0;'>", unsafe_allow_html=True)
                            show_image_if_exists(primary_chart_path)

        st.session_state.messages.append({"role": "assistant", "content": final_text})


# =============================================================================
# GUIDE
# =============================================================================
elif category == "Tableau Dashboard":
    st.title("Tableau Dashboard")
    st.caption(
        "Build a custom collage from up to 6 charts. Click the + on an "
        "empty slot, pick a calculator, and it generates with its "
        "default inputs and drops straight into that slot. Slots can "
        "be reordered with the dropdown under each one."
    )

    if "tableau_slots" not in st.session_state:
        st.session_state.tableau_slots = [None] * 6

    # Maps every Tableau-enabled tool to (category, tool label, auto-generate
    # key) -- the same 25 tools that already have an "Add to Tableau
    # Dashboard" button on their own page, built from the verified mapping
    # used to thread that button in originally, so a name typed here can
    # never drift out of sync with the tool it's supposed to match.
    TABLEAU_TOOL_MAP = {
        "Classical Finance: Time Value of Money": ("Classical Finance", "Time Value of Money", "tableau_time_value_of_money"),
        "Classical Finance: Bond Pricing / YTM": ("Classical Finance", "Bond Pricing / YTM", "tableau_bond_pricing_ytm"),
        "Classical Finance: Capital Budgeting (NPV/IRR)": ("Classical Finance", "Capital Budgeting (NPV/IRR)", "tableau_capital_budgeting_npv_irr"),
        "Classical Finance: Options Payoff": ("Classical Finance", "Options Payoff", "tableau_options_payoff"),
        "Classical Finance: Progressive Tax Calculator": ("Classical Finance", "Progressive Tax Calculator", "tableau_progressive_tax_calculator"),
        "Quant Finance: Portfolio Optimization": ("Quant Finance", "Portfolio Optimization (Markowitz)", "tableau_portfolio_optimization_markowi"),
        "Quant Finance: Option Pricing": ("Quant Finance", "Option Pricing (Black-Scholes vs Monte Carlo)", "tableau_option_pricing_black_scholes_v"),
        "Quant Finance: Risk Analysis (VaR/CVaR)": ("Quant Finance", "Risk Analysis (VaR/CVaR)", "tableau_risk_analysis_var_cvar"),
        "Personal Finance & Planning: Retirement Projection": ("Personal Finance & Planning", "Retirement Projection", "tableau_retirement_projection"),
        "Personal Finance & Planning: Loan / Mortgage Amortization": ("Personal Finance & Planning", "Loan / Mortgage Amortization", "tableau_loan_mortgage_amortization"),
        "Personal Finance & Planning: Debt Payoff Strategy": ("Personal Finance & Planning", "Debt Payoff Strategy", "tableau_debt_payoff_strategy"),
        "Personal Finance & Planning: Net Worth Calculator": ("Personal Finance & Planning", "Net Worth Calculator", "tableau_net_worth_calculator"),
        "Personal Finance & Planning: Asset Allocation Questionnaire": ("Personal Finance & Planning", "Asset Allocation Questionnaire", "tableau_asset_allocation_questionnaire"),
        "Corporate Finance & Valuation: DCF Company Valuation": ("Corporate Finance & Valuation", "DCF Company Valuation", "tableau_dcf_company_valuation"),
        "Corporate Finance & Valuation: Fundamental Ratio Analysis": ("Corporate Finance & Valuation", "Fundamental Ratio Analysis", "tableau_fundamental_ratio_analysis"),
        "Real Estate: Rental Property Analysis": ("Real Estate", "Rental Property Analysis", "tableau_rental_property_analysis"),
        "Real Estate: Bradley Rent Rating": ("Real Estate", "Bradley Rent Rating", "tableau_bradley_rent_rating"),
        "Personal Finance Guide: Budgeting (50/30/20)": ("Personal Finance Guide", "Budgeting (50/30/20)", "tableau_budgeting_50_30_20"),
        "Personal Finance Guide: Traditional vs. Roth": ("Personal Finance Guide", "Traditional vs. Roth", "tableau_traditional_vs_roth"),
        "Personal Finance Guide: Sequence-of-Returns Risk Demo": ("Personal Finance Guide", "Sequence-of-Returns Risk Demo", "tableau_sequence_of_returns_risk_demo"),
        "Personal Finance Guide: Life Insurance Needs (DIME)": ("Personal Finance Guide", "Life Insurance Needs (DIME)", "tableau_life_insurance_needs_dime"),
        "Personal Finance Guide: Debt-to-Income Ratio": ("Personal Finance Guide", "Debt-to-Income Ratio", "tableau_debt_to_income_ratio"),
        "Stock Market: Stock Trend Analysis": ("Stock Market", "Stock Trend Analysis", "tableau_stock_trend_analysis"),
        "Stock Market: Stock Comparison (Multi-Ticker)": ("Stock Market", "Stock Comparison (Multi-Ticker)", "tableau_stock_comparison_multi_ticker"),
        "Stock Market: Bradley Timing Rating": ("Stock Market", "Bradley Timing Rating", "tableau_bradley_timing_rating"),
    }

    def _render_tableau_slot(idx):
        slot = st.session_state.tableau_slots[idx]
        if slot is None:
            st.markdown(
                '<div style="background:#1a1a1a; border:2px dashed #3a3a3a; border-radius:8px; '
                'height:200px; display:flex; align-items:center; justify-content:center;">'
                '<span style="font-size:48px; color:#555;">+</span></div>',
                unsafe_allow_html=True,
            )
            chosen = st.selectbox(
                f"Pick a chart for slot {idx + 1}", list(TABLEAU_TOOL_MAP.keys()),
                index=None, placeholder="Choose a calculator...",
                key=f"tableau_picker_{idx}", label_visibility="collapsed",
            )
            if st.button("Generate & Add", key=f"tableau_plus_{idx}", use_container_width=True, disabled=(chosen is None)):
                target_category, target_tool, tool_key = TABLEAU_TOOL_MAP[chosen]
                st.session_state["tableau_target_slot"] = idx
                st.session_state["tableau_auto_generate"] = tool_key
                nav_to(target_category, target_tool)
        else:
            st.image(slot["image_bytes"], use_container_width=True, caption=slot["source"])
            mcol1, mcol2 = st.columns(2)
            with mcol1:
                move_to = st.selectbox(
                    f"Move slot {idx + 1} to:", list(range(1, 7)), index=idx,
                    key=f"tableau_move_{idx}", label_visibility="collapsed",
                )
                if move_to - 1 != idx:
                    st.session_state.tableau_slots[idx], st.session_state.tableau_slots[move_to - 1] = (
                        st.session_state.tableau_slots[move_to - 1], st.session_state.tableau_slots[idx],
                    )
                    st.rerun()
            with mcol2:
                if st.button("Remove", key=f"tableau_remove_{idx}", use_container_width=True):
                    st.session_state.tableau_slots[idx] = None
                    st.rerun()

    row1 = st.columns(3)
    for i in range(3):
        with row1[i]:
            _render_tableau_slot(i)
    row2 = st.columns(3)
    for i in range(3, 6):
        with row2[i - 3]:
            _render_tableau_slot(i)

    st.markdown("---")
    if any(s is not None for s in st.session_state.tableau_slots):
        from PIL import Image as _PILImage
        import io as _io_module

        cell_w, cell_h = 500, 400
        collage = _PILImage.new("RGBA", (cell_w * 3, cell_h * 2), (13, 13, 13, 255))
        for i, slot in enumerate(st.session_state.tableau_slots):
            if slot is None:
                continue
            row_i, col_i = divmod(i, 3)
            img = _PILImage.open(_io_module.BytesIO(slot["image_bytes"])).convert("RGBA")
            img.thumbnail((cell_w - 20, cell_h - 20))
            x = col_i * cell_w + (cell_w - img.width) // 2
            y = row_i * cell_h + (cell_h - img.height) // 2
            collage.paste(img, (x, y), img)
        out_buf = _io_module.BytesIO()
        collage.save(out_buf, format="PNG")
        st.download_button(
            "Download Collage as PNG", data=out_buf.getvalue(),
            file_name="tableau_dashboard.png", mime="image/png", use_container_width=True,
        )
    else:
        st.caption("No charts added yet.")
    st.stop()

elif category == "Guide":
    st.title("Guide")
    st.caption(
        "Which tools to use, in what order, for a real financial situation. "
        "Click any step to jump straight to that calculator."
    )
    for scenario_title, steps in GUIDE_SCENARIOS:
        with st.expander(scenario_title):
            for i, (description, nav_id) in enumerate(steps):
                if nav_id and nav_id in NAV_MAP:
                    c1, c2 = st.columns([5, 1])
                    c1.write(f"{i + 1}. {description}")
                    c2.button("Open ->", key=f"guide_{scenario_title}_{i}",
                              on_click=nav_to_id, args=(nav_id,))
                else:
                    st.write(f"{i + 1}. {description}")


# =============================================================================
# GLOSSARY
# =============================================================================
elif category == "Glossary":
    st.title("Glossary")
    st.caption("What every tool in this project does, in plain language. Click a term to open its calculator.")
    for section_name, entries in GLOSSARY_SECTIONS:
        st.subheader(section_name)
        for label, nav_id, description in entries:
            if nav_id and nav_id in NAV_MAP:
                st.button(label, key=f"glossary_{label}", on_click=nav_to_id, args=(nav_id,))
            else:
                st.markdown(f"**{label}**")
            st.caption(description)





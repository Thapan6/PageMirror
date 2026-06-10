import streamlit as st
import plotly.graph_objects as go
import sys
import os

sys.path.append("src")

from scraper import scrape_landing_page
from analyzer import analyze_technical
from rag_pipeline import load_retriever, load_llm, analyze_with_rag
from scorer import aggregate_scores

st.set_page_config(
    page_title="PageMirror",
    page_icon="🪞",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

* { font-family: 'DM Sans', sans-serif; }

.stApp {
    background: #0a0a0f;
    color: #e8e8f0;
}

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #ffffff 0%, #a78bfa 50%, #60a5fa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -2px;
    line-height: 1;
    margin: 0;
}

.hero-caption {
    font-size: 1.1rem;
    color: #6b7280;
    font-weight: 300;
    letter-spacing: 0.5px;
    margin-top: 0.5rem;
}

.mirror-icon {
    font-size: 3rem;
    filter: drop-shadow(0 0 20px rgba(167, 139, 250, 0.5));
}

.metric-card {
    background: #13131a;
    border: 1px solid #1f1f2e;
    border-radius: 16px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
}

.metric-card:hover {
    border-color: #a78bfa;
    transform: translateY(-2px);
}

.metric-label {
    font-size: 0.75rem;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: 2px;
    font-weight: 500;
    margin-bottom: 0.5rem;
}

.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 2.5rem;
    font-weight: 700;
    color: #ffffff;
}

.grade-badge {
    display: inline-block;
    padding: 0.5rem 2rem;
    border-radius: 100px;
    font-family: 'Syne', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    letter-spacing: 1px;
}

.grade-a { background: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3); }
.grade-b { background: rgba(96, 165, 250, 0.15); color: #60a5fa; border: 1px solid rgba(96, 165, 250, 0.3); }
.grade-c { background: rgba(251, 191, 36, 0.15); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.3); }
.grade-d { background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }

.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #a78bfa;
    text-transform: uppercase;
    letter-spacing: 3px;
    margin-bottom: 1rem;
}

.issue-card {
    background: #13131a;
    border-left: 3px solid;
    border-radius: 0 12px 12px 0;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
}

.issue-high { border-color: #ef4444; }
.issue-medium { border-color: #fbbf24; }
.issue-low { border-color: #10b981; }
.issue-content { border-color: #a78bfa; }
.issue-intent { border-color: #60a5fa; }

.issue-text {
    font-size: 0.9rem;
    color: #d1d5db;
    margin: 0;
}

.fix-text {
    font-size: 0.8rem;
    color: #6b7280;
    margin-top: 0.4rem;
}

.intent-badge {
    background: rgba(167, 139, 250, 0.1);
    border: 1px solid rgba(167, 139, 250, 0.3);
    border-radius: 100px;
    padding: 0.4rem 1.2rem;
    font-size: 0.85rem;
    color: #a78bfa;
    display: inline-block;
    margin-right: 0.5rem;
}

.rec-item {
    background: #13131a;
    border: 1px solid #1f1f2e;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: flex-start;
    gap: 1rem;
}

.rec-number {
    font-family: 'Syne', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    color: #a78bfa;
    min-width: 24px;
}

.rec-text {
    font-size: 0.9rem;
    color: #d1d5db;
    line-height: 1.5;
}

.source-link {
    background: #13131a;
    border: 1px solid #1f1f2e;
    border-radius: 8px;
    padding: 0.6rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.8rem;
    color: #60a5fa;
    word-break: break-all;
    display: block;
}

.divider {
    border: none;
    border-top: 1px solid #1f1f2e;
    margin: 2rem 0;
}

/* Input styling */
.stTextInput > div > div > input {
    background: #13131a !important;
    border: 1px solid #1f1f2e !important;
    border-radius: 12px !important;
    color: #e8e8f0 !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    font-family: 'DM Sans', sans-serif !important;
}

.stTextInput > div > div > input:focus {
    border-color: #a78bfa !important;
    box-shadow: 0 0 0 3px rgba(167, 139, 250, 0.1) !important;
}

/* Button styling */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #2563eb) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2rem !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    letter-spacing: 1px !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
}

.stButton > button:hover {
    opacity: 0.9 !important;
    transform: translateY(-1px) !important;
}

/* Spinner */
.stSpinner > div {
    border-top-color: #a78bfa !important;
}

/* Hide streamlit branding */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_resources():
    retriever = load_retriever(persist_directory="vectordb")
    llm = load_llm()
    return retriever, llm


def gauge_chart(score, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": title, "font": {"size": 12, "color": "#6b7280", "family": "DM Sans"}},
        number={"font": {"size": 28, "color": "#ffffff", "family": "Syne"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#1f1f2e", "tickfont": {"color": "#6b7280", "size": 10}},
            "bar": {"color": color, "thickness": 0.7},
            "bgcolor": "#13131a",
            "bordercolor": "#1f1f2e",
            "steps": [
                {"range": [0, 50], "color": "#0d0d12"},
                {"range": [50, 75], "color": "#0f0f18"},
                {"range": [75, 100], "color": "#111120"},
            ],
            "threshold": {
                "line": {"color": color, "width": 2},
                "thickness": 0.8,
                "value": score
            }
        }
    ))
    fig.update_layout(
        height=180,
        margin=dict(t=40, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#ffffff"}
    )
    return fig


def score_color(score):
    if score >= 75:
        return "#10b981"
    elif score >= 50:
        return "#fbbf24"
    else:
        return "#ef4444"


def grade_class(grade):
    return f"grade-{grade.lower()}"


# --- HERO ---
col_icon, col_text = st.columns([1, 8])
with col_icon:
    st.markdown('<div class="mirror-icon">🪞</div>', unsafe_allow_html=True)
with col_text:
    st.markdown('<h1 class="hero-title">PageMirror</h1>', unsafe_allow_html=True)
    st.markdown('<p class="hero-caption">See your page the way Google does.</p>', unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# --- INPUT ---
col_url, col_btn = st.columns([5, 1])
with col_url:
    url_input = st.text_input(
        "",
        placeholder="https://your-landing-page.com",
        label_visibility="collapsed"
    )
with col_btn:
    analyze_btn = st.button("Analyze ↗")

if analyze_btn and url_input:

    with st.spinner("Fetching page..."):
        page_data = scrape_landing_page(url_input)

    if page_data.get("status") == "failed":
        st.error(f"Failed to scrape: {page_data.get('error')}")
    else:
        with st.spinner("Running technical checks..."):
            technical_analysis = analyze_technical(page_data)

        with st.spinner("Analyzing against Google documentation..."):
            retriever, llm = load_resources()
            rag_analysis = analyze_with_rag(page_data, retriever, llm)

        report = aggregate_scores(technical_analysis, rag_analysis)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- OVERALL SCORE ---
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            grade = report["grade"]
            overall = report["overall_score"]
            st.plotly_chart(
                gauge_chart(overall, "Overall Score", score_color(overall)),
                use_container_width=True
            )
            st.markdown(
                f'<div style="text-align:center; margin-top:-1rem;">'
                f'<span class="grade-badge {grade_class(grade)}">'
                f'{grade} — {report["grade_label"]}'
                f'</span></div>',
                unsafe_allow_html=True
            )

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- DIMENSION SCORES ---
        st.markdown('<p class="section-title">Score Breakdown</p>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        scores = [
            ("Technical", report["technical_score"]),
            ("Structure", report["structure_score"]),
            ("Content", report["content_score"]),
            ("Intent Match", report["intent_score"]),
        ]
        for col, (label, score) in zip([c1, c2, c3, c4], scores):
            with col:
                st.plotly_chart(
                    gauge_chart(score, label, score_color(score)),
                    use_container_width=True
                )

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- INTENT ---
        st.markdown('<p class="section-title">Detected Search Intent</p>', unsafe_allow_html=True)
        intent_line = report["detected_intent"]
        for part in intent_line.split("\n"):
            if part.strip():
                st.markdown(f'<span class="intent-badge">{part.strip()}</span>', unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- ISSUES ---
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown('<p class="section-title">Technical Issues</p>', unsafe_allow_html=True)
            tech_issues = report.get("technical_issues", [])
            if tech_issues:
                for issue in tech_issues:
                    sev = issue.get("severity", "medium")
                    st.markdown(
                        f'<div class="issue-card issue-{sev}">'
                        f'<p class="issue-text">{"🔴" if sev=="high" else "🟡" if sev=="medium" else "🟢"} {issue["issue"]}</p>'
                        f'<p class="fix-text">💡 {issue["fix"]}</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.markdown('<p style="color:#10b981; font-size:0.9rem;">✓ No technical issues found</p>', unsafe_allow_html=True)

            st.markdown('<p class="section-title" style="margin-top:1.5rem;">Structure Issues</p>', unsafe_allow_html=True)
            struct_issues = report.get("structure_issues", [])
            if struct_issues:
                for issue in struct_issues:
                    sev = issue.get("severity", "medium")
                    st.markdown(
                        f'<div class="issue-card issue-{sev}">'
                        f'<p class="issue-text">{"🔴" if sev=="high" else "🟡" if sev=="medium" else "🟢"} {issue["issue"]}</p>'
                        f'<p class="fix-text">💡 {issue["fix"]}</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.markdown('<p style="color:#10b981; font-size:0.9rem;">✓ No structure issues found</p>', unsafe_allow_html=True)

        with col_right:
            st.markdown('<p class="section-title">Content Issues</p>', unsafe_allow_html=True)
            content_issues = [i for i in report.get("content_issues", []) if i.strip()]
            if content_issues:
                for issue in content_issues[:3]:
                    st.markdown(
                        f'<div class="issue-card issue-content">'
                        f'<p class="issue-text">🔴 {issue}</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.markdown('<p style="color:#10b981; font-size:0.9rem;">✓ No content issues found</p>', unsafe_allow_html=True)

            st.markdown('<p class="section-title" style="margin-top:1.5rem;">Intent Mismatch</p>', unsafe_allow_html=True)
            intent_issues = [i for i in report.get("intent_issues", []) if i.strip()]
            if intent_issues:
                for issue in intent_issues[:3]:
                    st.markdown(
                        f'<div class="issue-card issue-intent">'
                        f'<p class="issue-text">🟡 {issue}</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.markdown('<p style="color:#10b981; font-size:0.9rem;">✓ No intent mismatch found</p>', unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- RECOMMENDATIONS ---
        st.markdown('<p class="section-title">Top Recommendations</p>', unsafe_allow_html=True)
        recs = [r for r in report.get("recommendations", []) if r.strip()]
        if recs:
            for i, rec in enumerate(recs, 1):
                st.markdown(
                    f'<div class="rec-item">'
                    f'<span class="rec-number">{i}.</span>'
                    f'<span class="rec-text">{rec}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown('<p style="color:#6b7280; font-size:0.9rem;">No recommendations generated.</p>', unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- SOURCES ---
        st.markdown('<p class="section-title">Google Documentation Sources</p>', unsafe_allow_html=True)
        st.markdown('<p style="color:#6b7280; font-size:0.8rem; margin-bottom:1rem;">Official Google guidelines used to generate this audit</p>', unsafe_allow_html=True)
        sources = report.get("sources", [])
        if sources:
            for source in sources:
                domain = source.replace("https://", "").split("/")[0]
                path = "/" + "/".join(source.replace("https://", "").split("/")[1:])
                st.markdown(f'<a class="source-link" href="{source}" target="_blank">📄 <b>{domain}</b>{path}</a>', unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:#6b7280; font-size:0.9rem;">No sources available.</p>', unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # --- RAW DATA ---
        with st.expander("View Raw Page Data"):
            st.json({
                "url": page_data["url"],
                "meta_title": page_data["meta_title"],
                "meta_description": page_data["meta_description"],
                "h1_tags": page_data["h1_tags"],
                "h2_tags": page_data["h2_tags"],
                "has_schema": page_data["has_schema"],
                "has_viewport": page_data["has_viewport"],
                "total_images": page_data["total_images"],
                "images_without_alt": len(page_data["images_without_alt"]),
                "internal_links_count": page_data["internal_links_count"],
            })

elif analyze_btn and not url_input:
    st.warning("Please enter a URL to analyze.")
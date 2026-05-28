import streamlit as st
import random
import plotly.graph_objects as go

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(page_title="PromptCraft", layout="wide")

# ---------------- SESSION STATE ---------------- #

if "prompt_text" not in st.session_state:
    st.session_state.prompt_text = ""

if "history" not in st.session_state:
    st.session_state.history = []

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "analysis_started" not in st.session_state:
    st.session_state.analysis_started = False

# ---------------- RADAR CHART ---------------- #

def create_radar_chart(scores):

    categories = list(scores.keys())
    values = list(scores.values())

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself'
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0,10])
        ),
        showlegend=False
    )

    return fig


# ---------------- MOCK ANALYZER ---------------- #

def analyze_prompt(prompt):

    scores = {
        "Clarity": random.randint(4,9),
        "Context": random.randint(3,8),
        "Specificity": random.randint(4,9),
        "Structure": random.randint(4,9),
        "Constraints": random.randint(3,8)
    }

    explanations = {
        "Clarity": "Measures how clearly the instructions are written.",
        "Context": "Evaluates whether the prompt includes enough background information.",
        "Specificity": "Checks how detailed and precise the instructions are.",
        "Structure": "Examines whether instructions are logically organized.",
        "Constraints": "Looks for limits such as tone, format, audience or length."
    }

    issues = [
        "Role not clearly defined",
        "Output format not specified",
        "Target audience unclear"
    ]

    suggestions = [
        "Define the role of the AI clearly",
        "Specify the output format",
        "Mention the intended audience"
    ]

    improved_prompt = f"""
You are an expert assistant.

{prompt}

Provide a clear structured response with examples and bullet points.
"""

    final_score = int(sum(scores.values()) * 2)

    return scores, explanations, final_score, issues, suggestions, improved_prompt


# ---------------- HEADER ---------------- #

st.markdown("""
<h1 style='margin-bottom:0px;'>PromptCraft</h1>
<p style='color:#6b7280;margin-top:4px;'>
Design and improve prompts using AI analysis
</p>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR HISTORY ---------------- #

st.sidebar.title("Prompt History")

for i, item in enumerate(st.session_state.history[::-1]):
    if st.sidebar.button(item[:40] + "...", key=i):
        st.session_state.prompt_text = item

# ---------------- PROMPT TEMPLATES ---------------- #

templates = {
    "Email Writing": "You are a professional assistant. Write a polite email requesting a deadline extension.",
    "Blog Writing": "Write a blog post explaining artificial intelligence for beginners.",
    "Coding Help": "Explain how binary search works with a simple example.",
    "Idea Generation": "Generate 10 startup ideas in the education technology space.",
    "Explanation": "Explain quantum computing using simple analogies."
}

selected_template = st.selectbox(
    "Choose a template (optional)",
    ["None"] + list(templates.keys())
)

if selected_template != "None":
    st.session_state.prompt_text = templates[selected_template]

# ---------------- PROMPT INPUT ---------------- #

st.markdown("""
<div style="
padding:20px;
border-radius:12px;
border:1px solid #e5e7eb;
background:#ffffff;
margin-bottom:20px;
">
""", unsafe_allow_html=True)

st.markdown("### Prompt Editor")

prompt = st.text_area(
    "",
    key="prompt_text",
    height=160,
    placeholder="Write your prompt here..."
)

st.markdown("</div>", unsafe_allow_html=True)

# ---------------- LIVE ISSUE DETECTION ---------------- #

live_issues = []

if st.session_state.analysis_started:

    if len(prompt.split()) < 6:
        live_issues.append("Prompt may be too short")

    if "you are" not in prompt.lower():
        live_issues.append("Role for the AI might not be defined")

    if "?" not in prompt:
        live_issues.append("Prompt may not clearly define a task")

# ---------------- ANALYZE BUTTON ---------------- #
colA, colB, colC = st.columns([1,1,1])

with colB:
    analyze_clicked = st.button("Analyze Prompt", use_container_width=True)

if analyze_clicked:

    with st.spinner("Analyzing prompt..."):

        st.session_state.history.append(prompt)

        scores, explanations, final_score, issues, suggestions, improved_prompt = analyze_prompt(prompt)

        st.session_state.analysis_result = {
            "scores": scores,
            "explanations": explanations,
            "final_score": final_score,
            "issues": issues,
            "suggestions": suggestions,
            "improved_prompt": improved_prompt
        }

        st.session_state.analysis_started = True


# ---------------- DISPLAY ANALYSIS ---------------- #

st.markdown("---")
if st.session_state.analysis_result:

    data = st.session_state.analysis_result

    scores = data["scores"]
    explanations = data["explanations"]
    final_score = data["final_score"]
    suggestions = data["suggestions"]
    improved_prompt = data["improved_prompt"]

    # -------- SCORE BADGE -------- #

    badge_color = "#22c55e"

    if final_score < 50:
        badge_color = "#ef4444"
    elif final_score < 75:
        badge_color = "#f59e0b"

    st.markdown(f"""
    <div style="
    padding:15px;
    border-radius:12px;
    background:#f8fafc;
    border:1px solid #e5e7eb;
    margin-bottom:20px;
    ">
    <div style="font-size:14px;color:#6b7280;">Prompt Quality</div>
    <div style="font-size:34px;font-weight:700;color:{badge_color};">
    {final_score}/100
    </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # -------- LEFT SIDE -------- #

    with col1:

        chart = create_radar_chart(scores)
        st.plotly_chart(chart, use_container_width=True)

        st.subheader("Prompt Score Breakdown")

        for metric, value in scores.items():

            percentage = int((value/10)*100)

            st.markdown(f"""
            <div style="margin-bottom:12px;">
            <div style="display:flex; justify-content:space-between; font-size:14px; margin-bottom:4px;">
            <span><b>{metric}</b></span>
            <span>{value}/10</span>
            </div>
            <div style="width:100%; background:#e5e7eb; border-radius:8px; height:10px;">
            <div style="width:{percentage}%; background:#22c55e; height:10px; border-radius:8px;"></div>
            </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Hint", key=f"hint_{metric}"):
                st.session_state[f"show_{metric}"] = not st.session_state.get(f"show_{metric}", False)

            if st.session_state.get(f"show_{metric}", False):
                st.markdown(f"""
                <div style="
                border:1px solid #d1d5db;
                border-radius:10px;
                padding:10px;
                background:#f9fafb;
                font-size:14px;">
                {explanations[metric]}
                </div>
                """, unsafe_allow_html=True)

            st.divider()

    # -------- RIGHT SIDE -------- #

    with col2:

        st.subheader("Detected Issues")

        for issue in live_issues:
            st.write("⚠️", issue)

        st.subheader("Suggestions")

        for s in suggestions:
            st.write("•", s)

    # -------- PROMPT COMPARISON -------- #

    st.subheader("Prompt Comparison")

    colA, colB = st.columns(2)

    with colA:
        st.write("Original Prompt")
        st.code(prompt)

    with colB:
        st.write("Improved Prompt")
        st.code(improved_prompt)
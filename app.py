import streamlit as st
import pandas as pd
from google import genai
import requests
from datetime import datetime
import urllib.parse

# ---------------------------------------------------------
# PAGE CONFIG (must be the first Streamlit command)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Life-OS | Wellbeing Dashboard",
    page_icon="🧠",
    layout="wide",
)

# ---------------------------------------------------------
# PHASE 1: DATA PIPELINE
# ---------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("screentime.csv")
    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    return df

df = load_data()

# ---------------------------------------------------------
# GEMINI CLIENT SETUP
# ---------------------------------------------------------
# Put your key in .streamlit/secrets.toml as:
# GEMINI_API_KEY = "your_key_here"
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# ---------------------------------------------------------
# PHASE 2: SIDEBAR CONTROLS
# ---------------------------------------------------------
st.sidebar.title("⚙️ Command Center")
st.sidebar.markdown("---")

all_dates = sorted(df["Date"].unique(), reverse=True)
selected_date = st.sidebar.selectbox("📅 Select a Day", all_dates)

daily_goal_minutes = st.sidebar.slider(
    "🎯 Daily Screen Time Goal (minutes)",
    min_value=60,
    max_value=480,
    value=180,
    step=15,
)

st.sidebar.markdown("---")
st.sidebar.caption("Built for the MirAI 'AI Builder' Track — Life-OS Capstone")

# Filter data for the selected day
day_df = df[df["Date"] == selected_date]

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.title("🧠 Life-OS: Wellbeing Dashboard")
st.markdown(f"##### A brutally honest look at your day — **{selected_date}**")
st.markdown("---")

# ---------------------------------------------------------
# PHASE 2: KPI ROW
# ---------------------------------------------------------
total_minutes_today = int(day_df["Minutes_Used"].sum())

if not day_df.empty:
    most_used_row = day_df.groupby("App_Name")["Minutes_Used"].sum().idxmax()
else:
    most_used_row = "N/A"

delta_minutes = total_minutes_today - daily_goal_minutes

col1, col2, col3 = st.columns(3)

with col1:
    hrs = total_minutes_today // 60
    mins = total_minutes_today % 60
    st.metric(label="Total Screen Time Today", value=f"{hrs}h {mins}m")

with col2:
    st.metric(label="Most Used App", value=str(most_used_row))

with col3:
    st.metric(
        label="Vs. Daily Goal",
        value=f"{total_minutes_today} min",
        delta=f"{delta_minutes:+d} min",
        delta_color="inverse",  # red when over goal, green when under
    )

st.markdown("---")

# ---------------------------------------------------------
# PHASE 2: VISUALIZATIONS
# ---------------------------------------------------------
st.subheader("📊 14-Day Trend")

trend_col1, trend_col2 = st.columns(2)

with trend_col1:
    daily_totals = df.groupby("Date")["Minutes_Used"].sum()
    st.markdown("**Total Minutes Per Day**")
    st.bar_chart(daily_totals)

with trend_col2:
    category_by_day = df.pivot_table(
        index="Date", columns="Category", values="Minutes_Used", aggfunc="sum"
    ).fillna(0)
    st.markdown("**Category Breakdown Over Time**")
    st.line_chart(category_by_day)

st.markdown("---")

# ---------------------------------------------------------
# PHASE 3: THE DATA BRIDGE
# ---------------------------------------------------------
def summarize_day(day_df: pd.DataFrame) -> str:
    """Aggregates a day's usage per category into a clean string for the AI."""
    if day_df.empty:
        return "No screen time data recorded for this day."
    category_summary = day_df.groupby("Category")["Minutes_Used"].sum().to_string()
    app_summary = day_df.groupby("App_Name")["Minutes_Used"].sum().to_string()
    return (
        f"Category totals (minutes):\n{category_summary}\n\n"
        f"App totals (minutes):\n{app_summary}\n\n"
        f"Total screen time: {total_minutes_today} minutes\n"
        f"User's stated daily goal: {daily_goal_minutes} minutes"
    )

data_summary = summarize_day(day_df)

# ---------------------------------------------------------
# PHASE 3: AI COACH
# ---------------------------------------------------------
st.subheader("🤖 Your AI Life Coach")

if st.button("Get My Coaching Report", type="primary"):
    with st.spinner("Analyzing your habits..."):
        coaching_prompt = f"""
        You are a holistic life coach who is direct, brutally honest, but
        ultimately supportive. A user has shared their screen time data below.

        {data_summary}

        Your job:
        1. Analyze which categories are eating up their time.
        2. Do NOT just say "use your phone less." Instead, suggest SPECIFIC
           real-world replacement activities tied to the categories you see.
           Example: if Social Media is high, suggest something like a 20-minute
           walk, meal prepping, or calling a friend instead of scrolling.
        3. If Coding or Education time is high, acknowledge that positively.
        4. Keep the tone motivating but not preachy. 3-5 sentences max.
        5. End with one small, concrete action they can take today.
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=coaching_prompt,
        )
        coaching_text = response.text

        st.session_state["coaching_text"] = coaching_text

if "coaching_text" in st.session_state:
    if delta_minutes > 60:
        st.warning(st.session_state["coaching_text"])
    elif delta_minutes > 0:
        st.info(st.session_state["coaching_text"])
    else:
        st.success(st.session_state["coaching_text"])

st.markdown("---")

# ---------------------------------------------------------
# PHASE 4: GUILT-TRIP AVATAR (Pollinations image generation)
# ---------------------------------------------------------
st.subheader("🧟 Your Daily Avatar")
st.caption("Gemini judges your day and generates an image that matches your vibe.")

if st.button("Generate My Avatar"):
    with st.spinner("Judging your life choices..."):
        avatar_prompt_request = f"""
        Based on this screen time data, write ONE short, vivid image-generation
        prompt (under 25 words) describing a character that represents how this
        day went. If screen time was mostly unproductive (lots of Social Media
        or Entertainment, over the goal), describe a tired, slouched, glowing-
        screen-addicted character. If the day was productive (Education/Coding
        heavy, under goal), describe a focused, energized, heroic character.
        Only output the image prompt text, nothing else.

        {data_summary}
        """
        prompt_response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=avatar_prompt_request,
        )
        image_prompt = prompt_response.text.strip()
        st.session_state["image_prompt"] = image_prompt

        # Pollinations turns any text prompt into an image via a simple GET URL
        encoded_prompt = urllib.parse.quote(image_prompt)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=512&height=512&nologo=true"
        st.session_state["image_url"] = image_url

if "image_url" in st.session_state:
    st.image(st.session_state["image_url"], caption=st.session_state["image_prompt"], width=400)

st.markdown("---")
st.caption("Life-OS Dashboard · Built with Streamlit, Gemini 2.5 Flash & Pollinations")

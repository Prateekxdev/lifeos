# 🧠 Life-OS: Wellbeing Dashboard

```
$ whoami
> a person who spends too long on TikTok

$ life-os --analyze
> Loading 14 days of screen time data...
> Calling Gemini 2.5 Flash for a brutally honest coaching report...
> Generating a "guilt-trip" avatar based on today's habits...
> Done. Prepare to be judged.
```

## > about

**Life-OS** is a Streamlit dashboard that visualizes 14 days of screen time
data and uses **Gemini 2.5 Flash** to act as a personal, no-nonsense
productivity coach. It doesn't just tell you to "use your phone less" — it
looks at *what* you're using and suggests real-world replacements.

As a bonus, it generates a dynamic AI avatar (via **Pollinations**) that
visually represents how your day went — a "focused warrior" on good days,
a "glowing-screen zombie" on bad ones.

## > tech_stack

```
streamlit      → UI framework
pandas         → data wrangling
google-genai   → Gemini API client
requests       → Pollinations image calls
```

## > features

- [x] 14-day synthetic screen time dataset
- [x] Sidebar filters: pick a day, set a daily goal
- [x] KPI row: total time, most-used app, delta vs. goal
- [x] Bar chart + line chart trend visualizations
- [x] AI coaching report (Gemini 2.5 Flash)
- [x] 🧟 Guilt-Trip Avatar — AI-generated image based on your habits

## > run_locally

```bash
$ git clone https://github.com/Prateekxdev/life-os.git
$ cd life-os
$ pip install -r requirements.txt
$ mkdir .streamlit
$ echo 'GEMINI_API_KEY = "your_key_here"' > .streamlit/secrets.toml
$ streamlit run app.py
```

## > deployment

Deployed on **Streamlit Community Cloud**.
Live URL: https://life-os-nq4n2r96btdmhag9kgomu6.streamlit.app/

## > author

Built by Prateek Sahu for the MirAI School of Technology
Virtual Summer Internship 2026 — AI Builder Track.

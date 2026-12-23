import html
import re
import streamlit as st

from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

st.set_page_config(page_title="Research Crew", page_icon="🔎", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Instrument+Sans:wght@400;600&display=swap');
.stApp {background:#101534; color:#EEF0FF; font-family:'Instrument Sans',sans-serif;}
[data-testid="stHeader"] {background:#101534;}
[data-testid="stHeader"] * {color:#AEB4DD;}
[data-testid="stForm"] {background:#1A2148; border:1px solid #343E7A; border-radius:16px; padding:1rem;}
[data-testid="stTextInput"] div:has(> input), [data-testid="stTextInput"] div[data-baseweb="input"] {
  background:#101534; border-color:#343E7A; border-radius:10px; min-height:3.2rem;}
[data-testid="stTextInput"] input {background:#101534; color:#EEF0FF; -webkit-text-fill-color:#EEF0FF; caret-color:#FFB547;}
[data-testid="stTextInput"] input::placeholder {color:#8F96C4; -webkit-text-fill-color:#8F96C4;}
[data-testid="stTextInput"] div:focus-within {border-color:#FFB547;}
[data-testid="InputInstructions"] {display:none;}
.stFormSubmitButton button, .stDownloadButton button {background:#FFB547; border:0; border-radius:10px; min-height:3.2rem;}
.stFormSubmitButton button *, .stDownloadButton button * {color:#101534; font-weight:600;}
.stFormSubmitButton button:hover, .stDownloadButton button:hover {background:#FFC873;}
.topic {font:600 1.35rem/1.45 'Bricolage Grotesque'; color:#EEF0FF; margin:1rem 0;}
.score {display:flex; align-items:center; gap:1rem; margin-bottom:1rem; color:#FFB547; font-weight:600;}
.score div {flex:1; height:10px; background:#2C356B; border-radius:9px; overflow:hidden;}
.score i {display:block; height:100%; background:linear-gradient(90deg,#FFB547,#4FD1A5);}
.stTabs [role="tab"] p {color:#AEB4DD; font-size:1rem;}
.stTabs [role="tab"][aria-selected="true"] p {color:#FFB547;}
.stTabs [role="tabpanel"] {background:#1A2148; border-radius:14px; padding:1.4rem; margin-top:.8rem;}
[data-testid="stMarkdownContainer"] :is(p,li,td,th,strong) {color:#E4E7FF;}
[data-testid="stMarkdownContainer"] h1 {font-size:1.9rem; color:#FFB547;}
[data-testid="stMarkdownContainer"] h2 {font-size:1.5rem; color:#4FD1A5;}
[data-testid="stMarkdownContainer"] h3 {font-size:1.2rem; color:#8FD8FF;}
[data-testid="stMarkdownContainer"] a {color:#8FD8FF; overflow-wrap:anywhere;}
.hero h1 {color:#EEF0FF !important; font-size:clamp(2.6rem,8vw,4.2rem) !important;}
.hero p, .step, .step b {color:inherit;}
h1,h2,h3 {font-family:'Bricolage Grotesque',sans-serif !important;}
.hero h1 {font-size:clamp(2.6rem,8vw,4.2rem); line-height:1; margin:0; padding:0; color:#EEF0FF;}
.hero p {color:#AEB4DD; font-size:1.1rem; margin:.8rem 0 1.6rem;}
.crew {display:grid; grid-template-columns:repeat(4,1fr); margin:1.4rem 0;}
.step {border-top:4px solid #2C356B; padding:.7rem .6rem 0 0; color:#8F96C4;}
.step b {display:block; font-family:'Bricolage Grotesque'; font-size:1.15rem;}
.step.run {border-color:#FFB547; color:#FFB547; animation:pulse 1.2s infinite alternate;}
.step.done {border-color:#4FD1A5; color:#4FD1A5;}
@keyframes pulse {to {opacity:.5;}}
@media (prefers-reduced-motion:reduce) {.step.run {animation:none;}}
@media (max-width:600px) {.crew {grid-template-columns:repeat(2,1fr); row-gap:1rem;}}
</style>
<div class="hero"><h1>Research Crew</h1>
<p>Give it a topic. Four AI teammates search, read, write and review it for you.</p></div>
""", unsafe_allow_html=True)

STEPS = [("Search", "finds sources"), ("Reader", "reads a page"),
         ("Writer", "drafts report"), ("Critic", "scores it")]


def show_crew(box, done=0, running=None):
    html = ""
    for i, (name, job) in enumerate(STEPS):
        css = "done" if i < done else "run" if i == running else ""
        html += f'<div class="step {css}"><b>{name}</b>{job}</div>'
    box.markdown(f'<div class="crew">{html}</div>', unsafe_allow_html=True)


def to_text(content):
    """Gemini can return a list of blocks instead of a plain string."""
    if isinstance(content, str):
        return content
    return "".join(b if isinstance(b, str) else b.get("text", "") for b in content)


def run_step(number, state, topic):
    if number == 0:
        result = build_search_agent().invoke({"messages": [(
            "user", f"Find recent, reliable and detailed information about : {topic}")]})
        state["search"] = to_text(result["messages"][-1].content)
    elif number == 1:
        result = build_reader_agent().invoke({"messages": [(
            "user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search'][:800]}")]})
        state["scraped"] = to_text(result["messages"][-1].content)
    elif number == 2:
        research = (f"SEARCH RESULTS :\n {state['search']} \n\n"
                    f"DETAILED SCRAPED CONTENT :  \n {state['scraped']}")
        state["report"] = writer_chain.invoke({"topic": topic, "research": research})
    else:
        state["feedback"] = critic_chain.invoke({"report": state["report"]})


with st.form("research"):
    field, button = st.columns([4, 1], vertical_alignment="center")
    topic = field.text_input("Research topic", placeholder="What do you want to research?",
                             label_visibility="collapsed")
    start = button.form_submit_button("Start research", width="stretch")

crew = st.empty()
result = st.session_state.get("result")
show_crew(crew, done=4 if result else 0)

if start:
    if not topic.strip():
        st.warning("Type a topic first, then start the research.")
    else:
        st.session_state.pop("result", None)
        state = {"topic": topic.strip()}
        try:
            for i, (name, _) in enumerate(STEPS):
                show_crew(crew, done=i, running=i)
                with st.spinner(f"{name} is working..."):
                    run_step(i, state, state["topic"])
            st.session_state["result"] = state
            show_crew(crew, done=4)
        except Exception as e:
            show_crew(crew, done=i)
            st.error(f"The {name} step failed. Check your API keys and internet, then try again.\n\n{e}")

result = st.session_state.get("result")
if result:
    st.markdown(f'<div class="topic">{html.escape(result["topic"])}</div>', unsafe_allow_html=True)
    score = re.search(r"Score:\W*(\d+(?:\.\d+)?)\s*/\s*10", result["feedback"])
    if score:
        value = min(float(score.group(1)), 10)
        st.markdown(f'<div class="score">Critic score {score.group(1)}/10'
                    f'<div><i style="width:{value * 10}%"></i></div></div>', unsafe_allow_html=True)

    report, review, search, scraped = st.tabs(["Report", "Critic review", "Search results", "Page content"])
    with report:
        st.markdown(result["report"])
        st.download_button("Download report", result["report"], file_name="report.md",
                           mime="text/markdown")
    review.markdown(result["feedback"])
    search.markdown(result["search"])
    scraped.markdown(result["scraped"])

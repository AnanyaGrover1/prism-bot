import streamlit as st

from demo import load_demo

st.title("Demo mode 🧪")
st.sidebar.success("Switch to another interface")

st.write(
    "Saved PRISM comparisons. They work without an AI key and are not affected "
    "by free-tier rate limits.")

data = load_demo()
METHODS = [("zero_shot", "Zero shot"),
           ("chain_of_thought", "Chain of Thought"),
           ("multiagent", "Multi-agent")]

thesis_tab, live_tab = st.tabs(["Thesis results (GPT-4)", "Live examples"])

with thesis_tab:
    st.write(
        "These are the outputs evaluated in the thesis. GPT-4 compared news "
        "coverage of 20 Supreme Court cases with three methods. Each section "
        "shows the human-written ground truth next to each method's output, "
        "with an automated similarity score (0–5).")
    st.info(
        "**About the scores.** GPT-4 graded how closely each output matched "
        "the human-written summary. These automated scores came out nearly even "
        "across the three methods, so the thesis used them only as a baseline. "
        "The main result came from a manual check of every output, which counted "
        "mistakes: chain of thought made 12, multi-agent 20 and zero shot 30.",
        icon=":material/info:")
    st.page_link("pages/3_📚_Media_Theory.py",
                 label="How the methods were evaluated", icon="📚")
    topics = data.get("thesis", [])
    if not topics:
        st.warning("No saved thesis results found. Run `python scripts/build_demo.py`.")
    else:
        topic = st.selectbox("Case", [t["topic"] for t in topics])
        example = next(t for t in topics if t["topic"] == topic)

        # Average score per method for this case.
        scored = [s["scores"] for s in example["sections"] if s.get("scores")]
        if scored:
            cols = st.columns(len(METHODS))
            for col, (key, label) in zip(cols, METHODS):
                avg = sum(s[key] for s in scored) / len(scored)
                col.metric(f"{label} · automated score", f"{avg:.1f} / 5")

        for section in example["sections"]:
            st.subheader(section["label"])
            with st.expander("Human-written ground truth"):
                st.write(section["ground_truth"])
            tabs = st.tabs([label for _, label in METHODS])
            for tab, (key, label) in zip(tabs, METHODS):
                with tab:
                    if section.get("scores"):
                        st.caption(f"Automated similarity score: {section['scores'][key]:.0f} / 5")
                    st.write(section[key])

with live_tab:
    live = data.get("live", [])
    if not live:
        st.info("No live examples saved yet. Run "
                "`python scripts/build_demo.py --live` with an AI key set.")
    for ex in live:
        st.subheader(ex["title"])
        st.caption(f"Generated on {ex['generated_on']} with `{ex['model']}`, "
                   "using the same prompts as the Manual Compare page.")
        with st.expander("Articles compared"):
            for url in ex["urls"]:
                st.write(url)
        zs, cot = st.tabs(["Zero shot", "Chain of Thought"])
        with zs:
            st.write(ex["zero_shot"])
        with cot:
            st.write(ex["chain_of_thought"])

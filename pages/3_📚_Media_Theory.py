import streamlit as st

st.title("The theory behind PRISM 📚")
st.sidebar.success("Switch to another interface")

st.write(
    "PRISM compares news articles along five lines: points of agreement, "
    "factual disagreements, framing, viewpoints, and selective omissions. "
    "This page explains where those ideas come from, for anyone who wants to "
    "go deeper. You don't need it to use the app.")

st.header("Why compare coverage at all?")
st.write(
    "Most readers get a story from one outlet. Two outlets can report the same "
    "facts and still leave readers with different pictures of what happened, "
    "because they choose what to stress, whom to quote and what to leave out. "
    "Research on selective exposure and the hostile media effect shows that "
    "people tend to seek out sources that match their views and to see neutral "
    "coverage as biased against their side. PRISM puts several outlets side by "
    "side so a reader can see these choices directly, without first having to "
    "trust any one source.")

st.header("The five lenses")

with st.expander("1 · Points of agreement", expanded=True):
    st.write(
        "The facts that every outlet reports. Starting here matters: it shows "
        "how much shared ground exists before the differences appear, and it "
        "anchors the rest of the comparison in what is not in dispute.")

with st.expander("2 · Factual disagreements"):
    st.write(
        "Places where outlets state different facts: a different number, date, "
        "vote count or sequence of events. These are different from framing: "
        "a factual disagreement means at least one account is checkably wrong, "
        "incomplete or out of date.")

with st.expander("3 · Framing"):
    st.write(
        "A frame is the angle a story takes: how an outlet selects, organizes "
        "and presents information. Robert Entman's widely used definition says "
        "that to frame is to select some aspects of a perceived reality and make "
        "them more salient, so as to promote a particular problem definition, "
        "causal interpretation, moral evaluation or treatment recommendation. "
        "The idea goes back to Erving Goffman's *Frame Analysis* (1974), which "
        "described frames as the schemes people use to make sense of events.")
    st.write(
        "PRISM's prompt uses an example from coverage of the 2015 European "
        "migrant crisis. Some UK outlets first framed migration in terms of "
        "economic cost, with dehumanizing words such as \"swarms\". After the "
        "photograph of three-year-old Alan Kurdi (first reported as Aylan) spread widely, much of the "
        "coverage shifted to a humanitarian frame. The facts of the crisis "
        "didn't change overnight; the frame did.")

with st.expander("4 · Viewpoints"):
    st.write(
        "A viewpoint is a value-based opinion or attitude. It can be the "
        "author's own, or it can enter through whose quotes are included and "
        "how much space each side gets. PRISM's prompt gives the example of an "
        "environmental policy to cut carbon emissions: one story may quote "
        "activists and scientists on protecting the planet, another may quote "
        "industry leaders worried about lost jobs. Both can be accurate; they "
        "give readers different values to weigh.")
    st.write(
        "Framing and viewpoint often travel together, but they are not the "
        "same. A frame is about what the story is *about*; a viewpoint is about "
        "whose values the story voices.")

with st.expander("5 · Selective omissions"):
    st.write(
        "What a story leaves out can shape understanding as much as what it "
        "says. Two research traditions describe this. Gatekeeping research, "
        "starting with David Manning White's 1950 study of a wire editor, looks "
        "at how editors decide which stories and details get through. "
        "Agenda-setting research, starting with Maxwell McCombs and Donald "
        "Shaw's 1972 study of the US presidential election, found that the "
        "issues the media cover most become the issues the public thinks matter "
        "most. Comparing outlets makes omissions visible: a detail one outlet "
        "includes shows what the others chose to drop.")

st.header("How PRISM's three methods work")

with st.expander("Zero shot"):
    st.write(
        "The model gets the articles and a plain instruction to summarize them "
        "in the five sets of bullet points, with no definitions or examples. "
        "This is the baseline: it shows what the model does with its general "
        "knowledge of these terms.")

with st.expander("Chain of thought"):
    st.write(
        "The model first gets the definitions of framing and viewpoint above, "
        "with their examples, and is then asked to work step by step: find "
        "agreement, then factual differences, then framing, then viewpoints, "
        "then omissions, and only then write the summary. Chain-of-thought "
        "prompting (Wei et al., 2022) showed that asking a language model to "
        "reason through intermediate steps improves its answers on complex "
        "tasks. In the thesis, it made the fewest mistakes in the manual "
        "evaluation (12, against 20 for multi-agent and 30 for zero shot).")

with st.expander("Multi-agent group chat"):
    st.write(
        "Several AI agents, each with a role, discuss the articles in turn: a "
        "media-studies academic who analyzes frames and viewpoints, a fact "
        "checker who flags discrepancies, a legal analyst (the test set was "
        "Supreme Court cases), and a summarizer who writes the final "
        "comparison from their input. It is built on AutoGen (Wu et al., 2023), "
        "a framework for conversations between LLM agents. The multi-agent "
        "method is part of the thesis research scripts; the web app runs zero "
        "shot and chain of thought.")

with st.expander("How the methods were evaluated"):
    st.write(
        "For 20 Supreme Court cases, human-written comparative summaries served "
        "as the ground truth. The evaluation had two parts.")
    st.write(
        "**Automated scores.** GPT-4 scored each method's summary against the "
        "ground truth, category by category, from 0 to 5. Using a strong "
        "language model to grade outputs against a reference is known as "
        "LLM-as-a-judge (Zheng et al., 2023). The three methods came out nearly "
        "even, about 3.6 out of 5 each, so these scores served as a baseline. "
        "Demo mode shows every score and output.")
    st.write(
        "**Manual evaluation.** Every summary was then checked against the "
        "ground truth and the original articles, using thematic analysis to "
        "count three kinds of mistakes: omissions of important details, "
        "factual inaccuracies, and other errors.")
    st.table({
        "Method": ["Chain of Thought", "Multi-agent", "Zero shot"],
        "Omissions": [7, 6, 10],
        "Factual inaccuracies": [5, 13, 19],
        "Other": [0, 1, 1],
        "Total mistakes": [12, 20, 30],
    })
    st.write(
        "Chain of thought made the fewest mistakes, mostly because it made far "
        "fewer factual errors. A typical factual error was listing a claim made by "
        "only one article as a point of agreement. None of the three methods caught "
        "the small factual disagreements between articles that the human "
        "summaries found.")

st.header("Limits to keep in mind")
st.write(
    "- An AI summary is a starting point, not a verdict. It can miss nuance, "
    "misread sarcasm or quotes, or invent a difference that isn't there. Read "
    "the articles for anything that matters.\n"
    "- Comparing only two or three articles shows *their* differences, not the "
    "full range of coverage.\n"
    "- The thesis results used GPT-4. The live app uses a free-tier model, so "
    "its answers will differ.\n"
    "- Some news sites block automated access or sit behind paywalls, so the "
    "articles PRISM can read are not a neutral sample of all coverage.")

st.header("Further reading")
st.markdown(
    "- Entman, R. M. (1993). Framing: Toward clarification of a fractured "
    "paradigm. *Journal of Communication*, 43(4), 51–58.\n"
    "- Goffman, E. (1974). *Frame Analysis: An Essay on the Organization of "
    "Experience*. Harvard University Press.\n"
    "- McCombs, M. E., & Shaw, D. L. (1972). The agenda-setting function of "
    "mass media. *Public Opinion Quarterly*, 36(2), 176–187.\n"
    "- White, D. M. (1950). The \"gate keeper\": A case study in the selection "
    "of news. *Journalism Quarterly*, 27(4), 383–390.\n"
    "- Vallone, R. P., Ross, L., & Lepper, M. R. (1985). The hostile media "
    "phenomenon. *Journal of Personality and Social Psychology*, 49(3), "
    "577–585.\n"
    "- Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in "
    "large language models. *NeurIPS 2022*.\n"
    "- Wu, Q., et al. (2023). AutoGen: Enabling next-gen LLM applications via "
    "multi-agent conversation. arXiv:2308.08155.\n"
    "- Zheng, L., et al. (2023). Judging LLM-as-a-judge with MT-Bench and "
    "Chatbot Arena. *NeurIPS 2023 Datasets and Benchmarks*.")

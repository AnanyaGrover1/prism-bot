import streamlit as st

import llm
import prompts
from demo import model_caption, setup_banner, show_llm_error
from news import fetch_article_content, fetch_headline, find_related_articles

st.title("Welcome to PRISM 👋")

st.sidebar.success("Switch to another interface")

setup_banner()

st.subheader(
    "Enter the URL of any news article. PRISM will compare and summarize it with alternate news coverage on the topic.")


# An example that loads on the live app.
EXAMPLE_URL = "https://www.fox29.com/news/fed-rate-decision-interest-hike"


def use_example():
    st.session_state["url"] = EXAMPLE_URL


st.button("Fill in an example: Fed raises interest rates (Fox 29)",
          on_click=use_example, icon=":material/article:")

# Accept user input for a single URL.
url = st.text_input("Enter the article's URL: ", key="url")


def get_article_headline(url):
    headline, error = fetch_headline(url)
    if error:
        st.error(error)
    return headline


# Uses the LLM to extract keywords from a headline
def extract_keywords(headline):
    user_message = prompts.keyword_prompt(headline)

    keywords = llm.chat(user_message, max_tokens=60, temperature=0)
    # Assuming the model responds with comma-separated keywords
    return keywords.split(', ')


def run():
    # Extract the article headline from the user-provided URL.
    with st.spinner("Reading the article..."):
        headline = get_article_headline(url)

    if not headline:
        st.warning(
            "Could not extract the headline from the article. Please check if the URL is correct or try another URL.")
        return

    st.write(f"Headline Found: {headline}")

    # Extract keywords from the headline
    with st.spinner("Extracting keywords..."):
        keywords = extract_keywords(headline)
    st.write(f"Keywords Extracted: {keywords}")

    with st.spinner("Searching Google News and GDELT for other coverage..."):
        related, notes = find_related_articles(keywords, url, headline)
    for note in notes:
        st.caption(note)

    if not related:
        st.warning(
            "No related articles found. Please try a different headline.")
        return

    article_content = []
    with st.spinner("Fetching articles..."):
        first_article = fetch_article_content(url)
    if first_article:
        article_content.append(first_article)

    st.write("Related articles found:")
    compared = []
    for item in related:
        st.write(f"[{item['title'] or item['url']}]({item['url']}) · "
                 f"{item['outlet']} (via {item['source']})")
        if len(article_content) >= 3:
            continue
        with st.spinner(f"Fetching {item['outlet']}..."):
            article = fetch_article_content(item["url"])
        if article:
            article_content.append(article)
            compared.append(item["outlet"])

    if len(article_content) < 2:
        st.warning("Could not fetch enough of these articles to compare. "
                   "Please try another URL.")
        return

    message = prompts.auto_chain_of_thought_prompt(article_content)

    with st.spinner("Comparing articles..."):
        comparison_paragraph = llm.chat(message, max_tokens=1000)

    # Display the comparison
    st.subheader(
        "Comparative summary of top three articles found:")
    st.caption("Compared: the article you entered"
               + "".join(f", {o}" for o in compared))
    st.write(comparison_paragraph)
    model_caption()


# Button to find related articles
if st.button("Find Related Articles"):
    if not llm.is_configured():
        show_llm_error(llm.LLMNotConfigured(
            "No AI key is set for this app, so live comparisons are off."))
    elif url:
        try:
            run()
        except llm.LLMError as e:
            show_llm_error(e)
    else:
        st.warning("Please enter a URL to find related articles.")

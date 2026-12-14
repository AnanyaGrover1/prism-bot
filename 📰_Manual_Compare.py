import streamlit as st

import llm
import prompts
from demo import model_caption, setup_banner, show_llm_error
from news import fetch_article_content

st.set_page_config(
    page_title="PRISM",
    page_icon="📰",
)

st.sidebar.success("Switch to another interface")


st.title("Welcome to PRISM 👋")

setup_banner()

st.subheader(
    "Enter the URLs of upto three different news articles on the same topic, which you wish to compare.")

# Accept user input for the URLs
url1 = st.text_input("Enter the first article's URL: ")
url2 = st.text_input("Enter the second article's URL: ")
# New line for optional third URL input
url3 = st.text_input("Enter the third article's URL (optional): ")


def process_articles(urls, mode):
    if len([url for url in urls if url]) < 2:
        st.warning("Please enter at least two URLs to compare.")
        return

    if not llm.is_configured():
        show_llm_error(llm.LLMNotConfigured(
            "No AI key is set for this app, so live comparisons are off."))
        return

    # Fetch content for non-empty URLs
    with st.spinner("Fetching articles..."):
        fetched = [(url, fetch_article_content(url)) for url in urls if url]

    failed = [url for url, content in fetched if not content]
    if failed:
        st.warning(
            "Could not fetch content from: " + ", ".join(failed) + ". Some news "
            "sites block automated requests or need a subscription. Please try "
            "an article on the same story from a different outlet.")
        return
    article_contents = [content for _, content in fetched]

    # Concatenate article contents for the user message
    articles_comparison_texts = "\n\n".join(
        [f"Article {i+1} Content:\n{content}" for i, content in enumerate(article_contents)])

    if mode == "Zero shot":
        user_message = prompts.manual_zero_shot_prompt(articles_comparison_texts)
    elif mode == "Chain of Thought":
        user_message = prompts.manual_chain_of_thought_prompt(
            articles_comparison_texts)

    try:
        with st.spinner("Comparing articles..."):
            comparison_paragraph = llm.chat(
                user_message,
                max_tokens=1000,  # Increased max_tokens in case articles are long
            )
    except llm.LLMError as e:
        show_llm_error(e)
        return

    # Display the comparison
    st.subheader("Comparison:")
    st.write(comparison_paragraph)
    model_caption()


urls = [url1, url2]  # Start with two URLs
if url3:  # Add the third URL if present
    urls.append(url3)

if st.button("Zero shot"):
    process_articles(urls, "Zero shot")
if st.button("Chain of Thought"):
    process_articles(urls, "Chain of Thought")

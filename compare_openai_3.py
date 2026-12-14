import requests
from bs4 import BeautifulSoup
import streamlit as st

import llm

st.title("Compare news articles")

# Accept user input for the URLs
url1 = st.text_input("Enter the first article's URL: ")
url2 = st.text_input("Enter the second article's URL: ")
url3 = st.text_input("Enter the third article's URL: ")


def fetch_article_content(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}

    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        article = soup.find('article')
        text = article.get_text(separator='\n', strip=True)

        return text
    except Exception as e:
        st.warning(f"Could not fetch article from {url}. Error: {e}")
        return None


if st.button("Zero shot"):
    if url1 and url2 and url3:
        # Fetch articles' contents
        article1_content = fetch_article_content(url1)
        article2_content = fetch_article_content(url2)
        article3_content = fetch_article_content(url3)

        if article1_content and article2_content:
            # Create the user message for ChatGPT, with the actual content instead of URLs
            user_message = f"""Summarize these articles about the same news event (the content is provided below) in three sets of bullet points:
            * Points of agreement between the three articles
            * Points of factual disagreement, if any
            * Differences in framing and viewpoint, and selective omissions:

            Article 1 Content:
            {article1_content}

            Article 2 Content:
            {article2_content}

            Article 3 Content:
            {article3_content}

            Comparison:
"""

            # Increased max_tokens in case articles are long
            comparison_paragraph = llm.chat(user_message, max_tokens=1000)

            # Display the comparison
            st.subheader("Comparison:")
            st.write(comparison_paragraph)
        else:
            st.warning("Could not fetch content from one or both URLs.")
    else:
        st.warning("Please enter both URLs to compare.")


if st.button("Chain of Thought"):
    if url1 and url2 and url3:
        # Fetch articles' contents
        article1_content = fetch_article_content(url1)
        article2_content = fetch_article_content(url2)
        article3_content = fetch_article_content(url3)

        if article1_content and article2_content:
            # Create the user message for ChatGPT, with the actual content instead of URLs
            user_message = f"""Frames are the way media outlets select, organize, and present information to the audience.
            1. Read these three articles about the same news event (the content is provided below) and understand their perspectives.
            2. Begin by identifying points where all articles agree on the news event's details.
            3. Then, pinpoint any factual discrepancies between the articles.
            4. Finally, analyze the differences in how the articles frame the event and their viewpoints, including any selective omissions of information.

            Now, Summarize the articles together in three sets of bullet points:

            * Points of agreement between the three articles
            * Points of factual disagreement, if any
            * Differences in framing and viewpoint, and selective omissions:

            Take note of the key points and frames presented in the first article.
            Article 1 Content:
            {article1_content}

            Take note of the key points and frames presented in the second article.

            Article 2 Content:
            {article2_content}

            Take note of the key points and frames presented in the third article.

            Article 3 Content:
            {article2_content}

            After summarizing all articles individually, proceed to compare them directly.

            Comparison:"""

            # Increased max_tokens in case articles are long
            comparison_paragraph = llm.chat(user_message, max_tokens=1000)

            # Display the comparison
            st.subheader("Comparison:")
            st.write(comparison_paragraph)
        else:
            st.warning("Could not fetch content from one or both URLs.")
    else:
        st.warning("Please enter both URLs to compare.")


if st.button("PanelGPT"):
    if url1 and url2 and url3:
        # Fetch articles' contents
        article1_content = fetch_article_content(url1)
        article2_content = fetch_article_content(url2)
        article3_content = fetch_article_content(url3)

        if article1_content and article2_content:
            # Create the user message for ChatGPT, with the actual content instead of URLs
            user_message = f"""3 experts are discussing the following question with a panel discussion, trying to solve it step by step, to make sure the result is correct and avoid penalty:

            Summarize these articles about the same news event (the content is provided below) in three sets of bullet points:
            * Points of agreement between the three articles
            * Points of factual disagreement, if any
            * Differences in framing and viewpoint, and selective omissions:

            Article 1 Content:
            {article1_content}

            Article 2 Content:
            {article2_content}

            Article 3 Content:
            {article3_content}

            Comparison:"""

            # Increased max_tokens in case articles are long
            comparison_paragraph = llm.chat(user_message, max_tokens=1000)

            # Display the comparison
            st.subheader("Comparison:")
            st.write(comparison_paragraph)
        else:
            st.warning("Could not fetch content from one or both URLs.")
    else:
        st.warning("Please enter both URLs to compare.")

"""PRISM's prompts, moved here unchanged from the Streamlit pages.

The text inside each prompt (including its whitespace) is exactly what the
thesis app sent to GPT-4. Do not reformat these strings.
"""


def manual_zero_shot_prompt(articles_comparison_texts):
    return f"""Summarize these articles about the same news event (the content is provided below) in five sets of bullet points:
        * Up to five main points of agreement between the articles
        * Any points of factual disagreement
        * Differences in framing
        * Differences in viewpoints
        * Selective omissions

        {articles_comparison_texts}

        Comparison:
        """


def manual_chain_of_thought_prompt(articles_comparison_texts):
    return f"""

        Frames are the way media outlets select, organize, and present information to the audience. For example, The UK
        media initially framed the migrant crisis in terms of negative economic impact, using dehumanizing language
        like "swarms of migrants" and "cockroaches." However, after the widely shared image of three-year-old Syrian
        Aylan Kurdi, the narrative shifted towards humanizing migrants, altering public perception.

        Viewpoints are defined as value-based opinions and attitudes. The viewpoint could be of the author of the
        news story or it could be presented through the inclusion of quotes and opinions that reflect the subjective
        values of individuals or groups. For instance, coverage of an environmental policy reducing carbon emissions
        may highlight perspectives of activists and experts supporting it, emphasizing the value of protecting the
        planet, while other stories may focus on opposing viewpoints of industry leaders, such as concerns about jobs
        being lost.

        Given the above information, perform the following task step by step:
            1. Read these articles about the same news event (the content is provided below) and understand them.
            2. Begin by identifying points where both articles agree on the news event's factual details.
            3. Then, pinpoint any factual discrepancies between the articles.
            4. Next, analyze the differences in frames between the articles.
            5. Now, analyze the differences in the viewpoints presented in each article.
            6. Finally, notice any selective omissions of information.

            Now, summarize the articles together in five sets of bullet points:

            * Upto five main points of agreement between the articles
            * Any points of factual disagreement
            * Differences in framing
            * Differences in viewpoints
            * Selective omissions

            Here are the articles:

        {articles_comparison_texts}

        Comparison:
        """


def keyword_prompt(headline):
    return f"""Please list the most relevant keywords from the following news headline including any proper
        nouns, unique phrases, and important concepts. These keywords should enable someone to understand the main focus
        of the article without reading it. Present the keywords as a comma-separated list.\n\n"
        Headline: \"{headline}\""""


def auto_chain_of_thought_prompt(article_content):
    # f-string kept from the original page, which had no placeholders here.
    header = f"""Frames are the way media outlets select, organize, and present information to the audience. For example, The UK
        media initially framed the migrant crisis in terms of negative economic impact, using dehumanizing language
        like "swarms of migrants" and "cockroaches." However, after the widely shared image of three-year-old Syrian
        Aylan Kurdi, the narrative shifted towards humanizing migrants, altering public perception.

        Viewpoints are defined as value-based opinions and attitudes. The viewpoint could be of the author of the
        news story or it could be presented through the inclusion of quotes and opinions that reflect the subjective
        values of individuals or groups. For instance, coverage of an environmental policy reducing carbon emissions
        may highlight perspectives of activists and experts supporting it, emphasizing the value of protecting the
        planet, while other stories may focus on opposing viewpoints of industry leaders, such as concerns about jobs
        being lost.

        Given the above information, perform the following task step by step:
            1. Read these articles about the same news event (the content is provided below) and understand them.
            2. Begin by identifying points where both articles agree on the news event's factual details.
            3. Then, pinpoint any factual discrepancies between the articles.
            4. Next, analyze the differences in frames between the articles.
            5. Now, analyze the differences in the viewpoints presented in each article.
            6. Finally, notice any selective omissions of information.

            First, list the publishers of the articles you are comparing, in order.
            Then, summarize the articles together in five sets of bullet points:

            * Upto five main points of agreement between the articles
            * Any points of factual disagreement
            * Differences in framing
            * Differences in viewpoints
            * Selective omissions

            Here are the articles:"""
    message = header
    for i, content in enumerate(article_content):
        message += f"Article {i+1}:\n{content}\n\n"

    message += """

                Comparison:"""
    return message

# PRISM: LLM-Based News Comparative Summarization

**PRISM** is a research-driven toolset designed to combat media polarization. It leverages Large Language Models (LLMs) to synthesize multiple news sources into comparative summaries, helping users access diverse perspectives. This repository contains the code for my thesis, featuring two interfaces (Web/Streamlit & Reddit) and a benchmarking suite for three prompting methodologies.

## 🚀 Overview

The core of this project compares three LLM architectures to determine which best highlights contrasting narratives in news media:

* **Zero-Shot Learning (ZSL)**: Direct summary generation.
* **Chain of Thought (CoT)**: Step-by-step reasoning for deep analysis.
* **Multiagent Group Chat (MGC)**: Collaborative agents debating different viewpoints.

## 📂 Repository Structure

| File / Folder | Description |
| --- | --- |
| `autograder.py` | The **LLM-as-a-Judge** framework used for automated evaluation. |
| `compare_multichat.py` | Implementation of the **Multiagent Group (MGC)** approach. |
| `compare_openai_3.py` | Implementation of **Chain of Thought (CoT)** and **Zero-Shot** logic. |
| `evaluation_scores.csv` | Raw data from the LLM-based autograder and manual evaluation. |
| `summaries_pairs.csv` | Dataset containing the human written pairs of news summaries for comparison. |
| `📰_Manual_Compare.py` | Main page of the **Streamlit Web App**: compare two or three news links you enter. |
| `pages/1_🗞️_Auto_Compare.py` | Enter one link; PRISM finds other coverage and compares it. |
| `pages/2_🧪_Demo_Mode.py` | Saved comparisons, including the thesis GPT-4 outputs. Works without a key. |
| `pages/3_📚_Media_Theory.py` | Optional reading: the media theory behind PRISM's five lenses and three methods. |
| `llm.py` | The one place every LLM call goes through (provider set by settings). |
| `news.py` | Article scraping and related-coverage search (Google News RSS, GDELT). |
| `prompts.py` | The app's prompts, unchanged from the thesis. |
| `scripts/build_demo.py` | Builds `demo_comparisons.json` for Demo mode. |

## 🧪 Evaluation Methodology

To determine the most effective summarization technique, I utilized a dual-layer evaluation strategy:

1. **LLM-as-a-Judge (Autograder):** `autograder.py` uses GPT-4 to score each method's summary against the human-written ground truth, 0–5 per category. The scores are in `evaluation_scores.csv`. They came out nearly even (average 3.62 zero shot, 3.63 chain of thought, 3.62 multi-agent), so the thesis treats them as a baseline.
2. **Manual Evaluation:** a thematic analysis of every summary against the ground truth and the original articles, counting omissions, factual inaccuracies and other mistakes. The annotated summaries are linked in the thesis appendix, not stored in this repo.

| Method | Omissions | Factual inaccuracies | Other | Total mistakes |
| --- | --- | --- | --- | --- |
| Chain of Thought | 7 | 5 | 0 | **12** |
| Multi-agent | 6 | 13 | 1 | 20 |
| Zero shot | 10 | 19 | 1 | 30 |

**Key Finding:** In the manual evaluation, the **Chain of Thought (CoT)** method made the fewest mistakes (12, against 20 for multi-agent and 30 for zero shot), especially fewer factual inaccuracies. None of the three methods caught the factual disagreements between articles that the human-written summaries found.

## 🤖 Thesis model vs. public demo model

The thesis results (`summaries_pairs.csv`, `evaluation_scores.csv`) were produced with **OpenAI GPT-4**. To let anyone try PRISM for free, the public demo runs the **same prompts and comparison logic** on a free-tier model (Google's `gemini-3.6-flash` by default). Its output will differ from the thesis results. **Demo mode** in the app shows the original GPT-4 outputs and scores.

All LLM calls go through `llm.py`, which uses the OpenAI Python SDK with a configurable `base_url`, so any OpenAI-compatible provider works.

## 🛠️ Run locally

Requires Python 3.11 or newer.

```bash
git clone https://github.com/AnanyaGrover1/prism-bot.git
cd prism-bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then add your key
streamlit run 📰_Manual_Compare.py
```

Without a key the app still opens: live comparisons are off and **Demo mode** works.

For the thesis scripts (`compare_multichat.py`, `compare_2_agents.py`, `autograder.py`), also run `pip install -r requirements-research.txt`. Note that `autograder.py` rewrites `evaluation_scores.csv`.

### LLM settings

Set these in `.streamlit/secrets.toml`, as environment variables, or in a `.env` file:

| Setting | Default | Meaning |
| --- | --- | --- |
| `LLM_BASE_URL` | `https://generativelanguage.googleapis.com/v1beta/openai/` | Any OpenAI-compatible endpoint |
| `LLM_API_KEY` | none | Key for that endpoint (not needed for Ollama) |
| `LLM_MODEL` | `gemini-3.6-flash` | Model name at that provider |
| `LLM_REASONING_EFFORT` | `low` on Gemini, unset elsewhere | `low` / `medium` / `high` for thinking models |
| `LLM_EXTRA_TOKENS` | `2048` | Extra output room so thinking models don't run out of tokens |

**Default, Google Gemini (free, no credit card):** create a key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and set `LLM_API_KEY`. Free-tier limits are per Google Cloud project; see [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits).

**OpenRouter:**
```toml
LLM_BASE_URL = "https://openrouter.ai/api/v1"
LLM_API_KEY = "your-openrouter-key"
LLM_MODEL = "a-model-id-from-openrouter.ai/models"   # free models end in ":free"
```

**Ollama (local, free, no key):** install [Ollama](https://ollama.com), run `ollama pull llama3.1`, then:
```toml
LLM_BASE_URL = "http://localhost:11434/v1"
LLM_MODEL = "llama3.1"
```

**Groq** also works (`https://api.groq.com/openai/v1`), but its free tier allows 8,000 tokens per minute. One comparison of three full articles can be larger than that.

### Finding related coverage (Auto Compare)

Auto Compare finds other coverage with free, keyless services: **Google News RSS** search first, then **Bing News RSS**, then the **GDELT DOC 2.0 API**. Google News links are encoded redirects that often can't be opened directly; when that happens PRISM uses the other two for the article links. GDELT allows one request every 5 seconds, so PRISM gives it at most about 20 seconds. It keeps 3–6 articles from outlets other than the one you entered and compares your article with the first two it can fetch.

### Demo mode

`demo_comparisons.json` holds the saved comparisons shown in Demo mode. To rebuild it:

```bash
python scripts/build_demo.py          # thesis GPT-4 results, no key needed
python scripts/build_demo.py --live   # also save examples from the current model
```

LLM answers are cached for a day and fetched pages for six hours (`st.cache_data`), which saves free-tier quota.

## ☁️ Deploy on Streamlit Community Cloud

1. In the app's **Settings → Secrets**, paste your settings, at least:
   ```toml
   LLM_API_KEY = "your-gemini-api-key"
   ```
   `LLM_BASE_URL` and `LLM_MODEL` are optional and default to Gemini.
2. Use Python 3.11 or newer for the app (chosen when the app is deployed).
3. Reboot the app after changing secrets or requirements.

## 🌐 Try it

[prismchatbot.streamlit.app](https://prismchatbot.streamlit.app/). It runs on a free tier. If the model is busy, open **Demo mode** to see saved comparisons.

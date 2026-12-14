"""Build demo_comparisons.json, the saved comparisons shown in Demo mode.

    python scripts/build_demo.py            # thesis results only (no key needed)
    python scripts/build_demo.py --live     # also run the open model on the
                                            # article sets in LIVE_EXAMPLES

Thesis results come from summaries_pairs.csv and evaluation_scores.csv,
which are read but never changed. They are the GPT-4 outputs from the thesis.
Live examples use the same prompts as the app, through llm.py.
"""

import argparse
import datetime
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

OUT_PATH = os.path.join(ROOT, "demo_comparisons.json")

CATEGORY_LABELS = {
    "common_facts": "Points of agreement",
    "diff_facts": "Factual disagreements",
    "diff_frames": "Differences in framing",
    "diff_viewpoints": "Differences in viewpoints",
    "selective_omissions": "Selective omissions",
}

# Article sets for --live. Each runs the Manual Compare page's zero-shot and
# chain-of-thought prompts. Pick stable, non-paywalled pages.
LIVE_EXAMPLES = [
    {
        "title": "Dobbs v. Jackson: Supreme Court overturns Roe v. Wade",
        "urls": [
            "https://www.foxnews.com/politics/supreme-court-overturns-roe-v-wade-dobbs-v-jackson-womens-health-organization",
            "https://www.cnn.com/2022/06/24/politics/dobbs-mississippi-supreme-court-abortion-roe-wade/index.html",
            "https://www.npr.org/2022/06/24/1102305878/supreme-court-abortion-roe-v-wade-decision-overturn",
        ],
    },
    {
        "title": "Students for Fair Admissions: Supreme Court ends affirmative action",
        "urls": [
            "https://www.npr.org/2023/06/29/1181138066/affirmative-action-supreme-court-decision",
            "https://www.foxnews.com/politics/supreme-court-strikes-down-affirmative-action-college-admissions",
            "https://www.cnn.com/2023/06/29/politics/affirmative-action-supreme-court-ruling/index.html",
        ],
    },
]


def thesis_examples():
    pairs = pd.read_csv(os.path.join(ROOT, "summaries_pairs.csv"))
    scores = pd.read_csv(os.path.join(ROOT, "evaluation_scores.csv"))
    examples = []
    for topic, rows in pairs.groupby("topic", sort=False):
        topic_scores = scores[scores["topic"] == topic].set_index("category")
        sections = []
        for _, row in rows.iterrows():
            s = topic_scores.loc[row["category"]] if row["category"] in topic_scores.index else None
            sections.append({
                "category": row["category"],
                "label": CATEGORY_LABELS.get(row["category"], row["category"]),
                "ground_truth": row["ground_truth"],
                "zero_shot": row["zero_shot"],
                "chain_of_thought": row["chain_of_thoughts"],
                "multiagent": row["multiagent"],
                "scores": None if s is None else {
                    "zero_shot": float(s["Score 1"]),
                    "chain_of_thought": float(s["Score 2"]),
                    "multiagent": float(s["Score 3"]),
                },
            })
        examples.append({"topic": topic, "sections": sections})
    return examples


def live_examples():
    import llm
    import prompts
    from news import fetch_article_content

    if not llm.is_configured():
        sys.exit("Set LLM_API_KEY (and optionally LLM_BASE_URL / LLM_MODEL) first.")

    results = []
    for ex in LIVE_EXAMPLES:
        print(f"\n== {ex['title']}")
        contents, used = [], []
        for url in ex["urls"]:
            text = fetch_article_content(url)
            print(f"  {'ok  ' if text else 'FAIL'} {url}")
            if text:
                contents.append(text)
                used.append(url)
        if len(contents) < 2:
            print("  skipped: fewer than two articles could be fetched")
            continue
        texts = "\n\n".join(
            [f"Article {i+1} Content:\n{c}" for i, c in enumerate(contents)])
        outputs = {}
        for key, build in [("zero_shot", prompts.manual_zero_shot_prompt),
                           ("chain_of_thought", prompts.manual_chain_of_thought_prompt)]:
            outputs[key] = llm.chat(build(texts), max_tokens=1000)
            print(f"  {key}: {len(outputs[key])} chars")
        results.append({
            "title": ex["title"],
            "urls": used,
            "model": llm.model_label(),
            "generated_on": datetime.date.today().isoformat(),
            **outputs,
        })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--live", action="store_true",
                        help="also generate live examples with the configured LLM")
    args = parser.parse_args()

    existing = {}
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH, encoding="utf-8") as f:
            existing = json.load(f)

    data = {
        "thesis": thesis_examples(),
        # Keep earlier live examples unless we are regenerating them.
        "live": live_examples() if args.live else existing.get("live", []),
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"\nWrote {OUT_PATH}: {len(data['thesis'])} thesis topics, "
          f"{len(data['live'])} live examples.")


if __name__ == "__main__":
    main()

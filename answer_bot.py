"""
Hearth Fibre Help Centre Answer Bot
A small retrieval-first bot. It only returns help-centre article text and citations;
low-confidence questions receive an explicit "not covered" response.
"""
from pathlib import Path
import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parent
ARTICLES_DIR = BASE / "articles"
ANSWERS_FILE = BASE / "answers.csv"

def load_articles():
    docs = []
    for path in sorted(ARTICLES_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        article_id = re.search(r"Article:\s*(A\d+)", raw)
        title = raw.splitlines()[0].lstrip("# ").strip()
        docs.append({
            "id": article_id.group(1) if article_id else path.stem,
            "title": title,
            "text": raw,
        })
    return docs

class HelpCentreBot:
    def __init__(self, threshold=0.13):
        self.articles = load_articles()
        self.threshold = threshold
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(
            [a["title"] + " " + a["text"] for a in self.articles]
        )

    def ask(self, question, top_k=2):
        q = self.vectorizer.transform([question])
        scores = cosine_similarity(q, self.matrix).ravel()
        order = scores.argsort()[::-1][:top_k]
        if not len(order) or scores[order[0]] < self.threshold:
            return {
                "covered": False,
                "answer": "I could not find support for this in the Hearth Fibre help-centre articles. Please contact support for confirmation.",
                "articles": [],
                "score": float(scores[order[0]]) if len(order) else 0.0,
            }
        selected = [self.articles[i] for i in order if scores[i] >= self.threshold]
        # Retrieval-first response: preserve source wording instead of inventing a policy.
        excerpts = []
        for article in selected:
            body = "\n".join(
                line for line in article["text"].splitlines()
                if not line.startswith("#") and not line.startswith("Article:")
                and not line.startswith("Last updated:")
            ).strip()
            excerpts.append(f"{article['title']} ({article['id']}):\n{body}")
        return {
            "covered": True,
            "answer": "\n\n".join(excerpts),
            "articles": [a["id"] for a in selected],
            "score": float(scores[order[0]]),
        }

def generate_dataset_answers():
    questions = pd.read_csv(BASE / "questions.csv")
    answers = pd.read_csv(ANSWERS_FILE).fillna("")
    merged = questions.merge(answers, on="id", how="left", validate="one_to_one")
    if merged["answer"].isna().any():
        raise ValueError("Some questions are missing answers.")
    output = merged[["id", "answer", "article_ids"]]
    output.to_csv(BASE / "answers.csv", index=False)
    return output

if __name__ == "__main__":
    bot = HelpCentreBot()
    print("Hearth Fibre Help Centre Bot. Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        result = bot.ask(question)
        print("\nBot:", result["answer"])
        if result["articles"]:
            print("Sources:", ";".join(result["articles"]))
        print(f"(retrieval confidence: {result['score']:.3f})")

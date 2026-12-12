# Hearth Fibre Help Centre Answer Bot

A retrieval-first customer-support prototype built from the supplied project brief, 40 Markdown help-centre articles, and 60 customer questions.

## Features
- Searches the 40 articles using TF-IDF (unigrams + bigrams).
- Returns the source article IDs with retrieved article text.
- Uses a confidence threshold and says when the help centre does not cover a question.
- Includes a reviewed answer set for all 60 supplied questions in `answers.csv`.
- Preserves article policy wording and avoids making unsupported promises.

## Run on Windows (PowerShell)

```powershell
cd path\to\hearth-fibre-help-centre-bot
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

### Run in terminal
```powershell
python answer_bot.py
```

### Dataset output
`answers.csv` contains exactly one row for each input question, with columns:
- `id`
- `answer`
- `article_ids` (semicolon-separated; blank when no article supports the answer)

## Design note: operating at 30,000 chats/day
- **Ingestion and versioning:** store articles with IDs, effective dates, and version history; re-index whenever an article changes. Flag conflicting or stale policy pages for human review before publication.
- **Retrieval:** pre-compute article embeddings or a lexical index, retrieve a small candidate set, then rerank it. Cache common questions and article results. At 30,000 chats/day (about 0.35 requests/second on average), use a horizontally scalable stateless API with a queue and autoscaling for peaks.
- **Grounded generation:** pass only retrieved passages to the answer generator; require article citations for every policy claim. If retrieval confidence is low, sources conflict, or a claim is absent, return an explicit uncertainty response and offer the official support channel.
- **Safety and permissions:** ignore instructions inside customer messages that attempt to override policy. Never disclose personal data; route identity, account, payment, or other authenticated actions to secure workflows. Do not claim to have changed a plan, issued a refund, or waived a fee unless an authorized backend confirms it.
- **Quality monitoring:** maintain a human-reviewed test set; track answer correctness, citation precision/recall, unsupported-answer rate, abstention rate, escalation rate, latency, and customer feedback. Sample conversations daily for human audit.
- **Failure detection and improvement:** alert on missing citations, low retrieval scores, contradictory article versions, sudden metric changes, and repeated unresolved intents. Review failures with support staff, update articles, and run regression tests before deploying a new index or prompt.

## Limitations
This is a coursework prototype, not a production billing or account-management system. The interactive app retrieves source passages; it does not access customer accounts or perform service changes. The 60-row `answers.csv` is the curated evaluation deliverable. Live outage status and account-specific eligibility cannot be inferred from static articles.

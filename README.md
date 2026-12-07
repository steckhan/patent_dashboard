# AI Safety Patent Dashboard

Streamlit dashboard for exploring AI safety patents.

Hover over the ⓘ icons beside filters, metrics, headings, and chart explanations
for guidance. Hover over chart marks to see their values. Open the **📖 Guide** tab
for an overview of the dashboard, scores, sources, and review workflow.

The **📄 Whitepaper** tab offers a German-language editorial synthesis and selected
patent documents for the autonomous-systems safety working group. That fixed selection
is independent of sidebar filters and saved reviews. It is based on source abstracts,
not a full claims analysis or current legal-status assessment. Two figures illustrate
the safety analysis framework and the editorial grouping of the selected records.
The tab focuses on the "Stand der Wissenschaft und Erfahrung aus der Praxis" section
of `data/main.tex`. A copyable LaTeX text snippet is provided for that existing
section; figures and source links are not included in the snippet. Scientific evidence
and practical experience still need to be added. The dashboard text is maintained
separately and is not automatically synchronized with the LaTeX file.

Alternatively, choose **Relevant markierte Patente** and click **Aus relevanten
Patenten neu zusammenstellen**. This creates a session snapshot of all manually saved
**Relevant** reviews, newest first and independent of sidebar filters. It provides a
draft overview with heuristic technology fields, existing editorial summaries where
available, and otherwise short original-language extracts; it does not generate a new
interpretive synthesis or include review notes. The full abstracts remain available
for checking, and the draft needs expert review. Missing source records are reported.
Recompile to pick up subsequent changes; the snapshot is not saved between sessions.

For an optional German synthesis, open **KI-Zusammenfassung mit lokalem Ollama**,
load the available local models, choose a model and source records, then explicitly
generate. Install and run Ollama on `127.0.0.1:11434` and download a model first.
Only the selected titles and abstracts are sent to this local endpoint; review notes
are excluded. Inputs over 16,000 characters require selecting fewer records. The
output is a draft, not evidence of scientific findings or practical effectiveness:
each paragraph includes a verbatim source excerpt, but this does not guarantee that
its claims are supported. Verify every claim and add research and practice evidence.
The Ollama draft and its copyable LaTeX are session-only.

Alternatively, choose **KI-Zusammenfassung mit Claude API**. Set
`ANTHROPIC_API_KEY` in the server environment or enter it in the password field.
The key is not written to the project files. After explicit confirmation, the
selected titles and abstracts are transmitted to Anthropic; API charges may apply.
Review notes are excluded. As with Ollama, verify the draft and its source excerpts.
Never commit or share API keys; revoke and replace any key exposed in chat.

## Setup
```bash
pip install -r requirements.txt
./run.sh
```

## Data
The dashboard loads the newest `data/patente_*.csv` Google Patents export and
`data/Anlage 1 - KI im Arbeitsschutz_Ergebnisse.xlsx` (the `Patentfamilie` sheet)
automatically. The current files contain 334 Google Patents publications and 135
Orbit/FAMPAT patent families. Use the **Source** or **Record Level** sidebar filters
to view either source, and the family analysis tab to explore legal status and markers.

Publications and families are different record levels and can overlap; combined counts
are not counts of unique inventions. For Orbit/FAMPAT records, the earliest family
publication date is used as a proxy for the filing date because the workbook does not
provide one. Filing-year charts and filters therefore use that proxy for these records.
The keyword-based relevance scores use limited English and German terms and may miss
relevant records; the workbook markers remain available for filtering and expert review.

## Scoring
The 0–3 priority score is a weighted screening heuristic: AI relevance 20%, safety
relevance 25%, regulatory relevance 20%, BAuA fit 20%, market readiness 10%, and
criticality 5%. Machine reference and safety function feed several of these scores and
the separate safety index. English and German title/abstract keywords and available IPC
codes are used directly; there is no automatic translation. Coverage is incomplete, so a
low score does **not** mean a record is irrelevant. Expert review is essential.

Scores are not calibrated across Google Patents publications and Orbit/FAMPAT families:
their languages, search strategies, record levels, and IPC availability differ. The
Regulatory & BAuA tab shows input coverage and screening candidates by source, and the
review queue defaults to ranking within each source. Orbit workbook markers are displayed
separately and are not used to boost scores. Recalculation does not change saved reviews.

## Research workflow

Use the **Review Queue** tab to work through unreviewed publications and patent families.
Select a record, inspect its abstract and source link, then save a researcher decision,
rationale, tags, and optionally a watchlist flag and next action. The queue shows progress
and can export reviewed records or the watchlist to CSV. Dashboard sidebar filters also
apply to the queue and its export.

Assessments persist between app restarts in `data/reviews.sqlite3` (created automatically
on first launch and ignored by git). Back up this file to retain your notes when moving
the dashboard to another machine. Automated relevance scores are independent of the
researcher's decisions.

The database is loaded automatically on startup and whenever the dashboard reruns. In
**Review Queue**, use **Reload saved assessments** to read it again, then choose **Relevant**
or **All** to see saved decisions (the queue initially shows only unreviewed records).
Clear sidebar filters if a saved record is hidden. The database stores assessments, not
the patent data or dashboard filters; keep the CSV and Excel files in `data/` as well.

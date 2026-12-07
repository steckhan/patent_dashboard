"""Editorial patent selection for the autonomous-systems safety working group.

Interpretations are based on the title and abstract in the named data sources,
not on a complete examination of patent claims or current legal status.
"""

import re
from collections import Counter

import pandas as pd
import plotly.graph_objects as go

from data_utils import extract_jurisdiction

TRANSFERSTAND_TITLE = "Ergänzende Erkenntnisse aus der Patentrecherche"
TRANSFERSTAND_FUNCTIONS = ('Überwachen /<br>Erkennen', 'Risiko / Zustand<br>bewerten',
                           'Warnen', 'Direkt<br>eingreifen')
# Editorial coding from the abstracts; a missing cell is not a finding of absence.
TRANSFERSTAND_FUNCTION_MATRIX = {
    'IN202441097265': ('Optische Personenerkennung in Gefahrenzonen', None, None,
                      'Roboterbetrieb anhalten'),
    'CN224144706': ('KI-Bilderkennung menschlicher Gestalten', None, 'Alarmsignal auslösen',
                    'Stopp über die Roboterschnittstelle auslösen'),
    'US11629817': ('Körperteile im Gefahrenbereich anhand von Arbeitsbildern erkennen', None,
                   'Alarm auslösen', 'Spannfutter oder Schneidwerkzeug anhalten'),
    'BR102022012536': ('Personen, Objekte und Gefahrensituationen per Bildauswertung erkennen',
                       None, 'Fahrpersonal optisch und akustisch warnen',
                       'Eingriff in die Steuerung als Option'),
    'DE102021106584': ('Anlage mit mobilen Robotern und bewegten Maschinen erfassen',
                      'Dynamische Risikobeurteilung anhand einer digitalen Karte', None, None),
    'DE202021101370': ('Sensordaten zur Absicherung einer Anlage mit mobilen Robotern erfassen',
                      None, None, None),
    'EP4145411': ('Position einer Person und Zustand von Türen oder Abdeckungen erfassen',
                  'Personensicherheitszustand aus beiden Informationen ableiten', None, None),
    'CN116911618': ('Sensordaten aus der Produktionslinie erfassen',
                    'Produktionsrisiken mit einem trainierten Modell bewerten', None, None),
    'US20230410623': ('Sicherheitsverstöße im Kamerabild erkennen', None,
                     'Personen in der Nähe auf den Verstoß hinweisen', None),
    'CN115240361': ('Produktionslinie per Video sowie auf Feuer und Gefahrgase überwachen',
                    None, 'Frühwarnung vor Gefahren', None),
    'IN202541005167': ('Personen und Umgebungsparameter wie Gaskonzentrationen erfassen',
                      None, None, None),
    'IN202541038842': ('Schachtabdeckungen und Gefahrgase überwachen', None,
                      'Notfallteams bei Auffälligkeiten alarmieren', None),
    'IN202541043016': ('Gaslecks und weitere Gefahren an Flüssiggasflaschen erkennen',
                      None, 'Hinweise und Alarme ausgeben', None),
}
TRANSFERSTAND_FAMILY_IDS = frozenset(TRANSFERSTAND_FUNCTION_MATRIX)
TRANSFERSTAND_TEXT = """
Für die qualitative Patentauswertung zum technischen Arbeitsschutz wurden
Titel und Kurzfassungen von 13 im Patent-Dashboard manuell als relevant
bewerteten Orbit/FAMPAT-Patentfamilien betrachtet (Stand: 26. November 2026).
Die Auswahl ist nicht repräsentativ und die Zahl der Familien ist nicht
mit der Zahl unterschiedlicher technischer Ansätze gleichzusetzen.

Die Dokumente beschreiben unterschiedliche Rollen für Sensorik und KI.
Einige Ansätze koppeln die optische Personenerkennung in Gefahrenbereichen
an einen Maschinen- oder Roboterstopp (z. B. IN202441097265 und US11629817).
Andere unterstützen Beschäftigte durch Warnungen bei erkannten
Sicherheitsverstößen (US20230410623) oder überwachen Gefahrenbereiche und
Umgebungsparameter wie Gaskonzentrationen (IN202541005167). Weitere
Ansätze nutzen Sensordaten für die anlagenweite Sicherheitsüberwachung
mobiler Roboter und bewegter Maschinen (DE102021106584) oder für die
Bewertung von Risiken in der Produktion (CN116911618).

Für den Praxistransfer ist entscheidend, ob das System lediglich informiert
oder warnt oder selbst in den Maschinenbetrieb eingreift. Davon hängt ab,
welche Schutzreaktion und welche Absicherung bei Fehl- oder Nichterkennung
nachzuweisen sind. Die Patentdokumente liefern Gestaltungsbeispiele;
betriebliche Erprobung und Wirksamkeit lassen sich aus den Kurzfassungen
nicht ableiten.
""".strip()

WHITEPAPER_INTRO = """
### Einordnung

Autonome Systeme müssen Menschen und ihre Umgebung wahrnehmen, Risiken bewerten
und bei Bedarf ihre Bewegung oder ihren Betrieb verändern. Die ausgewählten
Patentdokumente illustrieren dafür verschiedene Ansätze: bildbasierte Erkennung
mit Stopp, situationsabhängige Risikobewertung, sicherheitsbewusste Bewegungsplanung
und eine zusätzliche, möglichst unabhängige Sicherheitsüberwachung.

Für die AG ist besonders relevant, **wie aus einer unsicheren Wahrnehmung eine
verlässliche Schutzreaktion wird**. Die Dokumente beschreiben technische Konzepte;
ob diese im jeweiligen Einsatz wirksam und hinreichend zuverlässig sind, lässt sich
aus den Kurzfassungen nicht ableiten.
"""

WHITEPAPER_STATE = """
Die folgende Patentübersicht ergänzt die wissenschaftliche und praktische
Bestandsaufnahme um ausgewählte technische Ansätze zum Schutz beim Einsatz
autonomer oder bewegter Maschinen. Sie beruht auf Titeln und Kurzfassungen
von fünf Orbit/FAMPAT-Patentfamilien und drei Google-Patents-Veröffentlichungen.
Die Auswahl ist redaktionell und nicht vollständig; Familien und
Veröffentlichungen können sich überschneiden. Aus den Patentdokumenten allein
lassen sich weder Wirksamkeit noch praktische Verbreitung oder technologischer
Reifegrad ableiten. Die wissenschaftliche Evidenz und Praxiserfahrungen sind
gesondert zu ergänzen.
"""

WHITEPAPER_METHOD = """
### Auswahl und Grundlage

Die Auswahl ist eine qualitative, redaktionelle Zusammenstellung für die AG Sicherheit
autonomer Systeme, keine vollständige Patentrecherche und kein Ranking. Berücksichtigt
wurden ein direkter Bezug zu autonomen oder bewegten Maschinen, Personenschutz,
Risikobewertung und die Vielfalt der Schutzansätze. Fünf ausgewählte Orbit/FAMPAT-Familien
waren in den vorliegenden Arbeitsbewertungen als relevant markiert; drei ergänzende
Google-Patents-Veröffentlichungen erweitern die Perspektive. Die Auswahl ist fest
und bildet den Stand der vorliegenden Daten ab.

Grundlage sind Titel und Kurzfassungen aus dem Orbit/FAMPAT-Arbeitsblatt
`Patentfamilie` und dem Google-Patents-Export `patente_20260520_1512_enriched.csv`.
Orbit-Datensätze stehen für Familien, Google-Datensätze für Einzelveröffentlichungen.
Familien und Veröffentlichungen können sich überschneiden; die Auswahl ist keine
Zählung eindeutiger Erfindungen. Die möglichen Überschneidungen wurden nicht vollständig
anhand der Patentfamilien verifiziert.
"""

WHITEPAPER_FINDINGS = """
### Übergreifende Erkenntnisse

1. **Erkennen und anhalten:** IN202441097265 und CN224144706 verbinden optische
   Personenerkennung mit einem Roboterstopp. US11629817 überträgt den Ansatz auf
   die Bearbeitung an Maschinen. Erkennungsgrenzen, Reaktionszeit und Stoppweg sind
   entscheidende Prüfgegenstände, nicht bereits belegte Eigenschaften.
2. **Risiken situationsabhängig bewerten:** EP4197710A1 beschreibt eine Bewertung
   aus Kollisionswahrscheinlichkeit und Schwere; DE102021106584 eine dynamische
   Risikobeurteilung anhand einer digitalen Karte. Beide veranschaulichen, dass
   Schutzmaßnahmen vom jeweiligen Kontext abhängen können.
3. **Schutz in Planung und Architektur verankern:** US20240336285A1 berücksichtigt
   Kollisionsvermeidung bei der Auswahl von Fahrwegen. US20250083704A1 beschreibt
   getrennte Sicherheitsbewertungen und eine zusätzliche Kollisionsvermeidung.
   Unabhängigkeit und gemeinsame Fehlerursachen wären gesondert nachzuweisen.
4. **Überwachung ersetzt nicht automatisch Schutz:** IN202541005167 beschreibt
   einen mobilen Roboter zur Überwachung gefährlicher Umgebungen. Warnung und
   Informationsgewinn sind von einer unmittelbar sicherheitsgerichteten Abschaltung
   zu unterscheiden.

**Einordnung:** Eine Patentanmeldung oder Patentschrift belegt weder praktische
Wirksamkeit noch Konformität, Marktreife, Schutzrechtsumfang oder einen aktuell
gültigen Rechtsstatus. Die offenen Fragen sind Empfehlungen der AG-Analyse und keine
im Patent nachgewiesenen Mängel.
"""

# The key includes the source and record level so that a publication and a family
# with a similar number cannot accidentally be presented as the same source record.
WHITEPAPER_PATENTS = [
    {
        'patent_id': 'IN202441097265', 'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
        'heading': 'Personenerkennung und Stopp autonomer Roboter',
        'summary': 'Die Kurzfassung beschreibt eine YOLO-basierte Personenerkennung in definierten Gefahrenzonen, die den Roboterbetrieb anhalten soll. Ein Dashboard zeigt unter anderem Video und Ereignisse.',
        'relevance': 'Beispiel für eine direkte Kopplung von KI-Wahrnehmung und Schutzreaktion in industriellen Arbeitsbereichen.',
        'questions': 'Erkennungszuverlässigkeit bei Verdeckung und veränderter Umgebung, Reaktionszeit und Verhalten bei Ausfall der Erkennung prüfen.',
    },
    {
        'patent_id': 'CN224144706', 'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
        'heading': 'Sicherer Stopp über eine Erkennungs- und Signalschnittstelle',
        'summary': 'Das Gebrauchsmuster beschreibt eine KI-Bilderkennung menschlicher Gestalten, einen Alarmausgang und einen Signaladapter zu Sicherheitsstopp-Schnittstellen mehrerer Roboter.',
        'relevance': 'Macht die Schnittstelle zwischen optischer Erkennung und Stoppfunktion mehrerer Roboter zum Analysegegenstand.',
        'questions': 'Signalübertragung, Fehlersicherheit und Zusammenspiel der Stopp-Schnittstellen vertieft untersuchen.',
    },
    {
        'patent_id': 'US11629817', 'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
        'heading': 'Schutz bei spanender Bearbeitung',
        'summary': 'Arbeitsbilder werden laut Kurzfassung KI-basiert ausgewertet. Gelangt ein Körperteil in eine Gefahrenzone, sollen Spannfutter oder Schneidwerkzeug gestoppt und ein Alarm ausgelöst werden.',
        'relevance': 'Vergleichsbeispiel für die Übertragung bildbasierter Schutzansätze auf bewegte Bearbeitungsmaschinen; nicht speziell ein autonomer Roboter.',
        'questions': 'Zonendefinition, Erkennung einzelner Körperteile und Anhaltezeit der Maschine prüfen.',
    },
    {
        'patent_id': 'DE102021106584', 'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
        'heading': 'Dynamische Risikobeurteilung einer Anlage mit mobilen Robotern',
        'summary': 'Beschrieben werden autonome mobile Roboter, bewegte Maschinen, Sensoren und eine digitale Karte. Ein lokales Sicherheitssystem soll Risikobeurteilungen zyklisch oder bei Änderungen erstellen und über Risikominderung entscheiden.',
        'relevance': 'Beispiel für anlagenweite Sicherheitsbetrachtung bei veränderlicher Umgebung und mehreren bewegten Einheiten.',
        'questions': 'Aktualität der Karte, Erkennung von Abweichungen und Nachvollziehbarkeit automatisch abgeleiteter Maßnahmen prüfen.',
    },
    {
        'patent_id': 'IN202541005167', 'source': 'Orbit/FAMPAT', 'record_level': 'Patent Family',
        'heading': 'Autonomer Roboter zur Überwachung chemischer Gefahren',
        'summary': 'Ein autonom navigierender Roboter soll Personen in Gefahrenzonen erkennen und unter anderem Gaskonzentration und Temperatur überwachen.',
        'relevance': 'Zeigt den Einsatz autonomer Systeme zur Informationsgewinnung in gefährlichen Arbeitsumgebungen; die Kurzfassung belegt keine automatische Schutzabschaltung.',
        'questions': 'Eigene Sicherheit der Navigation, Sensorabdeckung und Reaktion auf kritische Messwerte untersuchen.',
    },
    {
        'patent_id': 'EP4197710A1', 'source': 'Google Patents', 'record_level': 'Patent Publication',
        'heading': 'Situationsabhängige Risikobewertung bei Mensch und Roboter',
        'summary': 'Das System bestimmt aus Sensordaten ein Personenmerkmal und einen Risikowert anhand von Kollisionswahrscheinlichkeit und Schwere. Bei Überschreiten eines Schwellenwerts kann es eine mindernde Anweisung an den Roboter erzeugen.',
        'relevance': 'Verbindet Wahrnehmung, Risikobewertung und mögliche Anpassung der Roboteraktion.',
        'questions': 'Herleitung und Validierung des Risikowerts, Schwellenwerte sowie Verhalten bei unsicheren Sensordaten prüfen.',
    },
    {
        'patent_id': 'US20240336285A1', 'source': 'Google Patents', 'record_level': 'Patent Publication',
        'heading': 'Sicherheitsbewusste Auswahl von Fahrwegen',
        'summary': 'Alternative Wege autonomer Maschinen werden anhand von Hindernissen und vorhergesagten Bewegungen bewertet; nicht ausreichend kollisionsfreie Wege können abgewertet oder ausgeschlossen werden.',
        'relevance': 'Veranschaulicht präventive Risikominderung bereits in der Bewegungsplanung.',
        'questions': 'Prognosefehler anderer Verkehrsteilnehmer, ungeplante Bewegungen und verbleibende sichere Optionen untersuchen.',
    },
    {
        'patent_id': 'US20250083704A1', 'source': 'Google Patents', 'record_level': 'Patent Publication',
        'heading': 'Aufteilung und unabhängige Überwachung von Sicherheitsfunktionen',
        'summary': 'Die Kurzfassung beschreibt mehrere Sicherheitsbewertungen, etwa einen Verhaltensplaner und eine zusätzliche Kollisionsvermeidung, um ein höheres Sicherheitsintegritätsniveau zu erreichen.',
        'relevance': 'Beispiel für eine Architektur mit unterschiedlichen Schutzpfaden statt ausschließlicher Abhängigkeit vom primären Planer.',
        'questions': 'Tatsächliche Unabhängigkeit, gemeinsame Sensoren und Fehler sowie die Begründung des Integritätsniveaus prüfen.',
    },
]


def _latex_escape(text):
    replacements = {
        '\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '&': r'\&',
        '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_', '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}',
    }
    return ''.join(replacements.get(char, char) for char in text)


def build_transferstand_latex():
    text = _latex_escape(TRANSFERSTAND_TEXT).replace('z. B.', r'z.\,B.')
    return rf'\paragraph{{{TRANSFERSTAND_TITLE}}}' + '\n' + text


def _latex_inline(text):
    """Convert the limited bold and code formatting used in the editorial text."""
    parts = re.split(r'(\*\*.*?\*\*|`[^`]*`)', text, flags=re.DOTALL)
    result = []
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            result.append(r'\textbf{' + _latex_escape(part[2:-2]) + '}')
        elif part.startswith('`') and part.endswith('`'):
            result.append(r'\texttt{' + _latex_escape(part[1:-1]) + '}')
        else:
            result.append(_latex_escape(part))
    return ''.join(result)


def _markdown_to_latex(text):
    """Convert the headings, numbered lists and inline markup in this white paper."""
    result = []
    for block in re.split(r'\n\s*\n', text.strip()):
        if block.startswith('### '):
            result.append(r'\subsection{' + _latex_inline(block[4:].strip()) + '}')
        elif re.match(r'^\d+\.\s', block):
            items = re.split(r'(?m)^\s*\d+\.\s+', block)[1:]
            result.append('\\begin{enumerate}\n' +
                          '\n'.join(r'\item ' + _latex_inline(item.strip()) for item in items) +
                          '\n\\end{enumerate}')
        else:
            result.append(_latex_inline(block))
    return '\n\n'.join(result)


def build_whitepaper_latex():
    """Build a copyable snippet for insertion within the existing LaTeX section."""
    parts = [
        '% Einfügen in die bestehende Sektion „Stand der Wissenschaft und Erfahrung aus der Praxis“.',
        '% Die Dashboard-Abbildungen und Quellenlinks sind nicht Teil dieses Textauszugs.',
    ]
    parts.extend(_markdown_to_latex(text) for text in (
        WHITEPAPER_INTRO, WHITEPAPER_STATE, WHITEPAPER_METHOD, WHITEPAPER_FINDINGS,
    ))
    parts.append(r'\subsection{Ausgewählte Patentdokumente}')
    for patent in WHITEPAPER_PATENTS:
        heading = _latex_escape(f"{patent['patent_id']} – {patent['heading']}")
        source = _latex_escape(f"{patent['source']} · {patent['record_level']}")
        parts.append(
            r'\subsubsection{' + heading + '}\n\n' + source + '\n\n'
            + r'\textbf{Ansatz:} ' + _latex_escape(patent['summary']) + '\n\n'
            + r'\textbf{Bedeutung für die AG:} ' + _latex_escape(patent['relevance']) + '\n\n'
            + r'\textbf{Vertiefungsbedarf:} ' + _latex_escape(patent['questions'])
        )
    return '\n\n'.join(parts) + '\n'


def compile_relevant_records(df, reviews):
    """Snapshot all manually relevant reviews against unfiltered source records."""
    rows = {}
    for _, row in df.drop_duplicates(subset=['source', 'record_level', 'patent_id']).iterrows():
        key = tuple(str(row[field]) for field in ('source', 'record_level', 'patent_id'))
        rows[key] = row
    relevant = [(key, review) for key, review in reviews.items()
                if review.get('decision') == 'Relevant']
    relevant.sort(key=lambda item: (item[1].get('reviewed_at') or '', item[0]), reverse=True)

    def clean(value):
        return str(value).strip() if pd.notna(value) else ''

    records, missing = [], []
    for key, review in relevant:
        if key not in rows:
            missing.append(key)
            continue
        row = rows[key]
        records.append({
            'source': key[0], 'record_level': key[1], 'patent_id': key[2],
            'title': clean(row.get('title')), 'abstract': clean(row.get('abstract')),
            'url': clean(row.get('url')), 'reviewed_at': review.get('reviewed_at') or '',
            'technology_fields': clean(row.get('technology_fields')),
        })
    return {'records': records, 'missing': missing}


RELEVANT_INTRO = (
    "Die folgende patentbasierte Bestandsaufnahme beruht auf den in der Review Queue "
    "manuell als relevant bewerteten und in den geladenen Daten verfügbaren "
    "Quelldatensätzen. Die Auswahl ist nicht vollständig. Patentfamilien und "
    "Einzelveröffentlichungen können sich überschneiden."
)


RELEVANT_LIMITATIONS = (
    "Die Patentdokumente illustrieren technische Ansätze, belegen aber weder deren "
    "Wirksamkeit noch praktische Verbreitung oder technologischen Reifegrad. "
    "Eine Bewertung des Forschungs- und Transferstands sowie der Auswirkungen auf "
    "Beschäftigte erfordert ergänzende wissenschaftliche Literatur und Praxisevidenz."
)


def _first_source_sentence(abstract):
    """Select a complete opening sentence without inventing or translating content."""
    text = ' '.join(abstract.split())
    for match in re.finditer(r'[.!?](?=\s|$)', text):
        end = match.end()
        token = text[:end].split()[-1].lower()
        if token in {'e.g.', 'i.e.', 'z.', 'b.', 'bzw.', 'dr.', 'mr.', 'mrs.', 'fig.', 'no.'}:
            continue
        if re.fullmatch(r'[a-z]\.', token):
            continue
        return text[:end]
    return text


def build_relevant_summary(snapshot):
    """Make a traceable draft from heuristic fields and the selected source records."""
    editorial = {(p['source'], p['record_level'], p['patent_id']): p for p in WHITEPAPER_PATENTS}
    topics = {}
    items = []
    for patent in snapshot['records']:
        ref = f"{patent['patent_id']} ({patent['source']}, {patent['record_level']})"
        for field in dict.fromkeys(part.strip() for part in patent.get('technology_fields', '').split(',')):
            if field and field != 'Unclassified':
                topics.setdefault(field, []).append(ref)
        key = (patent['source'], patent['record_level'], patent['patent_id'])
        if key in editorial:
            items.append({'ref': ref, 'text': editorial[key]['summary'], 'kind': 'editorial'})
        elif patent['abstract']:
            items.append({'ref': ref, 'text': _first_source_sentence(patent['abstract']), 'kind': 'extract'})
        else:
            items.append({'ref': ref, 'text': patent['title'] or 'Kein Titel verfügbar.', 'kind': 'title'})
    return {'topics': topics, 'items': items}


def build_relevant_latex(snapshot):
    """Build a concise, traceable LaTeX draft for the existing section."""
    summary = build_relevant_summary(snapshot)
    parts = [
        '% Einfügen in die bestehende Sektion „Stand der Wissenschaft und Erfahrung aus der Praxis“.',
        '% Entwurf prüfen; Quellenlinks und Bewertungen sind nicht Teil dieses Textauszugs.',
        r'\paragraph{Patentbasierte Bestandsaufnahme}',
        _latex_escape(RELEVANT_INTRO),
    ]
    if summary['topics']:
        parts.append(_latex_escape(
            "Die Schlagwort- und IPC-basierte Erkennung des Dashboards liefert "
            "Hinweise auf folgende Themenfelder (Mehrfachzuordnungen möglich; "
            "die Zuordnungen sind nicht fachlich validiert):"
        ))
        parts.append('\\begin{itemize}\n' + '\n'.join(
            r'\item ' + _latex_escape(field + ': ' + '; '.join(refs) + '.')
            for field, refs in sorted(summary['topics'].items())
        ) + '\n\\end{itemize}')
    else:
        parts.append("Für diese Auswahl liegen keine erkannten Themenfelder vor.")
    parts.append(_latex_escape(
        "Die folgenden Beispiele enthalten vorhandene redaktionelle Zusammenfassungen "
        "oder gekennzeichnete Originalauszüge; sie sind vor Übernahme fachlich zu prüfen."
    ))
    for item in summary['items']:
        ref = _latex_escape(item['ref'])
        text = _latex_escape(item['text'])
        if item['kind'] == 'editorial':
            parts.append(ref + ': ' + text)
        elif item['kind'] == 'extract':
            parts.append(ref + ': Originalauszug: ' + r'\enquote{' + text + '}.')
        else:
            parts.append(ref + ': Keine Kurzfassung verfügbar; Titel: ' + r'\enquote{' + text + '}.')
    parts.append(_latex_escape(RELEVANT_LIMITATIONS))
    return '\n\n'.join(parts) + '\n'


def format_ollama_sources(sources):
    return '; '.join(
        f"{source['patent_id']} ({source['source']}, {source['record_level']})"
        for source in sources
    )


def build_ollama_latex(result):
    """Render the reviewed-source synthesis for insertion in the existing section."""
    parts = [
        '% KI-Entwurf anhand der genannten Patentdokumente; Aussagen und Quellen fachlich prüfen.',
        '% Wissenschaftliche Literatur und Praxisevidenz müssen gesondert ergänzt werden.',
        r'\paragraph{Patentbasierte Bestandsaufnahme}',
        _latex_escape(RELEVANT_INTRO),
    ]
    for paragraph in result['paragraphs']:
        parts.append(_latex_escape(paragraph['text']) + ' (' +
                     _latex_escape(format_ollama_sources(paragraph['sources'])) + ').')
    parts.append(_latex_escape(RELEVANT_LIMITATIONS))
    return '\n\n'.join(parts) + '\n'


# These categories follow the four editorial findings, not an automated
# classification or a count of distinct inventions.
WHITEPAPER_FIGURE_GROUPS = [
    ('Erkennen und anhalten', ['IN202441097265', 'CN224144706', 'US11629817']),
    ('Situationsabhängige Risikobewertung', ['EP4197710A1', 'DE102021106584']),
    ('Planung und Sicherheitsarchitektur', ['US20240336285A1', 'US20250083704A1']),
    ('Überwachung und Information', ['IN202541005167']),
]


def build_reviewed_jurisdiction_figure(records):
    """Count one patent-number prefix per available reviewed source record."""
    counts = Counter(extract_jurisdiction(record['patent_id']) for record in records)
    codes = sorted(counts, key=lambda code: (-counts[code], code))
    labels = {
        'BR': 'Brasilien (BR)', 'CN': 'China (CN)', 'DE': 'Deutschland (DE)',
        'EP': 'Europäisches Patentamt (EP)', 'IN': 'Indien (IN)', 'JP': 'Japan (JP)',
        'KR': 'Südkorea (KR)', 'US': 'USA (US)', 'WO': 'WIPO (WO)', 'Other': 'Sonstige',
    }
    values = [counts[code] for code in codes]
    fig = go.Figure(go.Bar(
        x=values, y=[labels[code] for code in codes], orientation='h',
        text=values, textposition='outside', cliponaxis=False,
        marker_color='#246a73',
        hovertemplate='%{y}: %{x} Datensätze<extra></extra>',
    ))
    fig.update_layout(
        height=max(285, 32 * len(codes) + 80),
        margin=dict(l=20, r=30, t=10, b=45),
        xaxis=dict(title='Anzahl der Quelldatensätze', rangemode='tozero', dtick=1),
        yaxis=dict(autorange='reversed', automargin=True),
    )
    return fig


def build_transferstand_matrix():
    """Show which safety functions are described in each reviewed abstract."""
    fig = go.Figure()
    family_ids = list(TRANSFERSTAND_FUNCTION_MATRIX)
    for index, label in enumerate(TRANSFERSTAND_FUNCTIONS):
        marked = [(patent_id, functions[index])
                  for patent_id, functions in TRANSFERSTAND_FUNCTION_MATRIX.items()
                  if functions[index]]
        fig.add_scatter(
            x=[label] * len(marked), y=[patent_id for patent_id, _ in marked],
            text=[detail for _, detail in marked], mode='markers',
            marker=dict(symbol='square', size=15, color='#246a73'),
            hovertemplate='%{y}<br>%{text}<extra></extra>',
            showlegend=False,
        )
    fig.update_layout(
        height=515, margin=dict(l=20, r=20, t=65, b=15),
        xaxis=dict(categoryorder='array', categoryarray=TRANSFERSTAND_FUNCTIONS,
                   side='top', fixedrange=True, tickfont=dict(size=12), showgrid=True),
        yaxis=dict(categoryorder='array', categoryarray=family_ids,
                   autorange='reversed', fixedrange=True, showgrid=True),
    )
    return fig


def build_transferstand_flow():
    """Contrast a warning for people with an intervention in machine operation."""
    fig = go.Figure()
    boxes = [
        (1.5, 2, 'Erkennen', 'Person oder Gefahr<br>erfassen', '#eaf5f5', '#246a73'),
        (4.5, 2, 'Bewerten', 'Gefahr oder Zustand<br>einordnen', '#eaf5f5', '#246a73'),
        (8, 3, 'Warnen', 'Personen oder<br>Einsatzkräfte informieren', '#fff4dd', '#8a5a00'),
        (8, 1, 'Eingreifen', 'z. B. Maschine oder<br>Roboter stoppen', '#e8eefb', '#325685'),
    ]
    for x, y, title, detail, fill, border in boxes:
        width = 1.5 if x == 8 else 1.25
        fig.add_shape(type='rect', x0=x-width, x1=x+width, y0=y-0.53, y1=y+0.53,
                      line=dict(color=border, width=2), fillcolor=fill)
        fig.add_annotation(x=x, y=y, text=f'<b>{title}</b><br>{detail}', showarrow=False,
                           font=dict(color='#182534', size=13), align='center')
    fig.add_shape(type='line', x0=5.75, x1=6.05, y0=2, y1=2,
                  line=dict(color='#46566a', width=2))
    fig.add_shape(type='line', x0=6.05, x1=6.05, y0=1, y1=3,
                  line=dict(color='#46566a', width=2))
    for start, end, y in [(2.75, 3.25, 2), (6.05, 6.5, 3), (6.05, 6.5, 1)]:
        fig.add_annotation(x=end, y=y, ax=start, ay=y, xref='x', yref='y',
                           axref='x', ayref='y', text='', showarrow=True,
                           arrowhead=2, arrowcolor='#46566a', arrowwidth=2)
    fig.update_layout(
        height=290, margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(range=[0, 9.75], visible=False, fixedrange=True),
        yaxis=dict(range=[0.2, 3.8], visible=False, fixedrange=True),
        paper_bgcolor='white', plot_bgcolor='white',
    )
    return fig


def build_safety_concept_figure():
    """Illustrate an analytical framework, not a specific patent architecture."""
    fig = go.Figure()
    boxes = [
        (0, 'Wahrnehmen', 'Menschen, Umgebung<br>und Veränderungen'),
        (1, 'Bewerten / Planen', 'Risiko einschätzen<br>oder Wege auswählen'),
        (2, 'Reagieren', 'z. B. Warnen, Anpassen<br>oder Anhalten'),
    ]
    for x, title, detail in boxes:
        fig.add_shape(type='rect', x0=x * 3, x1=x * 3 + 2.5, y0=0.35, y1=1.35,
                      line=dict(color='#246a73', width=2), fillcolor='#eaf5f5')
        fig.add_annotation(x=x * 3 + 1.25, y=0.85, showarrow=False,
                           text=f'<b>{title}</b><br>{detail}', align='center')
        if x:
            fig.add_annotation(x=x * 3 - 0.05, y=0.85, ax=x * 3 - 0.45, ay=0.85,
                               xref='x', yref='y', axref='x', ayref='y',
                               text='', showarrow=True, arrowhead=2, arrowsize=1.2,
                               arrowcolor='#246a73')
    fig.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10),
                      xaxis=dict(range=[-0.1, 8.6], visible=False, fixedrange=True),
                      yaxis=dict(range=[0, 1.7], visible=False, fixedrange=True),
                      paper_bgcolor='white', plot_bgcolor='white')
    return fig


def build_patent_overview_figure():
    """Map each selected source record to its editorial finding."""
    groups = [name for name, _ in WHITEPAPER_FIGURE_GROUPS]
    patent_ids = [patent['patent_id'] for patent in WHITEPAPER_PATENTS]
    memberships = {patent_id: name for name, ids in WHITEPAPER_FIGURE_GROUPS for patent_id in ids}
    values = [[int(memberships[patent_id] == group) for group in groups] for patent_id in patent_ids]
    fig = go.Figure(go.Heatmap(
        x=groups, y=patent_ids, z=values, zmin=0, zmax=1,
        colorscale=[[0, '#ffffff'], [1, '#246a73']], showscale=False,
        xgap=3, ygap=3,
        text=[['●' if value else '' for value in row] for row in values],
        texttemplate='%{text}', textfont=dict(color='white', size=16),
        customdata=[['Zugeordnet' if value else 'Nicht zugeordnet' for value in row] for row in values],
        hovertemplate='%{y}<br>%{x}<br>%{customdata}<extra></extra>',
        hoverongaps=False,
    ))
    fig.update_layout(height=460, margin=dict(l=20, r=20, t=20, b=90),
                      xaxis=dict(side='bottom', tickmode='array', tickvals=groups,
                                 ticktext=['Erkennen und<br>anhalten', 'Risiko<br>bewerten',
                                           'Planung und<br>Architektur', 'Überwachung und<br>Information'],
                                 fixedrange=True),
                      yaxis=dict(autorange='reversed', fixedrange=True),
                      paper_bgcolor='white', plot_bgcolor='#e4ebeb')
    return fig

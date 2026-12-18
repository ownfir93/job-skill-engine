"""Generic ATS signal normalization and evidence-based ranking."""
from dataclasses import asdict, dataclass
from html import unescape
import json
import re
from urllib.parse import quote
from urllib.request import Request, urlopen

@dataclass(frozen=True)
class Signal:
    id: str
    company: str
    title: str
    location: str
    evidence: str
    url: str
    source: str

def strip_html(value):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", value or ""))).strip()

def normalize(source, slug, company, data):
    rows = data if source == 'lever' else data['jobs']
    if not isinstance(rows, list):
        raise ValueError('Expected job list')
    for row in rows:
        if source == 'greenhouse':
            title, location, description, url = row['title'], (row.get('location') or {}).get('name',''), row.get('content',''), row.get('absolute_url','')
        elif source == 'lever':
            title, location, description, url = row['text'], (row.get('categories') or {}).get('location',''), row.get('description',''), row.get('hostedUrl','')
        elif source == 'ashby':
            title, location, description, url = row['title'], row.get('location',''), row.get('descriptionPlain') or row.get('descriptionHtml',''), row.get('jobUrl','')
            if row.get('isRemote') and 'remote' not in location.lower():
                location = f'{location} (Remote)' if location else 'Remote'
        else:
            raise ValueError('Unknown ATS')
        yield Signal(f'{source}:{slug}:{row["id"]}', company, title, location, strip_html(description), url, source)

ENDPOINTS = {
    'greenhouse': 'https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true',
    'lever': 'https://api.lever.co/v0/postings/{}?mode=json',
    'ashby': 'https://api.ashbyhq.com/posting-api/job-board/{}',
}
def fetch(source, slug, company):
    """Explicit opt-in to a public ATS GET; no credentials or personal profiles."""
    if source not in ENDPOINTS or not re.fullmatch(r'[a-zA-Z0-9_-]+', slug):
        raise ValueError('Unsupported provider or invalid board slug')
    req = Request(ENDPOINTS[source].format(quote(slug)), headers={'User-Agent':'JobSignalEngine/0.1','Accept':'application/json'})
    with urlopen(req, timeout=15) as response:
        return list(normalize(source, slug, company, json.load(response)))

def rank(signals, policy):
    """Score explicitly observable keyword matches. Stable ID dedup and provenance."""
    unique = {signal.id: signal for signal in signals}
    result = []
    for signal in unique.values():
        text = f'{signal.title} {signal.evidence}'.casefold()
        matches = [term for term in policy if term.casefold() in text]
        score = sum(policy[term] for term in matches)
        result.append({**asdict(signal), 'score':score, 'matched_signals':matches})
    return sorted(result,key=lambda row:(-row['score'],row['id']))

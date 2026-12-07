"""Opt-in Anthropic API synthesis with source-passage validation."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ollama_summary import SYSTEM_PROMPT, prepare_summary, validate_summary


CLAUDE_URL = 'https://api.anthropic.com/v1/messages'
DEFAULT_CLAUDE_MODEL = 'claude-sonnet-4-6'


class _NoRedirect(HTTPRedirectHandler):
    """Never forward API credentials to an unexpected redirect destination."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, 'Redirect refused', headers, fp)


def generate_claude_summary(records, model, api_key):
    """Send only selected source text to Anthropic and validate passage IDs."""
    if not api_key or not api_key.strip():
        raise ValueError('Bitte einen Anthropic-API-Schlüssel angeben.')
    if not model or not model.strip():
        raise ValueError('Bitte eine Claude-Modell-ID angeben.')
    prompt, schema, passages = prepare_summary(records)
    # Anthropic structured output requires closed objects and does not support maxItems.
    schema['additionalProperties'] = False
    paragraphs = schema['properties']['paragraphs']
    paragraphs.pop('maxItems', None)
    paragraphs['items']['additionalProperties'] = False
    payload = {
        'model': model.strip(), 'max_tokens': 2048, 'system': SYSTEM_PROMPT,
        'messages': [{'role': 'user', 'content': prompt}],
        'output_config': {'format': {'type': 'json_schema', 'schema': schema}},
    }
    request = Request(
        CLAUDE_URL, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
        headers={
            'content-type': 'application/json',
            'x-api-key': api_key.strip(),
            'anthropic-version': '2023-06-01',
        },
    )
    try:
        with build_opener(_NoRedirect()).open(request, timeout=180) as response:
            body = json.loads(response.read().decode('utf-8'))
    except HTTPError as exc:
        raise ValueError(
            f'Claude-API-Anfrage fehlgeschlagen (HTTP {exc.code}). '
            'API-Schlüssel, Modellzugriff und Guthaben prüfen.'
        ) from None
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError('Claude-API-Anfrage fehlgeschlagen. Verbindung und API-Zugang prüfen.') from None
    if not isinstance(body, dict) or not isinstance(body.get('content'), list):
        raise ValueError('Claude hat keine gültige Antwort zurückgegeben.')
    if body.get('stop_reason') == 'max_tokens':
        raise ValueError('Claude hat die Antwort abgeschnitten. Bitte weniger Patente auswählen.')
    blocks = [block.get('text') for block in body['content']
              if isinstance(block, dict) and block.get('type') == 'text']
    if len(blocks) != 1 or not isinstance(blocks[0], str):
        raise ValueError('Claude hat keine gültige Textantwort zurückgegeben.')
    return validate_summary(blocks[0], passages, model.strip(), 'Claude')

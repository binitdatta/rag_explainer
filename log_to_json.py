import json
import re
from datetime import datetime

raw_logs = """2026-05-31 08:00:20  DEBUG     rag_explainer.chat                   [chat.py:95]  CHAT | PROMPT BUILT | user=admin.rag prompt_chars=14821 context_chunks=5
2026-05-31 08:00:20  INFO      rag_explainer.chat                   [chat.py:111]  CHAT | LLM CALL START | user=admin.rag model=claude-sonnet-4-5 max_tokens=1024 question='Based only on the uploaded football document, explain football to someone who has never watched it b'
2026-05-31 08:00:20  DEBUG     anthropic._base_client               [_base_client.py:498]  Request options: {'method': 'post', 'url': '/v1/messages', 'headers': {'X-Stainless-Helper-Method': 'stream', 'X-Stainless-Stream-Helper': 'messages'}, 'files': None, 'idempotency_key': 'stainless-python-retry-41ba1f14-de72-40c5-803d-e828b5c7b894', 'content': None, 'json_data': {'max_tokens': 1024, 'model': 'claude-sonnet-4-5', 'stream': True}}
2026-05-31 08:00:20  DEBUG     anthropic._base_client               [_base_client.py:1074]  Sending HTTP Request: POST https://api.anthropic.com/v1/messages
2026-05-31 08:00:27  DEBUG     anthropic._base_client               [_base_client.py:1116]  HTTP Response: POST https://api.anthropic.com/v1/messages "200 OK"
2026-05-31 08:00:27  DEBUG     anthropic._base_client               [_base_client.py:1124]  request_id: req_011CbagtssVCesKgKeszpDCs
2026-05-31 08:00:35  INFO      rag_explainer.chat                   [chat.py:133]  CHAT | LLM CALL DONE | user=admin.rag model=claude-sonnet-4-5 answer_words=244 answer_chars=1463 llm_ms=14790 total_ms=15048
2026-05-31 08:00:35  DEBUG     rag_explainer.chat                   [chat.py:136]  CHAT | LLM ANSWER PREVIEW | user=admin.rag answer_start="Based on the document, here's an explanation of football for someone new to the sport:"
"""

LOG_PATTERN = re.compile(
    r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})'
    r'\s+(?P<level>\w+)'
    r'\s+(?P<logger>[\w._-]+)'
    r'\s+\[(?P<source_file>[^\]]+)\]'
    r'\s+(?P<message>.+)$'
)

KV_PATTERN = re.compile(r'(\w+)=(?:\'([^\']*)\'|"([^"]*)"|([\w.,@:/\-]+))')


def parse_kv(text):
    """Extract key=value pairs from a message string."""
    result = {}
    for match in KV_PATTERN.finditer(text):
        key = match.group(1)
        value = match.group(2) or match.group(3) or match.group(4)
        # Coerce numeric strings
        if value and value.isdigit():
            value = int(value)
        result[key] = value
    return result


def parse_event_type(message):
    """Extract the COMPONENT | EVENT_TYPE prefix if present."""
    parts = message.split("|")
    if len(parts) >= 2:
        return {
            "component": parts[0].strip(),
            "event":     parts[1].strip(),
        }
    return {"component": None, "event": None}


def parse_log_line(line):
    line = line.strip()
    if not line:
        return None
    match = LOG_PATTERN.match(line)
    if not match:
        return None

    d        = match.groupdict()
    message  = d["message"]
    evt      = parse_event_type(message)
    kv       = parse_kv(message)

    # Split source file and line number
    src = d["source_file"]
    if ":" in src:
        file_name, line_no = src.rsplit(":", 1)
        line_no = int(line_no) if line_no.isdigit() else line_no
    else:
        file_name, line_no = src, None

    return {
        "timestamp":   d["timestamp"],
        "level":       d["level"],
        "logger":      d["logger"],
        "source_file": file_name,
        "source_line": line_no,
        "component":   evt["component"],
        "event_type":  evt["event"],
        "message":     message,
        "fields":      kv if kv else None,
    }


entries = []
for line in raw_logs.strip().splitlines():
    parsed = parse_log_line(line)
    if parsed:
        entries.append(parsed)

output = {
    "log_session": {
        "generated_at":  datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source":        "rag_explainer application log",
        "total_entries": len(entries),
        "entries":       entries,
    }
}

print(json.dumps(output, indent=2, ensure_ascii=False))
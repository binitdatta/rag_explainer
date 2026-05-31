``` 
(.venv) Binits-MacBook-Pro:rag_explainer binitdatta$ python log_to_json.py
/Users/binitdatta/Development/rag_explainer/log_to_json.py:92: DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal in a future version. Use timezone-aware objects to represent datetimes in UTC: datetime.datetime.now(datetime.UTC).
  "generated_at":  datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
{
  "log_session": {
    "generated_at": "2026-05-31T13:15:32Z",
    "source": "rag_explainer application log",
    "total_entries": 8,
    "entries": [
      {
        "timestamp": "2026-05-31 08:00:20",
        "level": "DEBUG",
        "logger": "rag_explainer.chat",
        "source_file": "chat.py",
        "source_line": 95,
        "component": "CHAT",
        "event_type": "PROMPT BUILT",
        "message": "CHAT | PROMPT BUILT | user=admin.rag prompt_chars=14821 context_chunks=5",
        "fields": {
          "user": "admin.rag",
          "prompt_chars": 14821,
          "context_chunks": 5
        }
      },
      {
        "timestamp": "2026-05-31 08:00:20",
        "level": "INFO",
        "logger": "rag_explainer.chat",
        "source_file": "chat.py",
        "source_line": 111,
        "component": "CHAT",
        "event_type": "LLM CALL START",
        "message": "CHAT | LLM CALL START | user=admin.rag model=claude-sonnet-4-5 max_tokens=1024 question='Based only on the uploaded football document, explain football to someone who has never watched it b'",
        "fields": {
          "user": "admin.rag",
          "model": "claude-sonnet-4-5",
          "max_tokens": 1024,
          "question": "Based only on the uploaded football document, explain football to someone who has never watched it b"
        }
      },
      {
        "timestamp": "2026-05-31 08:00:20",
        "level": "DEBUG",
        "logger": "anthropic._base_client",
        "source_file": "_base_client.py",
        "source_line": 498,
        "component": null,
        "event_type": null,
        "message": "Request options: {'method': 'post', 'url': '/v1/messages', 'headers': {'X-Stainless-Helper-Method': 'stream', 'X-Stainless-Stream-Helper': 'messages'}, 'files': None, 'idempotency_key': 'stainless-python-retry-41ba1f14-de72-40c5-803d-e828b5c7b894', 'content': None, 'json_data': {'max_tokens': 1024, 'model': 'claude-sonnet-4-5', 'stream': True}}",
        "fields": null
      },
      {
        "timestamp": "2026-05-31 08:00:20",
        "level": "DEBUG",
        "logger": "anthropic._base_client",
        "source_file": "_base_client.py",
        "source_line": 1074,
        "component": null,
        "event_type": null,
        "message": "Sending HTTP Request: POST https://api.anthropic.com/v1/messages",
        "fields": null
      },
      {
        "timestamp": "2026-05-31 08:00:27",
        "level": "DEBUG",
        "logger": "anthropic._base_client",
        "source_file": "_base_client.py",
        "source_line": 1116,
        "component": null,
        "event_type": null,
        "message": "HTTP Response: POST https://api.anthropic.com/v1/messages \"200 OK\"",
        "fields": null
      },
      {
        "timestamp": "2026-05-31 08:00:27",
        "level": "DEBUG",
        "logger": "anthropic._base_client",
        "source_file": "_base_client.py",
        "source_line": 1124,
        "component": null,
        "event_type": null,
        "message": "request_id: req_011CbagtssVCesKgKeszpDCs",
        "fields": null
      },
      {
        "timestamp": "2026-05-31 08:00:35",
        "level": "INFO",
        "logger": "rag_explainer.chat",
        "source_file": "chat.py",
        "source_line": 133,
        "component": "CHAT",
        "event_type": "LLM CALL DONE",
        "message": "CHAT | LLM CALL DONE | user=admin.rag model=claude-sonnet-4-5 answer_words=244 answer_chars=1463 llm_ms=14790 total_ms=15048",
        "fields": {
          "user": "admin.rag",
          "model": "claude-sonnet-4-5",
          "answer_words": 244,
          "answer_chars": 1463,
          "llm_ms": 14790,
          "total_ms": 15048
        }
      },
      {
        "timestamp": "2026-05-31 08:00:35",
        "level": "DEBUG",
        "logger": "rag_explainer.chat",
        "source_file": "chat.py",
        "source_line": 136,
        "component": "CHAT",
        "event_type": "LLM ANSWER PREVIEW",
        "message": "CHAT | LLM ANSWER PREVIEW | user=admin.rag answer_start=\"Based on the document, here's an explanation of football for someone new to the sport:\"",
        "fields": {
          "user": "admin.rag",
          "answer_start": "Based on the document, here's an explanation of football for someone new to the sport:"
        }
      }
    ]
  }
}
(.venv) Binits-MacBook-Pro:rag_explainer binitdatta$ 
```
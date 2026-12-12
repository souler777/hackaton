"""GigaChat provider: OAuth token is fetched once and reused; failures fall back to the mock."""

import asyncio
import json

import httpx

from app.core.config import get_settings
from app.services import ai


def _provider(monkeypatch, handler):
    monkeypatch.setenv("GIGACHAT_AUTH_KEY", "dGVzdDp0ZXN0")
    get_settings.cache_clear()
    try:
        g = ai.GigaChatAi()
    finally:
        get_settings.cache_clear()
    g.gc = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return g


def test_token_reused_and_json_parsed(monkeypatch):
    calls = {"oauth": 0, "chat": 0}

    def handler(request: httpx.Request):
        if request.url.path.endswith("/oauth"):
            calls["oauth"] += 1
            assert request.headers["Authorization"].startswith("Basic ") and request.headers["RqUID"]
            assert b"scope=GIGACHAT_API_PERS" in request.content
            return httpx.Response(200, json={"access_token": "tok", "expires_at": 4102444800000})
        calls["chat"] += 1
        assert request.headers["Authorization"] == "Bearer tok"
        body = json.loads(request.content)
        assert body["model"] == "GigaChat"
        return httpx.Response(200, json={"choices": [{"message": {"content": 'Вот: {"text": "простыми словами"}'}}]})

    g = _provider(monkeypatch, handler)
    assert asyncio.run(g.translate("latency 200ms", "tech_to_business")) == "простыми словами"
    asyncio.run(g.translate("ещё", "tech_to_business"))
    assert calls == {"oauth": 1, "chat": 2}


def test_failure_falls_back_to_mock(monkeypatch):
    def handler(request: httpx.Request):
        return httpx.Response(400, json={"code": 4, "message": "Can't decode 'Authorization' header"})

    g = _provider(monkeypatch, handler)
    g.has_infron = False
    out = asyncio.run(g.translate("latency 200 ms", "tech_to_business"))
    assert "время ответа системы" in out  # mock glossary answer


def test_code_report_normalizes_lists_and_numbering(monkeypatch):
    answer = {"businessSummary": ["Проект понятный", "Нужны тесты."], "recommendations": ["1. Добавить тесты", "2) Настроить CI", "- Docker"]}

    def handler(request: httpx.Request):
        if request.url.path.endswith("/oauth"):
            return httpx.Response(200, json={"access_token": "tok", "expires_at": 4102444800000})
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(answer, ensure_ascii=False)}}]})

    g = _provider(monkeypatch, handler)
    brief = {"scores": {"level": "junior", "overall": 40, "dimensions": [{"title": "Тесты", "score": 10}]}, "topFindings": [], "readiness": []}
    out = asyncio.run(g.code_report(brief))
    assert out["businessSummary"] == "Проект понятный. Нужны тесты."
    assert out["recommendations"] == ["Добавить тесты", "Настроить CI", "Docker"]


def test_code_report_list_inside_string(monkeypatch):
    answer = {"businessSummary": '["Готов к пилоту", "Нужны тесты."]', "recommendations": ["Тесты"]}

    def handler(request: httpx.Request):
        if request.url.path.endswith("/oauth"):
            return httpx.Response(200, json={"access_token": "tok", "expires_at": 4102444800000})
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(answer, ensure_ascii=False)}}]})

    g = _provider(monkeypatch, handler)
    brief = {"scores": {"level": "junior", "overall": 40, "dimensions": [{"title": "Тесты", "score": 10}]}, "topFindings": [], "readiness": []}
    assert asyncio.run(g.code_report(brief))["businessSummary"] == "Готов к пилоту. Нужны тесты."

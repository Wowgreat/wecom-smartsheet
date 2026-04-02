import io
import json

from wecom_smartsheet.client import WeComSmartSheetClient


class DummyResponse:
    def __init__(self, payload):
        self._payload = payload

    def read(self):
        return json.dumps(self._payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class RecordingOpener:
    def __init__(self, response_payload):
        self.response_payload = response_payload
        self.requests = []

    def open(self, request, timeout=None):
        self.requests.append((request, timeout))
        return DummyResponse(self.response_payload)


def test_http_get_json_uses_custom_url_opener():
    opener = RecordingOpener({"errcode": 0, "access_token": "tok"})
    client = WeComSmartSheetClient("ww1", "sec1", url_opener=opener)

    data = client._http_get_json("https://example.com/token", 12)

    assert data["access_token"] == "tok"
    request, timeout = opener.requests[0]
    assert request.full_url == "https://example.com/token"
    assert request.get_method() == "GET"
    assert timeout == 12


def test_http_post_json_uses_custom_url_opener():
    opener = RecordingOpener({"errcode": 0, "records": []})
    client = WeComSmartSheetClient("ww1", "sec1", url_opener=opener)

    data = client._http_post_json("https://example.com/api", {"x": 1}, 8)

    assert data["errcode"] == 0
    request, timeout = opener.requests[0]
    assert request.full_url == "https://example.com/api"
    assert request.get_method() == "POST"
    assert request.headers["Content-type"] == "application/json"
    assert timeout == 8
    assert json.loads(request.data.decode("utf-8")) == {"x": 1}


def test_client_builds_proxy_opener(monkeypatch):
    captured = {}

    def fake_build_opener(*handlers):
        captured["handlers"] = handlers
        return object()

    monkeypatch.setattr("urllib.request.build_opener", fake_build_opener)

    client = WeComSmartSheetClient(
        "ww1",
        "sec1",
        proxy="http://proxy.example.com:8080",
    )

    assert client.proxy == "http://proxy.example.com:8080"
    assert len(captured["handlers"]) == 1
    proxies = captured["handlers"][0].proxies
    assert proxies["http"] == "http://proxy.example.com:8080"
    assert proxies["https"] == "http://proxy.example.com:8080"

from wecom_smartsheet.client import WeComSmartSheetClient


def test_client_init_sets_basic_fields():
    client = WeComSmartSheetClient(corpid="ww1", corpsecret="sec1", timeout=30)
    assert client.corpid == "ww1"
    assert client.corpsecret == "sec1"
    assert client.timeout == 30
    assert client._access_token is None


def test_client_init_accepts_proxy():
    client = WeComSmartSheetClient(
        corpid="ww1",
        corpsecret="sec1",
        proxy="http://proxy.example.com:8080",
    )
    assert client.proxy == "http://proxy.example.com:8080"


def test_client_init_accepts_custom_url_opener():
    opener = object()
    client = WeComSmartSheetClient(
        corpid="ww1",
        corpsecret="sec1",
        url_opener=opener,
    )
    assert client.proxy is None
    assert client._url_opener is opener


def test_invalid_timeout_raises_value_error():
    try:
        WeComSmartSheetClient(corpid="ww1", corpsecret="sec1", timeout=0)
        assert False, "expected ValueError"
    except ValueError:
        assert True


def test_empty_proxy_raises_value_error():
    try:
        WeComSmartSheetClient(corpid="ww1", corpsecret="sec1", proxy="")
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "proxy" in str(exc).lower()

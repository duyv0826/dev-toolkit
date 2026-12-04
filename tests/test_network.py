import io
import json
from unittest.mock import MagicMock, patch
import urllib.error

from dev_toolkit import APITester, build_url, http_get, is_valid_url


def test_url_helpers():
    assert build_url("https://api.example.com/search", {"q": "python", "page": 1}) == (
        "https://api.example.com/search?q=python&page=1"
    )
    assert build_url("https://api.example.com/search?v=2", {"q": "a"}) == (
        "https://api.example.com/search?v=2&q=a"
    )
    assert build_url("https://api.example.com") == "https://api.example.com"

    assert is_valid_url("https://example.com") is True
    assert is_valid_url("http://localhost:8080/health") is True
    assert is_valid_url("not-a-url") is False


def test_http_get_and_api_tester():
    mock_resp = MagicMock()
    mock_resp.status = 200
    mock_resp.read.return_value = json.dumps({"ok": True}).encode("utf-8")
    mock_resp.__enter__.return_value = mock_resp
    mock_resp.__exit__.return_value = False

    with patch("urllib.request.urlopen", return_value=mock_resp):
        res = http_get("https://example.com/api")
        assert res["status"] == 200
        assert res["error"] is None
        assert '"ok": true' in res["data"]

        tester = APITester("https://example.com")
        get_res = tester.get("/items", {"limit": 5})
        post_res = tester.post("/items", {"name": "demo"})
        assert get_res["success"] is True
        assert post_res["success"] is True

        summary = tester.get_summary()
        assert summary == {
            "total_requests": 2,
            "successful": 2,
            "failed": 0,
            "success_rate": "100.0%",
        }


def test_http_error_handling():
    err = urllib.error.HTTPError(
        url="https://example.com/missing",
        code=404,
        msg="Not Found",
        hdrs=None,
        fp=io.BytesIO(b""),
    )
    with patch("urllib.request.urlopen", side_effect=err):
        res = http_get("https://example.com/missing")
        assert res["status"] == 404
        assert res["data"] is None
        assert res["error"] is not None

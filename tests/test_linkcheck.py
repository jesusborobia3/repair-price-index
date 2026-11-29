import sys, urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_links


class _Resp:
    status = 200
    def __enter__(self): return self
    def __exit__(self, *a): return False


def _fake(head_code):
    calls = []
    def urlopen(req, timeout=30):
        calls.append(req.get_method())
        if req.get_method() == "HEAD":
            raise urllib.error.HTTPError(req.full_url, head_code, "x", {}, None)
        return _Resp()
    return urlopen, calls


def test_head_401_falls_back_to_get():
    urlopen, calls = _fake(401)
    with mock.patch("urllib.request.urlopen", urlopen):
        assert check_links.status_of("https://example.org/") == 200
    assert calls == ["HEAD", "GET"]


def test_head_404_is_final():
    urlopen, calls = _fake(404)
    with mock.patch("urllib.request.urlopen", urlopen):
        assert check_links.status_of("https://example.org/") == 404
    assert calls == ["HEAD"]

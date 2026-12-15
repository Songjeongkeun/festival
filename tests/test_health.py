def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_version(client, monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")
    r = client.get("/version")
    assert r.status_code == 200
    assert r.json() == {"sha": "abc123"}


def test_root_serves_html_with_favicon(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert 'rel="icon"' in r.text
    assert "data:," in r.text


def test_unknown_api_is_404(client):
    assert client.get("/api/nothing").status_code == 404

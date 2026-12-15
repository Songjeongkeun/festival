def test_AC_002_04_empty_events_returns_empty_list(client):
    response = client.get("/api/events")
    assert response.status_code == 200
    body = response.json()
    assert body == {"events": []}
    assert isinstance(body["events"], list)
    assert len(body["events"]) == 0

def test_AC_002_04_list_events_returns_empty_when_no_events(client):
    response = client.get("/api/events")
    assert response.status_code == 200
    data = response.json()
    assert data == {"events": []}
    assert len(data["events"]) == 0

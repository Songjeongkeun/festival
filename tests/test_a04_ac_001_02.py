def test_AC_001_02_create_event_rejects_out_of_range_capacity(client, create_event):
    for bad_capacity in (0, -1, 101, 200):
        res = create_event(capacity=bad_capacity)
        assert res.status_code == 422
        body = res.json()
        assert body["field_errors"]["capacity"] == "정원은 1명부터 100명까지 입력해 주세요"

    assert client.get("/api/events").json()["events"] == []

    res_min = create_event(name="최소 정원 행사", capacity=1)
    assert res_min.status_code == 201
    res_max = create_event(name="최대 정원 행사", capacity=100)
    assert res_max.status_code == 201

    events = client.get("/api/events").json()["events"]
    assert [e["capacity"] for e in events] == [1, 100]

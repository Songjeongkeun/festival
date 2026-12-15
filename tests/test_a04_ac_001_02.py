def test_AC_001_02_reject_capacity_out_of_range(client, create_event):
    for invalid_capacity in (0, -1, -100, 101, 500):
        res = create_event(capacity=invalid_capacity)
        assert res.status_code == 422
        body = res.json()
        assert body["field_errors"]["capacity"] == "정원은 1명부터 100명까지 입력해 주세요"

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    assert list_res.json()["events"] == []

    min_res = create_event(name="최소 정원 행사", capacity=1)
    max_res = create_event(name="최대 정원 행사", capacity=100)
    assert min_res.status_code == 201
    assert max_res.status_code == 201

    events = client.get("/api/events").json()["events"]
    assert [e["capacity"] for e in events] == [1, 100]

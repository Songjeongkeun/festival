def test_AC_003_01_register_confirmed_when_under_capacity(client, create_event, register):
    event_res = create_event(name="독서 모임", capacity=2)
    assert event_res.status_code == 201
    event_id = event_res.json()["id"]

    first_res = register(event_id, "김하나", "1234")
    assert first_res.status_code == 201
    first_body = first_res.json()
    assert first_body["name"] == "김하나"
    assert first_body["status"] == "confirmed"
    assert first_body["waitlist_position"] is None
    assert first_body["message"] == "참가 확정으로 신청되었습니다"

    second_res = register(event_id, "이두리", "5678")
    assert second_res.status_code == 201
    second_body = second_res.json()
    assert second_body["name"] == "이두리"
    assert second_body["status"] == "confirmed"
    assert second_body["waitlist_position"] is None
    assert second_body["message"] == "참가 확정으로 신청되었습니다"

    detail_res = client.get(f"/api/events/{event_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["confirmed_count"] == 2
    assert detail["waitlist_count"] == 0
    assert detail["remaining_seats"] == 0
    assert detail["confirmed"] == [
        {"id": first_body["id"], "name": "김하나", "order": 1},
        {"id": second_body["id"], "name": "이두리", "order": 2},
    ]
    assert detail["waitlist"] == []

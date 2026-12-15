def test_AC_003_02_register_waitlisted_with_position_when_full(client, create_event, register):
    event_resp = create_event(capacity=2)
    assert event_resp.status_code == 201
    event_id = event_resp.json()["id"]

    first = register(event_id, "김하나", "1111")
    second = register(event_id, "이두리", "2222")
    assert first.status_code == 201
    assert first.json()["status"] == "confirmed"
    assert first.json()["waitlist_position"] is None
    assert second.status_code == 201
    assert second.json()["status"] == "confirmed"
    assert second.json()["waitlist_position"] is None

    third = register(event_id, "박서연", "3333")
    assert third.status_code == 201
    third_body = third.json()
    assert third_body["name"] == "박서연"
    assert third_body["status"] == "waitlisted"
    assert third_body["waitlist_position"] == 1
    assert third_body["message"] == "자리가 다 차서 대기 1번으로 신청되었습니다"

    fourth = register(event_id, "송하늘", "4444")
    assert fourth.status_code == 201
    fourth_body = fourth.json()
    assert fourth_body["name"] == "송하늘"
    assert fourth_body["status"] == "waitlisted"
    assert fourth_body["waitlist_position"] == 2
    assert fourth_body["message"] == "자리가 다 차서 대기 2번으로 신청되었습니다"

    detail_resp = client.get(f"/api/events/{event_id}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["confirmed_count"] == 2
    assert detail["waitlist_count"] == 2
    assert detail["remaining_seats"] == 0
    assert [item["name"] for item in detail["confirmed"]] == ["김하나", "이두리"]
    assert [(item["name"], item["position"]) for item in detail["waitlist"]] == [
        ("박서연", 1),
        ("송하늘", 2),
    ]

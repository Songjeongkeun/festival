def test_AC_004_03_cancel_confirmed_promotes_first_waitlisted_and_shifts_others(
    client, create_event, register, cancel
):
    event_res = create_event(capacity=2)
    assert event_res.status_code == 201
    event_id = event_res.json()["id"]

    confirmed_1 = register(event_id, "김철수", "1111")
    confirmed_2 = register(event_id, "이영희", "2222")
    wait_1 = register(event_id, "박민수", "3333")
    wait_2 = register(event_id, "정수진", "4444")
    wait_3 = register(event_id, "최현우", "5555")

    assert confirmed_1.status_code == 201 and confirmed_1.json()["status"] == "confirmed"
    assert confirmed_2.status_code == 201 and confirmed_2.json()["status"] == "confirmed"
    assert wait_1.status_code == 201 and wait_1.json()["waitlist_position"] == 1
    assert wait_2.status_code == 201 and wait_2.json()["waitlist_position"] == 2
    assert wait_3.status_code == 201 and wait_3.json()["waitlist_position"] == 3

    c1_id = confirmed_1.json()["id"]
    c2_id = confirmed_2.json()["id"]
    w1_id = wait_1.json()["id"]
    w2_id = wait_2.json()["id"]
    w3_id = wait_3.json()["id"]

    cancel_res = cancel(event_id, c1_id, "1111")
    assert cancel_res.status_code == 200
    cancel_body = cancel_res.json()
    assert cancel_body["cancelled_id"] == c1_id
    assert cancel_body["cancelled_status"] == "confirmed"
    assert cancel_body["promoted"] == {"id": w1_id, "name": "박민수"}

    detail_res = client.get(f"/api/events/{event_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()

    assert detail["confirmed_count"] == 2
    assert detail["waitlist_count"] == 2
    assert detail["remaining_seats"] == 0
    assert detail["confirmed"] == [
        {"id": c2_id, "name": "이영희", "order": 1},
        {"id": w1_id, "name": "박민수", "order": 2},
    ]
    assert detail["waitlist"] == [
        {"id": w2_id, "name": "정수진", "position": 1},
        {"id": w3_id, "name": "최현우", "position": 2},
    ]

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    event_summary = next(e for e in list_res.json()["events"] if e["id"] == event_id)
    assert event_summary["confirmed_count"] == 2
    assert event_summary["waitlist_count"] == 2

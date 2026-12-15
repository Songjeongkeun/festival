def test_AC_004_04_cancel_waitlisted_keeps_confirmed_and_shifts_waitlist(
    client, create_event, register, cancel
):
    event_res = create_event(capacity=2)
    assert event_res.status_code == 201
    event_id = event_res.json()["id"]

    c1 = register(event_id, "김하나", "1111").json()
    c2 = register(event_id, "이두리", "2222").json()
    w1 = register(event_id, "박세모", "3333").json()
    w2 = register(event_id, "최네모", "4444").json()
    w3 = register(event_id, "정별", "5555").json()

    assert c1["status"] == "confirmed"
    assert c2["status"] == "confirmed"
    assert (w1["status"], w1["waitlist_position"]) == ("waitlisted", 1)
    assert (w2["status"], w2["waitlist_position"]) == ("waitlisted", 2)
    assert (w3["status"], w3["waitlist_position"]) == ("waitlisted", 3)

    cancel_res = cancel(event_id, w2["id"], "4444")
    assert cancel_res.status_code == 200
    cancel_body = cancel_res.json()
    assert cancel_body["cancelled_id"] == w2["id"]
    assert cancel_body["cancelled_status"] == "waitlisted"
    assert cancel_body["promoted"] is None

    detail_res = client.get(f"/api/events/{event_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()

    assert detail["confirmed_count"] == 2
    assert detail["waitlist_count"] == 2
    assert detail["remaining_seats"] == 0
    assert detail["confirmed"] == [
        {"id": c1["id"], "name": "김하나", "order": 1},
        {"id": c2["id"], "name": "이두리", "order": 2},
    ]
    assert detail["waitlist"] == [
        {"id": w1["id"], "name": "박세모", "position": 1},
        {"id": w3["id"], "name": "정별", "position": 2},
    ]

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    listed = next(ev for ev in list_res.json()["events"] if ev["id"] == event_id)
    assert listed["confirmed_count"] == 2
    assert listed["waitlist_count"] == 2

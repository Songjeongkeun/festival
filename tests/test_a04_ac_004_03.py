def test_AC_004_03_cancel_confirmed_promotes_first_waitlisted_and_shifts_queue(
    client, create_event, register, cancel
):
    eid = create_event(capacity=2).json()["id"]

    c1 = register(eid, "김지우", "1111").json()
    c2 = register(eid, "이도윤", "2222").json()
    w1 = register(eid, "송하늘", "3333").json()
    w2 = register(eid, "정수아", "4444").json()
    w3 = register(eid, "박서연", "5555").json()

    assert c1["status"] == "confirmed"
    assert c2["status"] == "confirmed"
    assert w1["status"] == "waitlisted" and w1["waitlist_position"] == 1
    assert w2["status"] == "waitlisted" and w2["waitlist_position"] == 2
    assert w3["status"] == "waitlisted" and w3["waitlist_position"] == 3

    cancel_res = cancel(eid, c1["id"], "1111")
    assert cancel_res.status_code == 200
    cancel_body = cancel_res.json()
    assert cancel_body["cancelled_id"] == c1["id"]
    assert cancel_body["cancelled_status"] == "confirmed"
    assert cancel_body["promoted"] == {"id": w1["id"], "name": "송하늘"}

    detail_res = client.get(f"/api/events/{eid}")
    assert detail_res.status_code == 200
    detail = detail_res.json()

    assert detail["confirmed_count"] == 2
    assert detail["waitlist_count"] == 2
    assert detail["remaining_seats"] == 0
    assert [(item["id"], item["name"], item["order"]) for item in detail["confirmed"]] == [
        (c2["id"], "이도윤", 1),
        (w1["id"], "송하늘", 2),
    ]
    assert [(item["id"], item["name"], item["position"]) for item in detail["waitlist"]] == [
        (w2["id"], "정수아", 1),
        (w3["id"], "박서연", 2),
    ]

    events = client.get("/api/events").json()["events"]
    target_event = next(ev for ev in events if ev["id"] == eid)
    assert target_event["confirmed_count"] == 2
    assert target_event["waitlist_count"] == 2

def test_AC_004_04_cancel_waitlisted_keeps_confirmed_and_shifts_following(
    client, create_event, register, cancel
):
    eid = create_event(capacity=2).json()["id"]

    reg_c1 = register(eid, "김하나", "1111").json()
    reg_c2 = register(eid, "이두리", "2222").json()
    reg_w1 = register(eid, "박서연", "3333").json()
    reg_w2 = register(eid, "송하늘", "4444").json()
    reg_w3 = register(eid, "정수아", "5555").json()

    assert reg_c1["status"] == "confirmed"
    assert reg_c2["status"] == "confirmed"
    assert reg_w1["status"] == "waitlisted" and reg_w1["waitlist_position"] == 1
    assert reg_w2["status"] == "waitlisted" and reg_w2["waitlist_position"] == 2
    assert reg_w3["status"] == "waitlisted" and reg_w3["waitlist_position"] == 3

    before = client.get(f"/api/events/{eid}").json()
    assert before["confirmed"] == [
        {"id": reg_c1["id"], "name": "김하나", "order": 1},
        {"id": reg_c2["id"], "name": "이두리", "order": 2},
    ]

    res = cancel(eid, reg_w2["id"], "4444")
    assert res.status_code == 200
    body = res.json()
    assert body["cancelled_id"] == reg_w2["id"]
    assert body["cancelled_status"] == "waitlisted"
    assert body["promoted"] is None

    after = client.get(f"/api/events/{eid}").json()
    assert after["confirmed"] == before["confirmed"]
    assert after["confirmed_count"] == 2
    assert after["remaining_seats"] == 0
    assert after["waitlist_count"] == 2
    assert after["waitlist"] == [
        {"id": reg_w1["id"], "name": "박서연", "position": 1},
        {"id": reg_w3["id"], "name": "정수아", "position": 2},
    ]

    res_first = cancel(eid, reg_w1["id"], "3333")
    assert res_first.status_code == 200
    assert res_first.json()["cancelled_status"] == "waitlisted"
    assert res_first.json()["promoted"] is None

    final = client.get(f"/api/events/{eid}").json()
    assert final["confirmed"] == before["confirmed"]
    assert final["waitlist_count"] == 1
    assert final["waitlist"] == [
        {"id": reg_w3["id"], "name": "정수아", "position": 1},
    ]

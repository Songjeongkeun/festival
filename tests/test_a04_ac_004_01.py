def test_AC_004_01_cancel_removes_registration_with_valid_password(
    client, create_event, register, cancel
):
    event_resp = create_event(capacity=3)
    assert event_resp.status_code == 201
    event_id = event_resp.json()["id"]

    reg1 = register(event_id, "김하나", "1234")
    reg2 = register(event_id, "이두리", "5678")
    assert reg1.status_code == 201
    assert reg2.status_code == 201
    reg1_id = reg1.json()["id"]

    before = client.get(f"/api/events/{event_id}").json()
    assert [item["name"] for item in before["confirmed"]] == ["김하나", "이두리"]
    assert before["confirmed_count"] == 2
    assert before["remaining_seats"] == 1

    cancel_resp = cancel(event_id, reg1_id, "1234")
    assert cancel_resp.status_code == 200
    cancel_body = cancel_resp.json()
    assert cancel_body["cancelled_id"] == reg1_id
    assert cancel_body["cancelled_status"] == "confirmed"
    assert cancel_body["promoted"] is None

    after = client.get(f"/api/events/{event_id}").json()
    assert [item["name"] for item in after["confirmed"]] == ["이두리"]
    assert all(item["id"] != reg1_id for item in after["confirmed"])
    assert after["waitlist"] == []
    assert after["confirmed_count"] == 1
    assert after["remaining_seats"] == 2

    assert cancel(event_id, reg1_id, "1234").status_code == 404
    assert register(event_id, "김하나", "4321").status_code == 201

def test_AC_004_01_cancel_removes_registration_with_valid_password(
    client, create_event, register, cancel
):
    event_resp = create_event(capacity=3)
    assert event_resp.status_code == 201
    event_id = event_resp.json()["id"]

    reg1 = register(event_id, "김하나", "1234")
    assert reg1.status_code == 201
    reg1_id = reg1.json()["id"]

    reg2 = register(event_id, "이두리", "5678")
    assert reg2.status_code == 201

    before = client.get(f"/api/events/{event_id}")
    assert before.status_code == 200
    before_data = before.json()
    assert [item["name"] for item in before_data["confirmed"]] == ["김하나", "이두리"]
    assert before_data["confirmed_count"] == 2
    assert before_data["remaining_seats"] == 1

    cancel_resp = cancel(event_id, reg1_id, "1234")
    assert cancel_resp.status_code == 200
    cancel_data = cancel_resp.json()
    assert cancel_data["cancelled_id"] == reg1_id
    assert cancel_data["cancelled_status"] == "confirmed"
    assert cancel_data["promoted"] is None

    after = client.get(f"/api/events/{event_id}")
    assert after.status_code == 200
    after_data = after.json()
    assert [item["name"] for item in after_data["confirmed"]] == ["이두리"]
    assert after_data["waitlist"] == []
    assert after_data["confirmed_count"] == 1
    assert after_data["remaining_seats"] == 2
    assert all(item["id"] != reg1_id for item in after_data["confirmed"])

    retry_cancel = cancel(event_id, reg1_id, "1234")
    assert retry_cancel.status_code == 404

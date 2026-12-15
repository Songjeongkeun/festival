def test_AC_004_02_cancel_keeps_registration_with_wrong_password(
    client, create_event, register, cancel
):
    event_res = create_event(capacity=1)
    assert event_res.status_code == 201
    event_id = event_res.json()["id"]

    confirmed_res = register(event_id, "김하나", "1111")
    assert confirmed_res.status_code == 201
    confirmed_id = confirmed_res.json()["id"]

    waitlisted_res = register(event_id, "이두리", "2222")
    assert waitlisted_res.status_code == 201
    waitlisted_id = waitlisted_res.json()["id"]

    wrong_confirmed = cancel(event_id, confirmed_id, "9999")
    assert wrong_confirmed.status_code == 403
    assert wrong_confirmed.json()["detail"] == "비밀번호가 맞지 않습니다"

    detail = client.get(f"/api/events/{event_id}").json()
    assert detail["confirmed_count"] == 1
    assert detail["waitlist_count"] == 1
    assert detail["remaining_seats"] == 0
    assert [(item["id"], item["name"]) for item in detail["confirmed"]] == [
        (confirmed_id, "김하나")
    ]
    assert [(item["id"], item["name"], item["position"]) for item in detail["waitlist"]] == [
        (waitlisted_id, "이두리", 1)
    ]

    wrong_waitlisted = cancel(event_id, waitlisted_id, "0000")
    assert wrong_waitlisted.status_code == 403
    assert wrong_waitlisted.json()["detail"] == "비밀번호가 맞지 않습니다"

    detail_after = client.get(f"/api/events/{event_id}").json()
    assert detail_after["confirmed_count"] == 1
    assert detail_after["waitlist_count"] == 1
    assert [item["name"] for item in detail_after["confirmed"]] == ["김하나"]
    assert [item["name"] for item in detail_after["waitlist"]] == ["이두리"]

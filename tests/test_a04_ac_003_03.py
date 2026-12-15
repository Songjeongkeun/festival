def test_AC_003_03_reject_duplicate_name_in_same_event(client, create_event, register):
    event_id = create_event(capacity=2).json()["id"]

    first = register(event_id, "김하나", "1234")
    assert first.status_code == 201

    duplicate = register(event_id, "김하나", "5678")
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "이미 신청한 이름입니다"

    duplicate_trimmed = register(event_id, "  김하나  ", "9999")
    assert duplicate_trimmed.status_code == 409
    assert duplicate_trimmed.json()["detail"] == "이미 신청한 이름입니다"

    detail = client.get(f"/api/events/{event_id}").json()
    assert detail["confirmed_count"] == 1
    assert detail["waitlist_count"] == 0
    assert [item["name"] for item in detail["confirmed"]] == ["김하나"]

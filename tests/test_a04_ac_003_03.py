def test_AC_003_03_register_rejects_duplicate_name_same_event(client, create_event, register):
    eid = create_event(capacity=2).json()["id"]

    first = register(eid, "김하나", "1234")
    assert first.status_code == 201

    dup_exact = register(eid, "김하나", "5678")
    assert dup_exact.status_code == 409
    assert dup_exact.json()["detail"] == "이미 신청한 이름입니다"

    dup_trimmed = register(eid, "  김하나 ", "9999")
    assert dup_trimmed.status_code == 409
    assert dup_trimmed.json()["detail"] == "이미 신청한 이름입니다"

    detail = client.get(f"/api/events/{eid}").json()
    assert detail["confirmed_count"] == 1
    assert detail["waitlist_count"] == 0
    assert [item["name"] for item in detail["confirmed"]] == ["김하나"]
    assert detail["waitlist"] == []

    other_eid = create_event(name="다른 행사").json()["id"]
    other_reg = register(other_eid, "김하나", "1234")
    assert other_reg.status_code == 201

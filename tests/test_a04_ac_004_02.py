def test_AC_004_02_cancel_keeps_registration_with_wrong_password(
    client, create_event, register, cancel
):
    event_id = create_event(capacity=1).json()["id"]
    confirmed_reg = register(event_id, "김하나", "1111").json()
    waitlisted_reg = register(event_id, "이두리", "2222").json()

    # 참가 확정자 취소 시 비밀번호 불일치 -> 403 및 신청 유지
    wrong_confirmed_res = cancel(event_id, confirmed_reg["id"], "9999")
    assert wrong_confirmed_res.status_code == 403
    assert wrong_confirmed_res.json()["detail"] == "비밀번호가 맞지 않습니다"

    detail = client.get(f"/api/events/{event_id}").json()
    assert detail["confirmed_count"] == 1
    assert detail["waitlist_count"] == 1
    assert detail["remaining_seats"] == 0
    assert [(x["id"], x["name"]) for x in detail["confirmed"]] == [
        (confirmed_reg["id"], "김하나")
    ]
    assert [(x["id"], x["name"]) for x in detail["waitlist"]] == [
        (waitlisted_reg["id"], "이두리")
    ]

    # 대기자 취소 시 비밀번호 불일치 -> 403 및 대기 명단 유지
    wrong_waitlist_res = cancel(event_id, waitlisted_reg["id"], "0000")
    assert wrong_waitlist_res.status_code == 403
    assert wrong_waitlist_res.json()["detail"] == "비밀번호가 맞지 않습니다"

    detail_after = client.get(f"/api/events/{event_id}").json()
    assert [(x["id"], x["name"]) for x in detail_after["confirmed"]] == [
        (confirmed_reg["id"], "김하나")
    ]
    assert [(x["id"], x["name"]) for x in detail_after["waitlist"]] == [
        (waitlisted_reg["id"], "이두리")
    ]

    # 비밀번호 형식 오류(4자리 숫자 아님) -> 422 및 신청 유지
    invalid_pw_res = cancel(event_id, confirmed_reg["id"], "abcd")
    assert invalid_pw_res.status_code == 422
    assert "password" in invalid_pw_res.json()["field_errors"]
    assert len(client.get(f"/api/events/{event_id}").json()["confirmed"]) == 1

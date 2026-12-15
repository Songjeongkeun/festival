def _detail(client, eid):
    return client.get(f"/api/events/{eid}").json()


def test_AC_004_01_correct_password_removes_registration(client, create_event, register, cancel):
    eid = create_event(capacity=3).json()["id"]
    rid = register(eid, "김하나", "1111").json()["id"]
    r = cancel(eid, rid, "1111")
    assert r.status_code == 200
    assert r.json()["cancelled_id"] == rid
    assert r.json()["promoted"] is None
    d = _detail(client, eid)
    assert d["confirmed"] == [] and d["waitlist"] == []
    # 재취소는 404
    assert cancel(eid, rid, "1111").status_code == 404
    # 같은 이름으로 다시 신청 가능
    assert register(eid, "김하나", "2222").status_code == 201


def test_AC_004_02_wrong_password_keeps_registration(client, create_event, register, cancel):
    eid = create_event(capacity=3).json()["id"]
    rid = register(eid, "김하나", "1111").json()["id"]
    r = cancel(eid, rid, "9999")
    assert r.status_code == 403
    assert r.json()["detail"] == "비밀번호가 맞지 않습니다"
    assert [x["name"] for x in _detail(client, eid)["confirmed"]] == ["김하나"]
    # 형식 오류는 422
    assert cancel(eid, rid, "abc").status_code == 422
    assert len(_detail(client, eid)["confirmed"]) == 1


def test_AC_004_03_confirmed_cancel_promotes_first_waitlisted(
    client, create_event, register, cancel
):
    eid = create_event(capacity=2).json()["id"]
    a = register(eid, "가", "1111").json()["id"]
    register(eid, "나", "2222")
    register(eid, "다", "3333")  # 대기 1
    register(eid, "라", "4444")  # 대기 2
    register(eid, "마", "5555")  # 대기 3
    r = cancel(eid, a, "1111")
    assert r.status_code == 200
    assert r.json()["cancelled_status"] == "confirmed"
    assert r.json()["promoted"]["name"] == "다"
    d = _detail(client, eid)
    assert [x["name"] for x in d["confirmed"]] == ["나", "다"]
    assert [(x["name"], x["position"]) for x in d["waitlist"]] == [("라", 1), ("마", 2)]
    assert d["confirmed_count"] == 2  # 정원 유지


def test_AC_004_04_waitlisted_cancel_keeps_confirmed_list(client, create_event, register, cancel):
    eid = create_event(capacity=1).json()["id"]
    register(eid, "가", "1111")
    register(eid, "나", "2222")  # 대기 1
    c = register(eid, "다", "3333").json()["id"]  # 대기 2
    register(eid, "라", "4444")  # 대기 3
    r = cancel(eid, c, "3333")
    assert r.status_code == 200
    assert r.json()["cancelled_status"] == "waitlisted"
    assert r.json()["promoted"] is None
    d = _detail(client, eid)
    assert [x["name"] for x in d["confirmed"]] == ["가"]
    assert [(x["name"], x["position"]) for x in d["waitlist"]] == [("나", 1), ("라", 2)]


def test_cancel_with_mismatched_event_is_404(client, create_event, register, cancel):
    e1 = create_event().json()["id"]
    e2 = create_event().json()["id"]
    rid = register(e1, "가", "1111").json()["id"]
    assert cancel(e2, rid, "1111").status_code == 404
    assert len(_detail(client, e1)["confirmed"]) == 1

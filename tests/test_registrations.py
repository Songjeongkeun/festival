import sqlite3


def test_AC_003_01_confirmed_when_seats_left(client, create_event, register):
    eid = create_event(capacity=2).json()["id"]
    r = register(eid, "김하나")
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "confirmed"
    assert body["waitlist_position"] is None
    d = client.get(f"/api/events/{eid}").json()
    assert d["confirmed_count"] == 1
    assert d["remaining_seats"] == 1


def test_AC_003_02_waitlisted_when_full_with_position(client, create_event, register):
    eid = create_event(capacity=1).json()["id"]
    assert register(eid, "가").json()["status"] == "confirmed"
    r2 = register(eid, "나")
    assert r2.status_code == 201
    assert r2.json()["status"] == "waitlisted"
    assert r2.json()["waitlist_position"] == 1
    assert r2.json()["message"] == "자리가 다 차서 대기 1번으로 신청되었습니다"
    r3 = register(eid, "다")
    assert r3.json()["waitlist_position"] == 2
    d = client.get(f"/api/events/{eid}").json()
    assert d["confirmed_count"] == 1  # 정원 초과 없음
    assert d["waitlist_count"] == 2


def test_AC_003_03_duplicate_name_rejected(client, create_event, register):
    eid = create_event(capacity=3).json()["id"]
    assert register(eid, "김하나").status_code == 201
    r = register(eid, "  김하나 ")
    assert r.status_code == 409
    assert r.json()["detail"] == "이미 신청한 이름입니다"
    d = client.get(f"/api/events/{eid}").json()
    assert d["confirmed_count"] == 1 and d["waitlist_count"] == 0
    # 다른 행사에는 같은 이름으로 신청 가능
    other = create_event().json()["id"]
    assert register(other, "김하나").status_code == 201


def test_registration_input_validation(client, create_event, register):
    eid = create_event().json()["id"]
    r = register(eid, "   ")
    assert r.status_code == 422 and "name" in r.json()["field_errors"]
    r = register(eid, "가" * 21)
    assert r.status_code == 422 and "name" in r.json()["field_errors"]
    for bad in ("123", "12345", "12a4", ""):
        r = register(eid, "김하나", bad)
        assert r.status_code == 422, bad
        assert "password" in r.json()["field_errors"]
    assert client.get(f"/api/events/{eid}").json()["confirmed_count"] == 0


def test_registration_event_not_found(register):
    r = register(9999, "김하나")
    assert r.status_code == 404
    assert r.json()["detail"] == "행사를 찾을 수 없습니다"


def test_password_is_hashed_and_not_exposed(client, create_event, register, db_path):
    eid = create_event().json()["id"]
    r = register(eid, "김하나", "4821")
    assert "password" not in r.text and "hash" not in r.text
    conn = sqlite3.connect(db_path)
    stored = conn.execute("SELECT password_hash FROM registrations").fetchone()[0]
    conn.close()
    assert stored != "4821" and "4821" not in stored
    assert "password_hash" not in client.get(f"/api/events/{eid}").text

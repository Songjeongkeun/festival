def test_AC_002_03_event_detail_separates_confirmed_and_waitlist_in_order(
    client, create_event, register
):
    create_res = create_event(name="연말 보드게임 모임", capacity=2)
    assert create_res.status_code == 201
    event_id = create_res.json()["id"]

    applicants = ["김지우", "이도윤", "송하늘", "정수아", "박서연"]
    for idx, name in enumerate(applicants):
        reg_res = register(event_id, name, f"123{idx}")
        assert reg_res.status_code == 201

    detail_res = client.get(f"/api/events/{event_id}")
    assert detail_res.status_code == 200
    body = detail_res.json()

    assert body["event"]["id"] == event_id
    assert body["event"]["name"] == "연말 보드게임 모임"
    assert body["event"]["capacity"] == 2
    assert body["confirmed_count"] == 2
    assert body["waitlist_count"] == 3
    assert body["remaining_seats"] == 0

    confirmed = body["confirmed"]
    waitlist = body["waitlist"]

    assert [item["name"] for item in confirmed] == ["김지우", "이도윤"]
    assert [item["order"] for item in confirmed] == [1, 2]

    assert [item["name"] for item in waitlist] == ["송하늘", "정수아", "박서연"]
    assert [item["position"] for item in waitlist] == [1, 2, 3]

    confirmed_ids = {item["id"] for item in confirmed}
    waitlist_ids = {item["id"] for item in waitlist}
    assert confirmed_ids.isdisjoint(waitlist_ids)

    assert "password" not in detail_res.text
    assert "password_hash" not in detail_res.text

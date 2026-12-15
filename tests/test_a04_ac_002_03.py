def test_AC_002_03_get_event_detail_separates_and_orders_lists(client, create_event, register):
    event_resp = create_event(
        name="연말 보드게임 모임",
        location="본관 3층 라운지",
        capacity=2,
        description="함께 즐겨요",
    )
    assert event_resp.status_code == 201
    event_id = event_resp.json()["id"]

    applicants = ["김지우", "이도윤", "송하늘", "정수아", "박서연"]
    created_ids = []
    for idx, name in enumerate(applicants, start=1):
        reg_resp = register(event_id, name, f"{idx}234")
        assert reg_resp.status_code == 201
        created_ids.append(reg_resp.json()["id"])

    detail_resp = client.get(f"/api/events/{event_id}")
    assert detail_resp.status_code == 200
    data = detail_resp.json()

    assert data["event"]["id"] == event_id
    assert data["event"]["name"] == "연말 보드게임 모임"
    assert data["event"]["capacity"] == 2
    assert data["confirmed_count"] == 2
    assert data["waitlist_count"] == 3
    assert data["remaining_seats"] == 0

    assert data["confirmed"] == [
        {"id": created_ids[0], "name": "김지우", "order": 1},
        {"id": created_ids[1], "name": "이도윤", "order": 2},
    ]
    assert data["waitlist"] == [
        {"id": created_ids[2], "name": "송하늘", "position": 1},
        {"id": created_ids[3], "name": "정수아", "position": 2},
        {"id": created_ids[4], "name": "박서연", "position": 3},
    ]

    confirmed_names = {item["name"] for item in data["confirmed"]}
    waitlist_names = {item["name"] for item in data["waitlist"]}
    assert confirmed_names.isdisjoint(waitlist_names)
    assert "password_hash" not in detail_resp.text

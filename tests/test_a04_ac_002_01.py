from tests.conftest import future


def test_AC_002_01_list_events_ordered_by_nearest_date(client, create_event, register):
    d_far = future(20)
    d_near = future(2)
    d_mid = future(10)

    far_id = create_event(
        name="연말 송년회",
        event_date=d_far,
        location="대강당",
        capacity=10,
    ).json()["id"]
    near_id = create_event(
        name="보드게임 모임",
        event_date=d_near,
        location="본관 3층 라운지",
        capacity=2,
    ).json()["id"]
    mid_id = create_event(
        name="리스 만들기",
        event_date=d_mid,
        location="별관 2층 공방",
        capacity=5,
    ).json()["id"]

    assert register(near_id, "김하나", "1111").status_code == 201
    assert register(near_id, "이두리", "2222").status_code == 201
    assert register(near_id, "박세모", "3333").status_code == 201
    assert register(mid_id, "최네모", "4444").status_code == 201

    res = client.get("/api/events")
    assert res.status_code == 200
    events = res.json()["events"]

    assert [e["id"] for e in events] == [near_id, mid_id, far_id]
    assert [e["event_date"] for e in events] == [d_near, d_mid, d_far]

    assert events[0]["name"] == "보드게임 모임"
    assert events[0]["event_date"] == d_near
    assert events[0]["location"] == "본관 3층 라운지"
    assert events[0]["capacity"] == 2
    assert events[0]["confirmed_count"] == 2

    assert events[1]["name"] == "리스 만들기"
    assert events[1]["event_date"] == d_mid
    assert events[1]["location"] == "별관 2층 공방"
    assert events[1]["capacity"] == 5
    assert events[1]["confirmed_count"] == 1

    assert events[2]["name"] == "연말 송년회"
    assert events[2]["event_date"] == d_far
    assert events[2]["location"] == "대강당"
    assert events[2]["capacity"] == 10
    assert events[2]["confirmed_count"] == 0

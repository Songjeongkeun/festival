from tests.conftest import future


def test_AC_002_01_list_events_ordered_by_date_with_confirmed_count(
    client, create_event, register
):
    d_far = future(20)
    d_near = future(2)
    d_mid = future(10)

    far_ev = create_event(
        name="가을 캠핑",
        event_date=d_far,
        location="한강 난지캠핑장",
        capacity=10,
    ).json()
    near_ev = create_event(
        name="보드게임 나이트",
        event_date=d_near,
        location="본관 3층 라운지",
        capacity=2,
    ).json()
    mid_ev = create_event(
        name="도예 원데이 클래스",
        event_date=d_mid,
        location="별관 2층 공방",
        capacity=5,
    ).json()

    assert register(near_ev["id"], "김하나", "1111").status_code == 201
    assert register(near_ev["id"], "이두리", "2222").status_code == 201
    assert register(near_ev["id"], "박세모", "3333").status_code == 201
    assert register(mid_ev["id"], "최네모", "4444").status_code == 201

    resp = client.get("/api/events")
    assert resp.status_code == 200
    events = resp.json()["events"]

    assert [e["id"] for e in events] == [near_ev["id"], mid_ev["id"], far_ev["id"]]

    expected = [
        {
            "name": "보드게임 나이트",
            "event_date": d_near,
            "location": "본관 3층 라운지",
            "capacity": 2,
            "confirmed_count": 2,
        },
        {
            "name": "도예 원데이 클래스",
            "event_date": d_mid,
            "location": "별관 2층 공방",
            "capacity": 5,
            "confirmed_count": 1,
        },
        {
            "name": "가을 캠핑",
            "event_date": d_far,
            "location": "한강 난지캠핑장",
            "capacity": 10,
            "confirmed_count": 0,
        },
    ]

    for item, exp in zip(events, expected):
        for field, value in exp.items():
            assert item[field] == value

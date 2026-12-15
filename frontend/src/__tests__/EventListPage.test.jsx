import React from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';

vi.mock('../api.js', async (importOriginal) => {
  const actual = await importOriginal();
  return { ...actual, listEvents: vi.fn() };
});

import { listEvents } from '../api.js';
import EventListPage from '../pages/EventListPage.jsx';

beforeEach(() => {
  listEvents.mockReset();
});

describe('EventListPage', () => {
  // AC-002-01: 이름, 날짜, 장소, 정원, 참가 확정 인원이 API가 준 순서(날짜 가까운 순)대로 나타난다.
  it('AC-002-01 shows event cards in given order with counts', async () => {
    listEvents.mockResolvedValue({
      events: [
        {
          id: 1,
          name: '연말 보드게임 모임',
          event_date: '2026-12-18',
          location: '본관 3층 라운지',
          capacity: 6,
          confirmed_count: 6,
          waitlist_count: 2,
        },
        {
          id: 2,
          name: '겨울 리스 만들기',
          event_date: '2026-12-22',
          location: '별관 2층 공방',
          capacity: 10,
          confirmed_count: 4,
          waitlist_count: 0,
        },
      ],
    });
    const { container } = render(<EventListPage onSelect={() => {}} onCreate={() => {}} />);
    expect(await screen.findByText('연말 보드게임 모임')).toBeTruthy();
    const names = [...container.querySelectorAll('.event-name')].map((n) => n.textContent);
    expect(names).toEqual(['연말 보드게임 모임', '겨울 리스 만들기']);
    expect(screen.getByText('예정된 행사 2개')).toBeTruthy();
    expect(screen.getByText('참가 확정 6 / 6명')).toBeTruthy();
    expect(screen.getByText('참가 확정 4 / 10명')).toBeTruthy();
    expect(screen.getByText('2026. 12. 18 (금) · 본관 3층 라운지')).toBeTruthy();
    expect(screen.getByText('대기 2명')).toBeTruthy();
    expect(screen.getByText('대기 0명')).toBeTruthy();
    expect(screen.getByText('＋ 행사 등록')).toBeTruthy();
  });

  // AC-002-04: 등록된 행사가 없으면 안내 문구가 나타난다.
  it('AC-002-04 shows empty message', async () => {
    listEvents.mockResolvedValue({ events: [] });
    render(<EventListPage onSelect={() => {}} onCreate={() => {}} />);
    expect(await screen.findByText('예정된 행사가 없습니다')).toBeTruthy();
  });
});

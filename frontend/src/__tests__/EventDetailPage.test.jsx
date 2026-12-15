import React from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';

vi.mock('../api.js', async (importOriginal) => {
  const actual = await importOriginal();
  return {
    ...actual,
    getEvent: vi.fn(),
    registerForEvent: vi.fn(),
    cancelRegistration: vi.fn(),
  };
});

import { getEvent, registerForEvent, cancelRegistration } from '../api.js';
import EventDetailPage from '../pages/EventDetailPage.jsx';

const apiError = (status, message = '오류') =>
  Object.assign(new Error(message), { status, fieldErrors: {} });

const baseDetail = () => ({
  event: {
    id: 1,
    name: '연말 보드게임 모임',
    event_date: '2026-12-18',
    location: '본관 3층 라운지',
    capacity: 2,
    description: '함께 즐겨요',
  },
  confirmed_count: 2,
  waitlist_count: 2,
  remaining_seats: 0,
  confirmed: [
    { id: 1, name: '김지우', order: 1 },
    { id: 2, name: '이도윤', order: 2 },
  ],
  waitlist: [
    { id: 3, name: '송하늘', position: 1 },
    { id: 4, name: '정수아', position: 2 },
  ],
});

beforeEach(() => {
  getEvent.mockReset();
  registerForEvent.mockReset();
  cancelRegistration.mockReset();
  getEvent.mockResolvedValue(baseDetail());
});

async function renderPage() {
  const utils = render(<EventDetailPage eventId={1} onBack={() => {}} />);
  await screen.findByText('연말 보드게임 모임');
  return utils;
}

function submitSignup(name, pw) {
  fireEvent.change(screen.getByLabelText('이름'), { target: { value: name } });
  fireEvent.change(screen.getByLabelText('취소 비밀번호 (숫자 4자리)'), { target: { value: pw } });
  fireEvent.click(screen.getByRole('button', { name: '신청' }));
}

describe('EventDetailPage', () => {
  // AC-002-03: 확정자와 대기자가 따로 나뉘어 순서대로 나타난다.
  it('AC-002-03 shows confirmed and waitlist separately in order', async () => {
    const { container } = await renderPage();
    const lists = container.querySelectorAll('.list-card');
    expect(lists.length).toBe(2);
    const names = (el) => [...el.querySelectorAll('.reg-name')].map((n) => n.textContent);
    expect(names(lists[0])).toEqual(['김지우', '이도윤']);
    expect(names(lists[1])).toEqual(['송하늘', '정수아']);
    expect(screen.getByText('0석')).toBeTruthy();
  });

  // AC-003-02: 대기로 신청되면 순번이 담긴 안내가 나타난다.
  it('AC-003-02 shows waitlist notice with position', async () => {
    registerForEvent.mockResolvedValue({
      id: 5,
      status: 'waitlisted',
      message: '자리가 다 차서 대기 3번으로 신청되었습니다',
    });
    await renderPage();
    submitSignup('박서연', '1234');
    expect(await screen.findByText('자리가 다 차서 대기 3번으로 신청되었습니다')).toBeTruthy();
    expect(screen.getByText('원하지 않으면 명단의 취소 버튼으로 바로 취소할 수 있습니다')).toBeTruthy();
    expect(registerForEvent).toHaveBeenCalledWith(1, { name: '박서연', password: '1234' });
  });

  // AC-003-01: 자리가 있으면 신청 후 명단을 다시 불러온다.
  it('AC-003-01 reloads list after confirmed registration', async () => {
    registerForEvent.mockResolvedValue({ id: 5, status: 'confirmed', message: '참가 확정으로 신청되었습니다' });
    await renderPage();
    const updated = baseDetail();
    updated.confirmed.push({ id: 5, name: '박서연', order: 3 });
    getEvent.mockResolvedValue(updated);
    submitSignup('박서연', '1234');
    expect(await screen.findByText('박서연')).toBeTruthy();
  });

  // AC-003-03: 같은 이름 중복 신청 안내
  it('AC-003-03 shows duplicate name message', async () => {
    registerForEvent.mockRejectedValue(apiError(409, '이미 신청한 이름입니다'));
    await renderPage();
    submitSignup('김지우', '1234');
    expect(await screen.findByText('이미 신청한 이름입니다')).toBeTruthy();
    expect(
      screen.getByText('다른 이름을 입력하거나, 기존 신청을 취소한 뒤 다시 신청해 주세요'),
    ).toBeTruthy();
  });

  it('shows input error for invalid password without calling the API', async () => {
    await renderPage();
    submitSignup('박서연', '12');
    expect(await screen.findByText('취소 비밀번호는 숫자 4자리로 입력해 주세요')).toBeTruthy();
    expect(registerForEvent).not.toHaveBeenCalled();
  });

  // AC-004-02: 비밀번호가 틀리면 안내가 나오고 명단은 그대로다.
  it('AC-004-02 wrong password keeps registration and shows message', async () => {
    cancelRegistration.mockRejectedValue(apiError(403, '비밀번호가 맞지 않습니다'));
    await renderPage();
    fireEvent.click(screen.getAllByRole('button', { name: '취소' })[0]);
    fireEvent.change(screen.getByLabelText('취소 비밀번호 입력 (숫자 4자리)'), {
      target: { value: '9999' },
    });
    fireEvent.click(screen.getByRole('button', { name: '취소 확인' }));
    expect(await screen.findByText('비밀번호가 맞지 않습니다')).toBeTruthy();
    expect(screen.getByText('비밀번호를 다시 입력해 주세요')).toBeTruthy();
    expect(screen.getByText('김지우')).toBeTruthy();
  });

  // AC-004-01, AC-004-03: 취소 후 명단이 새로고침 없이 갱신되고 대기 1번이 확정으로 올라간다.
  it('AC-004-01 AC-004-03 cancel updates lists with promotion', async () => {
    cancelRegistration.mockResolvedValue({
      cancelled_id: 1,
      cancelled_status: 'confirmed',
      promoted: { id: 3, name: '송하늘' },
    });
    const { container } = await renderPage();
    const after = baseDetail();
    after.confirmed = [
      { id: 2, name: '이도윤', order: 1 },
      { id: 3, name: '송하늘', order: 2 },
    ];
    after.waitlist = [{ id: 4, name: '정수아', position: 1 }];
    after.waitlist_count = 1;
    getEvent.mockResolvedValue(after);

    fireEvent.click(screen.getAllByRole('button', { name: '취소' })[0]);
    fireEvent.change(screen.getByLabelText('취소 비밀번호 입력 (숫자 4자리)'), {
      target: { value: '1111' },
    });
    fireEvent.click(screen.getByRole('button', { name: '취소 확인' }));

    await waitFor(() => expect(screen.queryByText('김지우')).toBeNull());
    const lists = container.querySelectorAll('.list-card');
    const names = (el) => [...el.querySelectorAll('.reg-name')].map((n) => n.textContent);
    expect(names(lists[0])).toEqual(['이도윤', '송하늘']);
    expect(names(lists[1])).toEqual(['정수아']);
    expect(cancelRegistration).toHaveBeenCalledWith(1, 1, '1111');
  });

  // AC-004-04: 대기자가 취소하면 확정 명단은 그대로, 대기 순번만 앞당겨진다.
  it('AC-004-04 waitlist cancel keeps confirmed list', async () => {
    cancelRegistration.mockResolvedValue({
      cancelled_id: 3,
      cancelled_status: 'waitlisted',
      promoted: null,
    });
    const { container } = await renderPage();
    const after = baseDetail();
    after.waitlist = [{ id: 4, name: '정수아', position: 1 }];
    after.waitlist_count = 1;
    getEvent.mockResolvedValue(after);

    fireEvent.click(screen.getAllByRole('button', { name: '취소' })[2]);
    fireEvent.change(screen.getByLabelText('취소 비밀번호 입력 (숫자 4자리)'), {
      target: { value: '3333' },
    });
    fireEvent.click(screen.getByRole('button', { name: '취소 확인' }));

    await waitFor(() => expect(screen.queryByText('송하늘')).toBeNull());
    const lists = container.querySelectorAll('.list-card');
    const names = (el) => [...el.querySelectorAll('.reg-name')].map((n) => n.textContent);
    expect(names(lists[0])).toEqual(['김지우', '이도윤']);
    expect(lists[1].querySelector('.reg-num').textContent).toBe('1');
  });
});

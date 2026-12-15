import React from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';

vi.mock('../api.js', async (importOriginal) => {
  const actual = await importOriginal();
  return { ...actual, createEvent: vi.fn() };
});

import { createEvent } from '../api.js';
import EventCreatePage from '../pages/EventCreatePage.jsx';

const apiError = (status, fieldErrors) =>
  Object.assign(new Error('입력 오류'), { status, fieldErrors });

function fill(container) {
  fireEvent.change(screen.getByPlaceholderText('행사 이름을 입력해 주세요'), {
    target: { value: '볼링 모임' },
  });
  fireEvent.change(container.querySelector('#event-date'), { target: { value: '2020-01-01' } });
  fireEvent.change(screen.getByPlaceholderText('인원 입력'), { target: { value: '0' } });
  fireEvent.change(screen.getByPlaceholderText('장소를 입력해 주세요'), {
    target: { value: '본관' },
  });
}

beforeEach(() => createEvent.mockReset());

describe('EventCreatePage', () => {
  // AC-001-02, AC-001-03: 정원·날짜 오류가 해당 칸 아래 나타나고 입력값은 유지된다.
  it('AC-001-02 AC-001-03 shows errors under fields and keeps values', async () => {
    createEvent.mockRejectedValue(
      apiError(422, {
        capacity: '정원은 1명부터 100명까지 입력해 주세요',
        event_date: '오늘 이후 날짜를 골라 주세요',
      }),
    );
    const onDone = vi.fn();
    const { container } = render(<EventCreatePage onDone={onDone} onCancel={() => {}} />);
    fill(container);
    fireEvent.click(screen.getByRole('button', { name: '등록' }));

    const capacityMsg = await screen.findByText('정원은 1명부터 100명까지 입력해 주세요');
    expect(capacityMsg.closest('.field').querySelector('#event-capacity')).toBeTruthy();
    const dateMsg = screen.getByText('오늘 이후 날짜를 골라 주세요');
    expect(dateMsg.closest('.field').querySelector('#event-date')).toBeTruthy();
    expect(onDone).not.toHaveBeenCalled();
    expect(screen.getByPlaceholderText('행사 이름을 입력해 주세요').value).toBe('볼링 모임');
    expect(screen.getByPlaceholderText('인원 입력').value).toBe('0');
    expect(container.querySelector('#event-date').value).toBe('2020-01-01');
  });

  // AC-001-01: 등록에 성공하면 목록으로 이동한다.
  it('AC-001-01 moves to list on success', async () => {
    createEvent.mockResolvedValue({ id: 1 });
    const onDone = vi.fn();
    const { container } = render(<EventCreatePage onDone={onDone} onCancel={() => {}} />);
    fill(container);
    fireEvent.change(screen.getByPlaceholderText('인원 입력'), { target: { value: '5' } });
    fireEvent.click(screen.getByRole('button', { name: '등록' }));
    await waitFor(() => expect(onDone).toHaveBeenCalled());
    expect(createEvent.mock.calls[0][0].capacity).toBe(5);
  });

  it('cancel button goes back', () => {
    const onCancel = vi.fn();
    render(<EventCreatePage onDone={() => {}} onCancel={onCancel} />);
    fireEvent.click(screen.getByRole('button', { name: '취소' }));
    expect(onCancel).toHaveBeenCalled();
  });
});

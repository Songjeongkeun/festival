import React, { useEffect, useState } from 'react';
import { listEvents, formatDotDate, monthLabel, dayLabel } from '../api.js';

export default function EventListPage({ onSelect, onCreate }) {
  const [events, setEvents] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let alive = true;
    listEvents()
      .then((data) => {
        if (alive) setEvents(data.events);
      })
      .catch((e) => {
        if (alive) setError(e.message);
      });
    return () => {
      alive = false;
    };
  }, []);

  return (
    <div className="page">
      <header className="list-header">
        <div>
          <h1 className="page-title">행사 목록</h1>
          {events && events.length > 0 && (
            <p className="page-sub">예정된 행사 {events.length}개</p>
          )}
        </div>
        <button type="button" className="btn btn-primary btn-register" onClick={onCreate}>
          ＋ 행사 등록
        </button>
      </header>

      {error && (
        <p className="error-text" role="alert">
          {error}
        </p>
      )}

      {events && events.length === 0 && <p className="empty-text">예정된 행사가 없습니다</p>}

      <div className="event-list">
        {(events || []).map((ev) => {
          const full = ev.confirmed_count >= ev.capacity;
          const ratio = Math.min(100, (ev.confirmed_count / ev.capacity) * 100);
          const hasWait = ev.waitlist_count > 0;
          return (
            <button
              type="button"
              key={ev.id}
              className="card event-card"
              onClick={() => onSelect(ev.id)}
            >
              <div className="event-date">
                <span className="event-month">{monthLabel(ev.event_date)}</span>
                <span className="event-day">{dayLabel(ev.event_date)}</span>
              </div>
              <div className="event-body">
                <span className="event-name">{ev.name}</span>
                <span className="event-meta">
                  {formatDotDate(ev.event_date)} · {ev.location}
                </span>
              </div>
              <div className="event-status">
                <span className="event-count">
                  참가 확정 {ev.confirmed_count} / {ev.capacity}명
                </span>
                <div className="track">
                  <div
                    className={`fill ${full ? 'fill-full' : 'fill-ok'}`}
                    style={{ width: `${ratio}%` }}
                  />
                </div>
                <span className={`badge ${hasWait ? 'badge-warn' : 'badge-none'}`}>
                  대기 {ev.waitlist_count}명
                </span>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

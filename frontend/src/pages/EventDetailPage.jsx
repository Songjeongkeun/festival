import React, { useCallback, useEffect, useState } from 'react';
import {
  getEvent,
  registerForEvent,
  cancelRegistration,
  formatLongDate,
} from '../api.js';

const NAME_MSG = '이름은 1자 이상 20자 이하로 입력해 주세요';
const PASSWORD_MSG = '취소 비밀번호는 숫자 4자리로 입력해 주세요';
const PASSWORD_RE = /^[0-9]{4}$/;

export default function EventDetailPage({ eventId, onBack }) {
  const [data, setData] = useState(null);
  const [loadError, setLoadError] = useState('');

  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});
  const [duplicate, setDuplicate] = useState(false);
  const [waitNotice, setWaitNotice] = useState('');
  const [submitError, setSubmitError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const [cancelId, setCancelId] = useState(null);
  const [cancelPw, setCancelPw] = useState('');
  const [cancelError, setCancelError] = useState(null); // {type: 'wrong' | 'message', message}
  const [cancelBusy, setCancelBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      setData(await getEvent(eventId));
      setLoadError('');
    } catch (e) {
      setLoadError(e.message);
    }
  }, [eventId]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleSubmit(e) {
    e.preventDefault();
    if (submitting) return;
    const trimmed = name.trim();
    const errs = {};
    if (trimmed.length < 1 || trimmed.length > 20) errs.name = NAME_MSG;
    if (!PASSWORD_RE.test(password)) errs.password = PASSWORD_MSG;
    setDuplicate(false);
    setWaitNotice('');
    setSubmitError('');
    if (Object.keys(errs).length > 0) {
      setFieldErrors(errs);
      return;
    }
    setFieldErrors({});
    setSubmitting(true);
    try {
      const result = await registerForEvent(eventId, { name: trimmed, password });
      if (result.status === 'waitlisted') setWaitNotice(result.message);
      setName('');
      setPassword('');
      await load();
    } catch (err) {
      if (err.status === 409) setDuplicate(true);
      else if (err.status === 422) setFieldErrors(err.fieldErrors || {});
      else setSubmitError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  function openCancel(id) {
    setCancelId(id);
    setCancelPw('');
    setCancelError(null);
  }

  async function handleCancel(reg) {
    if (cancelBusy) return;
    if (!PASSWORD_RE.test(cancelPw)) {
      setCancelError({ type: 'message', message: PASSWORD_MSG });
      return;
    }
    setCancelBusy(true);
    try {
      await cancelRegistration(eventId, reg.id, cancelPw);
      setCancelId(null);
      setCancelPw('');
      setCancelError(null);
      setWaitNotice('');
      await load();
    } catch (err) {
      if (err.status === 403) {
        setCancelError({ type: 'wrong' });
      } else {
        setCancelError({ type: 'message', message: err.message });
        if (err.status === 404) await load();
      }
    } finally {
      setCancelBusy(false);
    }
  }

  function renderRow(item, index, kind) {
    const number = kind === 'confirmed' ? item.order : item.position;
    return (
      <li key={item.id} className="reg-item">
        <div className="reg-row">
          <span className={`reg-num ${kind === 'confirmed' ? 'num-ok' : 'num-warn'}`}>
            {number}
          </span>
          <span className="reg-name">{item.name}</span>
          <button type="button" className="btn btn-small" onClick={() => openCancel(item.id)}>
            취소
          </button>
        </div>
        {cancelId === item.id && (
          <div className="cancel-box">
            <div className="cancel-controls">
              <input
                className="input"
                type="password"
                inputMode="numeric"
                maxLength={4}
                autoComplete="off"
                placeholder="숫자 4자리"
                aria-label="취소 비밀번호 입력 (숫자 4자리)"
                value={cancelPw}
                onChange={(e) => setCancelPw(e.target.value)}
              />
              <button
                type="button"
                className="btn btn-primary btn-small"
                disabled={cancelBusy}
                onClick={() => handleCancel(item)}
              >
                취소 확인
              </button>
            </div>
            {cancelError && cancelError.type === 'wrong' && (
              <div role="alert">
                <p className="field-error">비밀번호가 맞지 않습니다</p>
                <p className="hint">비밀번호를 다시 입력해 주세요</p>
              </div>
            )}
            {cancelError && cancelError.type === 'message' && (
              <p className="field-error" role="alert">
                {cancelError.message}
              </p>
            )}
          </div>
        )}
      </li>
    );
  }

  if (loadError && !data) {
    return (
      <div className="page">
        <button type="button" className="back-link" onClick={onBack}>
          ← 목록으로 돌아가기
        </button>
        <p className="error-text" role="alert">
          {loadError}
        </p>
      </div>
    );
  }
  if (!data) {
    return <div className="page" />;
  }

  const { event, confirmed, waitlist, remaining_seats: remaining } = data;
  const ratio = Math.min(100, (data.confirmed_count / event.capacity) * 100);
  const full = remaining <= 0;

  return (
    <div className="page">
      <button type="button" className="back-link" onClick={onBack}>
        ← 목록으로 돌아가기
      </button>

      <section className="card info-card">
        <div className="info-main">
          <h1 className="info-title">{event.name}</h1>
          <p className="info-meta">
            {formatLongDate(event.event_date)} · {event.location} · 정원 {event.capacity}명
          </p>
          {event.description && <p className="info-desc">{event.description}</p>}
        </div>
        <div className="info-seats">
          <span className="seats-label">남은 자리</span>
          <span className={`seats-value ${full ? 'seats-full' : ''}`}>{remaining}석</span>
          <div className="track">
            <div
              className={`fill ${full ? 'fill-full' : 'fill-ok'}`}
              style={{ width: `${ratio}%` }}
            />
          </div>
        </div>
      </section>

      <form className="card signup-card" onSubmit={handleSubmit} noValidate>
        <div className="signup-fields">
          <div className="field signup-name">
            <label className="field-label" htmlFor="signup-name">
              이름 <span className="req">*</span>
            </label>
            <input
              id="signup-name"
              className="input"
              type="text"
              placeholder="이름을 입력해 주세요 (최대 20자)"
              aria-label="이름"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
          <div className="field signup-pw">
            <label className="field-label" htmlFor="signup-password">
              취소 비밀번호 <span className="req">*</span>
            </label>
            <input
              id="signup-password"
              className="input"
              type="password"
              inputMode="numeric"
              maxLength={4}
              autoComplete="off"
              placeholder="숫자 4자리"
              aria-label="취소 비밀번호 (숫자 4자리)"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button type="submit" className="btn btn-primary signup-btn" disabled={submitting}>
            신청
          </button>
        </div>

        {fieldErrors.name && (
          <p className="field-error" role="alert">
            {fieldErrors.name}
          </p>
        )}
        {fieldErrors.password && (
          <p className="field-error" role="alert">
            {fieldErrors.password}
          </p>
        )}
        {duplicate && (
          <div role="alert">
            <p className="field-error">이미 신청한 이름입니다</p>
            <p className="hint">다른 이름을 입력하거나, 기존 신청을 취소한 뒤 다시 신청해 주세요</p>
          </div>
        )}
        {submitError && (
          <p className="field-error" role="alert">
            {submitError}
          </p>
        )}
        {waitNotice && (
          <div className="notice" role="status">
            <p className="notice-title">{waitNotice}</p>
            <p className="hint">원하지 않으면 명단의 취소 버튼으로 바로 취소할 수 있습니다</p>
          </div>
        )}
      </form>

      <div className="lists">
        <section className="card list-card">
          <div className="list-head">
            <h2 className="list-title">참가 확정</h2>
            <span className="badge badge-ok">{confirmed.length}명</span>
          </div>
          <ul className="reg-list">{confirmed.map((it, i) => renderRow(it, i, 'confirmed'))}</ul>
        </section>

        <section className="card list-card">
          <div className="list-head">
            <h2 className="list-title">대기</h2>
            <span className="badge badge-warn">{waitlist.length}명</span>
          </div>
          <ul className="reg-list">{waitlist.map((it, i) => renderRow(it, i, 'waitlisted'))}</ul>
        </section>
      </div>
    </div>
  );
}

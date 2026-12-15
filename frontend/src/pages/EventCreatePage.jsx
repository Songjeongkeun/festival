import React, { useState } from 'react';
import { createEvent } from '../api.js';

const EMPTY = { name: '', event_date: '', capacity: '', location: '', description: '' };

export default function EventCreatePage({ onDone, onCancel }) {
  const [form, setForm] = useState(EMPTY);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const setField = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    if (submitting) return;
    setSubmitting(true);
    setErrors({});
    setFormError('');
    const capacityText = form.capacity.trim();
    const payload = {
      name: form.name,
      event_date: form.event_date,
      location: form.location,
      capacity: capacityText === '' ? null : Number(capacityText),
      description: form.description,
    };
    try {
      await createEvent(payload);
      onDone();
    } catch (err) {
      // 입력값은 그대로 유지하고 잘못된 칸 아래에만 오류를 보여 준다.
      if (err.status === 422 && err.fieldErrors && Object.keys(err.fieldErrors).length > 0) {
        setErrors(err.fieldErrors);
      } else {
        setFormError(err.message);
      }
      setSubmitting(false);
    }
  }

  const fieldError = (key) =>
    errors[key] ? (
      <p className="field-error" role="alert">
        {errors[key]}
      </p>
    ) : null;

  return (
    <div className="page page-narrow">
      <form className="card form-card" onSubmit={handleSubmit} noValidate>
        <h1 className="form-title">행사 등록</h1>

        <div className="field">
          <label className="field-label" htmlFor="event-name">
            행사 이름 <span className="req">*</span>
          </label>
          <input
            id="event-name"
            className="input"
            type="text"
            placeholder="행사 이름을 입력해 주세요"
            value={form.name}
            onChange={setField('name')}
          />
          <p className="hint">최대 30자</p>
          {fieldError('name')}
        </div>

        <div className="field-row">
          <div className="field">
            <label className="field-label" htmlFor="event-date">
              날짜 <span className="req">*</span>
            </label>
            <input
              id="event-date"
              className="input"
              type="date"
              value={form.event_date}
              onChange={setField('event_date')}
            />
            <p className="hint">오늘 이후 날짜만 선택 가능</p>
            {fieldError('event_date')}
          </div>
          <div className="field">
            <label className="field-label" htmlFor="event-capacity">
              정원 <span className="req">*</span>
            </label>
            <div className="input-unit">
              <input
                id="event-capacity"
                className="input"
                type="number"
                placeholder="인원 입력"
                value={form.capacity}
                onChange={setField('capacity')}
              />
              <span className="unit">명</span>
            </div>
            <p className="hint">1~100명 (정수)</p>
            {fieldError('capacity')}
          </div>
        </div>

        <div className="field">
          <label className="field-label" htmlFor="event-location">
            장소 <span className="req">*</span>
          </label>
          <input
            id="event-location"
            className="input"
            type="text"
            placeholder="장소를 입력해 주세요"
            value={form.location}
            onChange={setField('location')}
          />
          <p className="hint">최대 30자</p>
          {fieldError('location')}
        </div>

        <div className="field">
          <label className="field-label" htmlFor="event-description">
            설명 (선택)
          </label>
          <textarea
            id="event-description"
            className="input textarea"
            placeholder="행사 내용을 입력해 주세요"
            value={form.description}
            onChange={setField('description')}
          />
          <p className="hint">최대 200자</p>
          {fieldError('description')}
        </div>

        {formError && (
          <p className="field-error" role="alert">
            {formError}
          </p>
        )}

        <div className="form-actions">
          <button type="button" className="btn btn-outline" onClick={onCancel}>
            취소
          </button>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            등록
          </button>
        </div>
      </form>
    </div>
  );
}

const WEEKDAYS = ['일', '월', '화', '수', '목', '금', '토'];

async function request(method, path, body) {
  let res;
  try {
    res = await fetch(path, {
      method,
      headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (e) {
    const err = new Error('서버에 연결하지 못했습니다. 잠시 후 다시 시도해 주세요');
    err.status = 0;
    err.fieldErrors = {};
    throw err;
  }
  let data = null;
  try {
    data = await res.json();
  } catch (e) {
    data = null;
  }
  if (!res.ok) {
    const message =
      data && typeof data.detail === 'string'
        ? data.detail
        : '요청을 처리하지 못했습니다. 다시 시도해 주세요';
    const err = new Error(message);
    err.status = res.status;
    err.fieldErrors = (data && data.field_errors) || {};
    throw err;
  }
  return data;
}

export const listEvents = () => request('GET', '/api/events');
export const getEvent = (id) => request('GET', `/api/events/${id}`);
export const createEvent = (payload) => request('POST', '/api/events', payload);
export const registerForEvent = (eventId, payload) =>
  request('POST', `/api/events/${eventId}/registrations`, payload);
export const cancelRegistration = (eventId, registrationId, password) =>
  request('POST', `/api/events/${eventId}/registrations/${registrationId}/cancel`, { password });

function parts(iso) {
  const [y, m, d] = iso.split('-').map(Number);
  return { y, m, d, weekday: WEEKDAYS[new Date(y, m - 1, d).getDay()] };
}

const pad = (n) => String(n).padStart(2, '0');

// 2026. 12. 18 (금)
export function formatDotDate(iso) {
  const { y, m, d, weekday } = parts(iso);
  return `${y}. ${pad(m)}. ${pad(d)} (${weekday})`;
}

// 2026년 12월 18일 (금)
export function formatLongDate(iso) {
  const { y, m, d, weekday } = parts(iso);
  return `${y}년 ${m}월 ${d}일 (${weekday})`;
}

export const monthLabel = (iso) => `${parts(iso).m}월`;
export const dayLabel = (iso) => pad(parts(iso).d);

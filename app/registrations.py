"""참가 신청·취소 API."""
import re
import sqlite3
from typing import Any

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import JSONResponse

from . import registration_service as service
from .events import validation_response

router = APIRouter(prefix="/api/events")

PASSWORD_RE = re.compile(r"^[0-9]{4}$")
NAME_MSG = "이름은 1자 이상 20자 이하로 입력해 주세요"
PASSWORD_MSG = "취소 비밀번호는 숫자 4자리로 입력해 주세요"


def _password_error(payload: Any):
    password = payload.get("password") if isinstance(payload, dict) else None
    if not isinstance(password, str) or not PASSWORD_RE.fullmatch(password):
        return PASSWORD_MSG
    return None


@router.post("/{event_id}/registrations", status_code=201)
def create_registration(event_id: int, payload: Any = Body(default=None)):
    errors = {}
    name = payload.get("name") if isinstance(payload, dict) else None
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 20:
        errors["name"] = NAME_MSG
    pw_error = _password_error(payload)
    if pw_error:
        errors["password"] = pw_error
    if errors:
        return validation_response(errors)
    try:
        return service.register(event_id, name.strip(), payload["password"])
    except service.EventNotFound:
        raise HTTPException(status_code=404, detail="행사를 찾을 수 없습니다")
    except service.DuplicateName:
        raise HTTPException(status_code=409, detail="이미 신청한 이름입니다")
    except sqlite3.Error:
        return JSONResponse(
            status_code=500,
            content={"detail": "신청을 처리하지 못했습니다. 다시 시도해 주세요"},
        )


# TODO(결정 필요): 행사 날짜가 지난 행사의 신청·취소 허용 여부(제안: 지난 행사는 409).
# TODO(결정 필요): 취소 비밀번호 반복 실패 제한(제안: 5회 연속 실패 시 10분 차단).
@router.post("/{event_id}/registrations/{registration_id}/cancel")
def cancel_registration(event_id: int, registration_id: int, payload: Any = Body(default=None)):
    pw_error = _password_error(payload)
    if pw_error:
        return validation_response({"password": pw_error})
    try:
        return service.cancel(event_id, registration_id, payload["password"])
    except service.RegistrationNotFound:
        raise HTTPException(status_code=404, detail="신청을 찾을 수 없습니다")
    except service.WrongPassword:
        raise HTTPException(status_code=403, detail="비밀번호가 맞지 않습니다")
    except sqlite3.Error:
        return JSONResponse(
            status_code=500,
            content={"detail": "취소를 처리하지 못했습니다. 다시 시도해 주세요"},
        )

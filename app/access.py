"""Short-lived browser identities and separate teacher access for the classroom."""

import hmac
import os
import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from itsdangerous import BadData, URLSafeTimedSerializer
from pwdlib import PasswordHash
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy.exc import IntegrityError

from app.config import get_settings
from app.db import DBSessionDep
from app.models import StudentCredential

passwords = PasswordHash.recommended()
COOKIE = "stepwise_session"
LIFETIME = 8 * 3600
_guest_secret = secrets.token_urlsafe(32)
_basic = HTTPBasic(auto_error=False)


def require_teacher(credentials: Annotated[HTTPBasicCredentials | None, Depends(_basic)]):
    password = get_settings().teacher_password
    if not password:
        raise HTTPException(503, "Chưa cấu hình TEACHER_PASSWORD cho lớp học.")
    if (
        not credentials
        or credentials.username != "teacher"
        or not secrets.compare_digest(credentials.password.encode(), password.encode())
    ):
        raise HTTPException(
            401, "Cần tài khoản giảng viên.", headers={"WWW-Authenticate": 'Basic realm="StepWise"'}
        )


teacher = APIRouter(dependencies=[Depends(require_teacher)])
access = APIRouter(prefix="/api/access")


def signer():
    return URLSafeTimedSerializer(
        get_settings().signing_key or _guest_secret, salt="stepwise-browser-v1"
    )


def identity(request: Request) -> str:
    try:
        return signer().loads(request.cookies.get(COOKIE, ""), max_age=LIFETIME)
    except BadData:
        raise HTTPException(401, "Phiên đã hết hạn. Vui lòng đăng nhập lại.") from None


def check_owner(request: Request, student_code: str):
    if identity(request) != student_code:
        raise HTTPException(403, "Dữ liệu thuộc phiên học khác.")


def student_key(student_code: str) -> str:
    secret = get_settings().signing_key
    if not secret:
        raise HTTPException(503, "Lớp học chưa mở. Bạn có thể dùng thử.")
    return hmac.digest(secret.encode(), f"student:{student_code}".encode(), "sha256").hex()[:20]


class Student(BaseModel):
    student_code: str = Field(pattern=r"^202[0-9]{6}$")


class IssuePassword(Student):
    access_code: SecretStr | None = Field(default=None, min_length=6, max_length=64)


class Login(Student):
    access_code: SecretStr = Field(max_length=64)


@teacher.post("/api/dashboard/student-key")
def issue_key(student: IssuePassword, db: DBSessionDep):
    code = student.student_code
    if student.access_code is None:
        # Support older dashboards, but never return a stale code after a reset.
        if db.get(StudentCredential, code):
            raise HTTPException(409, "Đã có mật khẩu riêng. Hãy nhập mật khẩu mới để đặt lại.")
        return {"access_code": student_key(code)}

    password = student.access_code.get_secret_value()
    if password != password.strip():
        raise HTTPException(422, "Mật khẩu không được có khoảng trắng ở đầu hoặc cuối.")
    db.merge(StudentCredential(student_code=code, password_hash=passwords.hash(password)))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Mật khẩu vừa thay đổi. Vui lòng thử lại.") from None
    return {"saved": True, "student_code": code}


def start_browser(response: Response, code: str):
    response.set_cookie(
        COOKIE,
        signer().dumps(code),
        max_age=LIFETIME,
        httponly=True,
        secure=bool(os.getenv("VERCEL")) or get_settings().secure_cookie,
        samesite="strict",
    )
    return {"student_code": code}


@access.post("/login")
def login(payload: Login, response: Response, db: DBSessionDep):
    if not get_settings().teacher_password:
        raise HTTPException(503, "Lớp học chưa mở. Bạn có thể dùng thử.")
    credential = db.get(StudentCredential, payload.student_code)
    password = payload.access_code.get_secret_value().strip()
    if credential:
        valid = passwords.verify(password, credential.password_hash)
    else:
        valid = secrets.compare_digest(
            student_key(payload.student_code).encode(), password.encode()
        )
    if not valid:
        raise HTTPException(403, "Mã sinh viên hoặc mật khẩu chưa đúng.")
    return start_browser(response, payload.student_code)


@access.post("/guest")
def guest(response: Response):
    return start_browser(response, "guest-" + secrets.token_hex(12))


@access.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE)
    return {"ok": True}


@access.get("/me")
def current_user(request: Request):
    if COOKIE not in request.cookies:
        return {"student_code": None}
    try:
        return {"student_code": identity(request)}
    except HTTPException:
        return {"student_code": None}

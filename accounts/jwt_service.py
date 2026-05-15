import uuid
from datetime import datetime, timezone

import jwt
from django.conf import settings

from accounts.models import RefreshToken, User


class JWTService:
    ALGORITHM = "HS256"

    @classmethod
    def _encode(cls, payload: dict) -> str:
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=cls.ALGORITHM)

    @classmethod
    def _decode(cls, token: str) -> dict:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[cls.ALGORITHM])

    @classmethod
    def create_access_token(cls, user: User) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "type": "access",
            "iat": now,
            "exp": now + settings.JWT_ACCESS_TTL,
        }
        return cls._encode(payload)

    @classmethod
    def create_refresh_token(cls, user: User) -> tuple[str, RefreshToken]:
        from django.utils import timezone as dj_tz

        now = datetime.now(timezone.utc)
        jti = uuid.uuid4().hex
        expires_at = dj_tz.now() + settings.JWT_REFRESH_TTL
        payload = {
            "sub": str(user.id),
            "type": "refresh",
            "jti": jti,
            "iat": now,
            "exp": now + settings.JWT_REFRESH_TTL,
        }
        token = cls._encode(payload)
        record = RefreshToken.objects.create(
            user=user,
            jti=jti,
            expires_at=expires_at,
        )
        return token, record

    @classmethod
    def decode_access_token(cls, token: str) -> User | None:
        try:
            payload = cls._decode(token)
        except jwt.PyJWTError:
            return None
        if payload.get("type") != "access":
            return None
        try:
            user = User.objects.get(pk=int(payload["sub"]), is_active=True)
        except (User.DoesNotExist, ValueError, KeyError):
            return None
        return user

    @classmethod
    def validate_refresh_token(cls, token: str) -> RefreshToken | None:
        try:
            payload = cls._decode(token)
        except jwt.PyJWTError:
            return None
        if payload.get("type") != "refresh":
            return None
        jti = payload.get("jti")
        if not jti:
            return None
        try:
            record = RefreshToken.objects.select_related("user").get(jti=jti)
        except RefreshToken.DoesNotExist:
            return None
        if not record.is_valid or not record.user.is_active:
            return None
        return record

    @classmethod
    def revoke_refresh_token(cls, token: str) -> bool:
        from django.utils import timezone as dj_tz

        record = cls.validate_refresh_token(token)
        if record is None:
            return False
        record.revoked_at = dj_tz.now()
        record.save(update_fields=["revoked_at"])
        return True

    @classmethod
    def rotate_refresh_token(cls, token: str) -> dict[str, str] | None:
        from django.utils import timezone as dj_tz

        record = cls.validate_refresh_token(token)
        if record is None:
            return None
        user = record.user
        record.revoked_at = dj_tz.now()
        record.save(update_fields=["revoked_at"])
        access = cls.create_access_token(user)
        refresh, _ = cls.create_refresh_token(user)
        return {"access_token": access, "refresh_token": refresh}

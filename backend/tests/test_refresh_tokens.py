from datetime import timedelta

import pytest

from app.auth import service
from app.auth.models import User
from app.auth.service import create_refresh_token_record, rotate_refresh_token
from app.common.exceptions import CredentialsException
from app.common.security import hash_password, utcnow


async def _user(db) -> User:
    user = User(email="rot@example.com", hashed_password=hash_password("password123"), full_name="Rot")
    db.add(user)
    await db.flush()
    return user


async def test_rotation_consumes_the_old_token_and_issues_a_new_one(db):
    user = await _user(db)
    await create_refresh_token_record(db, user.id, "jti-1", utcnow() + timedelta(days=7))

    await rotate_refresh_token(db, jti="jti-1", user_id=user.id, new_jti="jti-2",
                                new_expires_at=utcnow() + timedelta(days=7))

    old = await service.get_refresh_token_record(db, "jti-1")
    new = await service.get_refresh_token_record(db, "jti-2")
    assert old.revoked is True
    assert new.revoked is False


async def test_replaying_a_consumed_token_revokes_every_session(db):
    user = await _user(db)
    await create_refresh_token_record(db, user.id, "jti-1", utcnow() + timedelta(days=7))
    await rotate_refresh_token(db, jti="jti-1", user_id=user.id, new_jti="jti-2",
                                new_expires_at=utcnow() + timedelta(days=7))
    await create_refresh_token_record(db, user.id, "jti-3", utcnow() + timedelta(days=7))

    with pytest.raises(CredentialsException):
        await rotate_refresh_token(db, jti="jti-1", user_id=user.id, new_jti="jti-4",
                                    new_expires_at=utcnow() + timedelta(days=7))

    for jti in ("jti-2", "jti-3"):
        assert (await service.get_refresh_token_record(db, jti)).revoked is True


async def test_expired_token_is_rejected_and_revoked(db):
    user = await _user(db)
    await create_refresh_token_record(db, user.id, "jti-old", utcnow() - timedelta(seconds=1))

    with pytest.raises(CredentialsException):
        await rotate_refresh_token(db, jti="jti-old", user_id=user.id, new_jti="jti-new",
                                    new_expires_at=utcnow() + timedelta(days=7))

    assert (await service.get_refresh_token_record(db, "jti-old")).revoked is True
    assert await service.get_refresh_token_record(db, "jti-new") is None


async def test_unknown_token_is_rejected(db):
    user = await _user(db)
    with pytest.raises(CredentialsException):
        await rotate_refresh_token(db, jti="does-not-exist", user_id=user.id, new_jti="jti-x",
                                    new_expires_at=utcnow() + timedelta(days=7))

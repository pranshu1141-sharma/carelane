"""Staff credentials must be isolated from consumer sessions and revocable."""
import pytest
from fastapi import HTTPException
from healthcare_ml import staff


def test_password_hashes_are_salted_and_verified():
    first = staff.hash_password('correct horse battery staple')
    second = staff.hash_password('correct horse battery staple')
    assert first != second
    assert staff.verify_password('correct horse battery staple', first)
    assert not staff.verify_password('incorrect', first)
    assert not staff.verify_password('anything', 'malformed')


def test_sessions_expire_and_revoke(tmp_path):
    store = staff.StaffStore(tmp_path / 'staff.sqlite3')
    store.create_user('reception@example.test', 'a-long-demo-password', 'reception', 'hospital-a')
    with pytest.raises(HTTPException):
        store.login('reception@example.test', 'wrong')
    token = store.login('reception@example.test', 'a-long-demo-password')
    identity = store.authenticate(token)
    assert identity['role'] == 'reception'
    assert identity['hospital_id'] == 'hospital-a'
    with pytest.raises(HTTPException):
        store.require(token, 'admin')
    with pytest.raises(HTTPException):
        store.require(token, 'reception', 'hospital-b')
    store.revoke(token)
    with pytest.raises(HTTPException):
        store.authenticate(token)
    with pytest.raises(HTTPException):
        store.authenticate('consumer-token')
    expired = store.login('reception@example.test', 'a-long-demo-password', lifetime=-1)
    with pytest.raises(HTTPException):
        store.authenticate(expired)

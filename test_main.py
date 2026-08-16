from fastapi.testclient import TestClient

from checker import check_email, validate_format
from main import app

client = TestClient(app)

HEADERS = {"X-API-Key": "demo-free"}


def test_validate_format_valid():
    assert validate_format("jane@example.com")
    assert validate_format("a.b+c-d@sub.example.co.uk")


def test_validate_format_invalid():
    assert not validate_format("not-an-email")
    assert not validate_format("missing@tld")
    assert not validate_format("@example.com")
    assert not validate_format("jane@.com")
    assert not validate_format("")


def test_check_email_bad_format():
    result = check_email("garbage")
    assert result["format_valid"] is False
    assert result["deliverability"] == "invalid"


def test_check_email_valid_domain(monkeypatch):
    monkeypatch.setattr(
        "checker.lookup_mx",
        lambda domain: [
            {"host": "mx1.example.com", "priority": 10},
            {"host": "mx2.example.com", "priority": 20},
        ],
    )
    result = check_email("jane@example.com")
    assert result["format_valid"] is True
    assert result["mx_available"] is True
    assert result["deliverability"] == "good"
    assert result["mx_records"][0]["host"] == "mx1.example.com"


def test_check_email_no_mx(monkeypatch):
    monkeypatch.setattr("checker.lookup_mx", lambda domain: [])
    result = check_email("jane@example.com")
    assert result["format_valid"] is True
    assert result["mx_available"] is False
    assert result["deliverability"] == "unknown"


def test_check_endpoint():
    response = client.get("/api/check", params={"email": "test@gmail.com"}, headers=HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@gmail.com"
    assert data["format_valid"] is True
    assert data["domain"] == "gmail.com"


def test_check_requires_key():
    response = client.get("/api/check", params={"email": "test@gmail.com"})
    assert response.status_code == 401


def test_quota_endpoint():
    response = client.get("/api/quota", headers=HEADERS)
    assert response.status_code == 200
    assert response.json()["tier"] == "free"

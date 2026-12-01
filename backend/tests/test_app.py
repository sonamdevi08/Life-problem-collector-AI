"""
Basic tests for the Life Problem Collector AI backend.

Run:
    cd backend
    pytest
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.app_context():
        db.create_all()
        from models import seed_categories
        seed_categories()

    with app.test_client() as client:
        yield client

    with app.app_context():
        db.drop_all()


def test_health_check(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_get_categories(client):
    resp = client.get("/api/categories")
    assert resp.status_code == 200
    categories = resp.get_json()
    assert len(categories) == 10
    names = [c["name"] for c in categories]
    assert "Transport" in names


def test_register_and_login(client):
    reg = client.post("/api/register", json={
        "user_id": "u1", "name": "Test User", "age": 25, "gender": "Male",
        "mobile": "9999999999", "email": "test@example.com", "password": "secret123",
    })
    assert reg.status_code == 201

    # duplicate user_id should fail
    dup = client.post("/api/register", json={
        "user_id": "u1", "name": "Another", "age": 30, "gender": "Female",
        "mobile": "8888888888", "email": "another@example.com", "password": "pass",
    })
    assert dup.status_code == 409

    login = client.post("/api/login", json={"identifier": "u1", "password": "secret123"})
    assert login.status_code == 200
    assert "token" in login.get_json()

    bad_login = client.post("/api/login", json={"identifier": "u1", "password": "wrong"})
    assert bad_login.status_code == 401


def test_submit_problem_requires_auth(client):
    resp = client.post("/api/problems", json={"title": "Test", "desc": "Bus roz late aati hai"})
    assert resp.status_code == 401


def test_search_problems_empty(client):
    resp = client.get("/api/problems/search?keyword=bus")
    assert resp.status_code == 200
    assert resp.get_json() == []

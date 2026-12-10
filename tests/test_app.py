from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def restore_activities():
    original = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


@pytest.fixture
def client():
    return TestClient(app)


def test_signup_and_duplicate_signup(client):
    email = "student@mergington.edu"

    first = client.post("/activities/Chess Club/signup", params={"email": email})
    duplicate = client.post("/activities/Chess Club/signup", params={"email": email})

    assert first.status_code == 200
    assert email in activities["Chess Club"]["participants"]
    assert duplicate.status_code == 400
    assert duplicate.json()["detail"] == "Student is already signed up"


def test_unregister_participant(client):
    email = "michael@mergington.edu"

    response = client.delete(
        f"/activities/Chess Club/participants/{email}"
    )

    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_unknown_participant(client):
    response = client.delete(
        "/activities/Chess Club/participants/unknown@mergington.edu"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"


def test_unknown_activity(client):
    signup = client.post(
        "/activities/Unknown/signup",
        params={"email": "student@mergington.edu"},
    )
    unregister = client.delete(
        "/activities/Unknown/participants/student@mergington.edu"
    )

    assert signup.status_code == 404
    assert unregister.status_code == 404

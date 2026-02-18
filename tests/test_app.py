import copy
import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Restore the in-memory `activities` dict after each test."""
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_root_redirect():
    resp = client.get("/", follow_redirects=False)
    assert resp.status_code == 307
    assert resp.headers["location"].endswith("/static/index.html")


def test_get_activities():
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data


def test_signup_success():
    activity = "Soccer Team"
    email = "new.student@example.com"

    resp = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert resp.status_code == 200
    assert resp.json()["message"] == f"Signed up {email} for {activity}"
    assert email in activities[activity]["participants"]


def test_signup_duplicate():
    activity = "Chess Club"
    email = "michael@mergington.edu"  # already enrolled in fixtures

    # duplicate signup should return 400
    resp = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Student already signed up"


def test_signup_activity_not_found():
    resp = client.post("/activities/NotAnActivity/signup", params={"email": "a@b.com"})
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Activity not found"


def test_remove_participant_success():
    activity = "Gym Class"
    email = "john@mergington.edu"  # present in fixtures

    resp = client.delete(f"/activities/{activity}/participants", params={"email": email})
    assert resp.status_code == 200
    assert resp.json()["message"] == f"Unregistered {email} from {activity}"
    assert email not in activities[activity]["participants"]


def test_remove_participant_not_found():
    activity = "Gym Class"
    email = "not.exists@example.com"

    resp = client.delete(f"/activities/{activity}/participants", params={"email": email})
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Participant not found"


def test_remove_activity_not_found():
    resp = client.delete("/activities/DoesNotExist/participants", params={"email": "a@b.com"})
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Activity not found"

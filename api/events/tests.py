from django.test import TestCase
import pytest
from django.test import Client
from events.models import Event
from unittest.mock import patch

@pytest.fixture
def api_client():
    return Client()

@pytest.mark.django_db
def test_event_list_returns_all_events(api_client):
    # Create test data
    Event.objects.create(
        usgs_id="test001", magnitude=5.0, place="Test Place",
        time="2024-01-01T00:00:00Z", longitude=0.0, latitude=0.0,
        detail_url="https://example.com",
    )

    response = api_client.get("/api/events/")

    assert response.status_code == 200
    data = response.json()
    assert len(data["events"]) == 1
    assert data["events"][0]["magnitude"] == 5.0 

@pytest.mark.django_db
@patch("events.views.fetch_live_earthquakes")
def test_live_returns_data(mock_fetch, api_client):
    mock_fetch.return_value = [{"id": "test", "magnitude": 5.0, "place": "Test"}]

    response = api_client.get("/api/earthquakes/live/")

    assert response.status_code == 200
    assert len(response.json()["earthquakes"]) == 1

# Need to write tests for 5 GET requests.
class TestEventAPI(TestCase):
        
    #GET /api/events/<usgs_id>/ returns the correct event
    def test_returns_correct_event(api_client):
        event_test002 = Event.objects.create(
            usgs_id="test002", magnitude=4.5, place="Detail Place",
            time="2024-01-02T00:00:00Z", longitude=1.0, latitude=1.0,
            detail_url="https://example.com/detail",
        )

        response = api_client.get(f"/api/events/{event_test002.usgs_id}/")

        assert response.status_code == 200
        data = response.json()
        assert data["event"]["id"] == "test002"
        assert data["event"]["magnitude"] == 4.5

    #GET /api/events/<usgs_id>/ returns 404 for missing events
    def test_returns_404_for_missing_event(api_client):
        response = api_client.get("/api/events/nonexistent_id/")

        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"] == "Event not found"

    #GET /api/earthquakes/live/ returns data (mocked)
    def test_live_returns_data(mock_fetch, api_client):
        mock_fetch.return_value = [{"id": "1224", "magnitude": 5.0, "place": "California"}]

        response = api_client.get("/api/earthquakes/live/")

        assert response.status_code == 200
        assert len(response.json()["earthquakes"]) == 1

    #GET /api/earthquakes/live/ returns 503 on USGS failure (mocked with side_effect)
    @patch("events.views.fetch_live_earthquakes")
    def test_live_returns_503_on_usgs_failure(mock_fetch, api_client):
        mock_fetch.side_effect = Exception("USGS API error")

        response = api_client.get("/api/earthquakes/live/")

        assert response.status_code == 503
        data = response.json()
        assert "error" in data
        assert "USGS API error" in data["error"]

    {
      "id": 4,
      "event_id": "us7000m9g4",
      "date": "2024-05-01",
      "notes": "Hualien city showed significant damage to older buildings. The tilted residential tower near the train station is striking. Taiwan's building codes clearly saved lives — newer structures held up remarkably well.",
      "transport": "plane"
    }
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_jobs_returns_array_sorted_newest_first():
    response = client.get("/jobs")
    assert response.status_code == 200
    jobs = response.json()
    assert isinstance(jobs, list) and jobs
    dates = [j["posted_on"] for j in jobs]
    assert dates == sorted(dates, reverse=True)


def test_jobs_city_and_query_filters():
    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert response.status_code == 200
    jobs = response.json()
    assert jobs
    assert all(j["city"] == "Pune" for j in jobs)
    assert all("analyst" in j["title"].lower() for j in jobs)


def test_jobs_fresher_only_false_returns_more():
    fresher = client.get("/jobs").json()
    everyone = client.get("/jobs", params={"fresher_only": "false"}).json()
    assert len(everyone) > len(fresher)

from app import app

client = app.test_client()


def test_jobs_endpoint_filters_and_sorts():
    r = client.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, list)
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)


def test_endpoint_no_params_and_fresher_flag():
    assert len(client.get("/jobs?fresher_only=false").get_json()) > len(client.get("/jobs").get_json())

def test_health_check(client) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_upload_page_is_available(client) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Talk to Tale" in response.text
    assert "Transcript Review" in response.text

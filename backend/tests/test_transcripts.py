def test_create_transcript_returns_not_implemented(client) -> None:
    response = client.post(
        "/api/v1/transcripts/",
        files={"audio_file": ("sample.wav", b"fake-audio-content", "audio/wav")},
    )

    assert response.status_code == 501
    assert "not implemented yet" in response.json()["detail"].lower()

import platform


def test_version_defaults_to_dev(monkeypatch, client):
    monkeypatch.delenv("APP_VERSION", raising=False)

    response = client.get("/version")

    assert response.status_code == 200
    assert response.get_json() == {
        "app": "package-info",
        "version": "dev",
        "python": platform.python_version(),
    }


def test_version_reads_env_variable(monkeypatch, client):
    monkeypatch.setenv("APP_VERSION", "1.2.3")

    response = client.get("/version")

    assert response.status_code == 200
    assert response.get_json()["version"] == "1.2.3"
# tests/test_package.py
# Tests for the GET /package/<name> endpoint.
# We never call the real PyPI here. The "responses" library
# pretends to be PyPI and returns whatever we tell it to.

import requests
import responses

# The address our app calls when we ask about "flask"
PYPI_FLASK_URL = "https://pypi.org/pypi/flask/json"


# ------------------------------------------------------------
# Test 1: PyPI knows the package -> our app returns 200
# ------------------------------------------------------------
@responses.activate
def test_package_success(client):
    # Step 1: tell the fake PyPI what to answer
    fake_pypi_answer = {
        "info": {
            "name": "Flask",
            "version": "3.1.0",
            "summary": "A simple web framework",
            "license": "BSD-3-Clause",
        }
    }
    responses.add(
        responses.GET,
        PYPI_FLASK_URL,
        json=fake_pypi_answer,
        status=200,
    )

    # Step 2: call our own app
    response = client.get("/package/flask")

    # Step 3: check the status code
    assert response.status_code == 200

    # Step 4: check the JSON our app returned
    data = response.get_json()
    assert data["name"] == "Flask"
    assert data["latest_version"] == "3.1.0"
    assert data["summary"] == "A simple web framework"
    assert data["license"] == "BSD-3-Clause"


# ------------------------------------------------------------
# Test 2: PyPI does not know the package -> our app returns 404
# ------------------------------------------------------------
@responses.activate
def test_package_not_found(client):
    # Step 1: the fake PyPI says "404 Not Found"
    unknown_package_url = "https://pypi.org/pypi/no-such-package-xyz/json"
    responses.add(
        responses.GET,
        unknown_package_url,
        json={"message": "Not Found"},
        status=404,
    )

    # Step 2: call our own app
    response = client.get("/package/no-such-package-xyz")

    # Step 3: check the status code
    assert response.status_code == 404

    # Step 4: check the error message
    data = response.get_json()
    assert data["error"] == "package not found"


# ------------------------------------------------------------
# Test 3: PyPI is too slow (timeout) -> our app returns 502
# ------------------------------------------------------------
@responses.activate
def test_package_upstream_timeout(client):
    # Step 1: instead of an answer, the fake PyPI raises a Timeout error
    responses.add(
        responses.GET,
        PYPI_FLASK_URL,
        body=requests.exceptions.Timeout(),
    )

    # Step 2: call our own app
    response = client.get("/package/flask")

    # Step 3: check the status code
    assert response.status_code == 502

    # Step 4: check the error message
    data = response.get_json()
    assert data["error"] == "upstream unavailable"
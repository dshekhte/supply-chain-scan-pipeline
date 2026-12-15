import requests


class PackageNotFound(Exception):
    pass


class UpstreamError(Exception):
    pass


def get_package_info(name):
    url = "https://pypi.org/pypi/" + name + "/json"

    # send request to pypi
    try:
        response = requests.get(url, timeout=5)
    except requests.exceptions.Timeout as e:
        raise UpstreamError("pypi timeout") from e
    except requests.exceptions.RequestException as e:
        raise UpstreamError("could not connect to pypi") from e

    # check if package exists
    if response.status_code == 404:
        raise PackageNotFound("package " + name + " not found")

    if response.status_code != 200:
        raise UpstreamError("pypi error, status code: " + str(response.status_code))

    try:
        data = response.json()
    except ValueError as e:
        raise UpstreamError("bad json from pypi") from e

    info = data["info"]

    # newer packages use "license_expression", older ones use "license"
    license_name = info.get("license_expression") or info.get("license")

    return {
        "name": info["name"],
        "latest_version": info["version"],
        "summary": info.get("summary"),
        "license": license_name,
    }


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
    except requests.exceptions.Timeout:
        raise UpstreamError("pypi timeout")
    except requests.exceptions.RequestException:
        raise UpstreamError("could not connect to pypi")

    # check if package exists
    if response.status_code == 404:
        raise PackageNotFound("package " + name + " not found")

    if response.status_code != 200:
        raise UpstreamError("pypi error, status code: " + str(response.status_code))

    try:
        data = response.json()
    except ValueError:
        raise UpstreamError("bad json from pypi")

    info = data["info"]
    return {
        "name": info["name"],
        "latest_version": info["version"],
        "summary": info.get("summary"),
        "license": info.get("license"),
    }
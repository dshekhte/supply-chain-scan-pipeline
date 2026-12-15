import os
import platform

from flask import Flask, abort, jsonify, request

from app.parser import parse_yaml
from app.pypi_client import PackageNotFound, UpstreamError, get_package_info

MAX_BODY_SIZE = 64 * 1024  # 64 KB

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_BODY_SIZE


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/version")
def version() -> dict:
    return {
        "app": "package-info",
        "version": os.getenv("APP_VERSION", "dev"),
        "python": platform.python_version(),
    }


@app.get("/package/<name>")
def package(name: str):
    try:
        data = get_package_info(name)
    except PackageNotFound:
        return {"error": "package not found"}, 404
    except UpstreamError:
        return {"error": "upstream unavailable"}, 502
    return jsonify(data)


@app.route("/parse-yaml", methods=["POST"])
def parse_yaml_endpoint():
    # Check the size ourselves: old Werkzeug (2.0.x) does not apply
    # MAX_CONTENT_LENGTH when the body is read with get_data().
    if request.content_length is not None and request.content_length > MAX_BODY_SIZE:
        abort(413)

    try:
        data = parse_yaml(request.get_data(as_text=True))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(data)


@app.errorhandler(413)
def payload_too_large(error):
    return {"error": "payload too large"}, 413



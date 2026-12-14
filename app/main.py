import os
import platform

from flask import Flask, jsonify, request

from app.parser import parse_yaml
from app.pypi_client import PackageNotFound, UpstreamError, get_package_info

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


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
    try:
        data = parse_yaml(request.get_data(as_text=True))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(data)


@app.errorhandler(413)
def payload_too_large(error):
    return {"error": "payload too large"}, 413


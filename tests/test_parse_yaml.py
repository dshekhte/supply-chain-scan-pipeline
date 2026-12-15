
import pytest

from app.parser import parse_yaml

# Normal cases

def test_simple_yaml():
    text = "name: requests\nversion: 2.32.0"
    result = parse_yaml(text)
    assert result == {"name": "requests", "version": "2.32.0"}


def test_nested_yaml():
    text = """
pipeline:
  steps:
    - fetch
    - parse
  retries: 3
"""
    result = parse_yaml(text)
    assert result["pipeline"]["steps"] == ["fetch", "parse"]
    assert result["pipeline"]["retries"] == 3


def test_number_value():
    result = parse_yaml("count: 10")
    assert result["count"] == 10


def test_boolean_value():
    result = parse_yaml("enabled: true")
    assert result["enabled"] is True


def test_null_value():
    result = parse_yaml("value: null")
    assert result["value"] is None


# Empty input

def test_empty_string():
    result = parse_yaml("")
    assert result == {}


def test_only_comment():
    result = parse_yaml("# just a comment")
    assert result == {}


# Bad input

def test_broken_yaml():
    with pytest.raises(ValueError):
        parse_yaml("key: [unclosed")


def test_list_instead_of_dict():
    with pytest.raises(ValueError):
        parse_yaml("- a\n- b")


def test_plain_string_instead_of_dict():
    with pytest.raises(ValueError):
        parse_yaml("just a string")


# Security: dangerous Python code in YAML must not run

def test_python_code_is_not_executed():
    with pytest.raises(ValueError):
        parse_yaml("!!python/object/apply:os.system ['echo hacked']")

def test_parse_yaml_endpoint_ok(client):
            response = client.post("/parse-yaml", data="name: flask")
            assert response.status_code == 200
            assert response.get_json() == {"name": "flask"}

def test_parse_yaml_endpoint_bad_input(client):
            response = client.post("/parse-yaml", data="- a\n- b")
            assert response.status_code == 400
            assert "error" in response.get_json()

def test_parse_yaml_endpoint_too_large(client):
    big_body = "a: " + "x" * 70000
    response = client.post("/parse-yaml", data=big_body)
    assert response.status_code == 413
import pytest

from agent.storage import load_json, save_json


def test_load_missing_returns_default(tmp_path):
    assert load_json(tmp_path / "missing.json", {"a": 1}) == {"a": 1}


def test_load_empty_returns_default(tmp_path):
    p = tmp_path / "empty.json"
    p.write_text("", encoding="utf-8")
    assert load_json(p, []) == []


def test_load_broken_json_raises(tmp_path):
    p = tmp_path / "broken.json"
    p.write_text("{bad", encoding="utf-8")
    with pytest.raises(ValueError) as err:
        load_json(p, {})
    assert str(p) in str(err.value)


def test_save_then_load_returns_same_data(tmp_path):
    p = tmp_path / "nested" / "data.json"
    data = {"jobs": [{"title": "SWE"}], "ok": True}
    save_json(p, data)
    assert load_json(p, None) == data


def test_unknown_command_fails():
    from main import main

    with pytest.raises(SystemExit) as err:
        main(["nope"])
    assert err.value.code != 0
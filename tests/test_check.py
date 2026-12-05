import json

from check import append_history, check_site, read_sites


def test_invalid_url_is_down():
    result = check_site("not-a-url", timeout=1)
    assert result["status"] == "DOWN"
    assert result["code"] is None


def test_read_sites_skips_blank_lines(tmp_path):
    sites = tmp_path / "sites.txt"
    sites.write_text("https://a.com\n\n   \nhttps://b.com\n")
    assert read_sites(sites) == ["https://a.com", "https://b.com"]


def test_history_is_appended(tmp_path):
    path = tmp_path / "results" / "history.json"
    append_history([{"site": "a"}], path)
    append_history([{"site": "b"}], path)
    assert [r["site"] for r in json.loads(path.read_text())] == ["a", "b"]


def test_corrupted_history_does_not_crash(tmp_path):
    path = tmp_path / "history.json"
    path.write_text("{broken")
    append_history([{"site": "a"}], path)
    assert json.loads(path.read_text()) == [{"site": "a"}]

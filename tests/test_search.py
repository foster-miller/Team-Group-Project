# here goes uhm
from features.search import (
    build_search_url,
    clear_history,
    load_history,
    perform_search,
    save_search,
)


def test_build_search_url_encodes_spaces_and_strips_edges():
    # to make sure leading and trailing spaces are removed and inner spaces become '+'
    url = build_search_url("  python csv module  ")
    assert url == "https://www.google.com/search?q=python+csv+module"


def test_save_and_load_history_creates_file_and_appends(tmp_path):
    # to use pytest's temporary folder so our real data/search_history.csv stays untouched
    test_file = str(tmp_path / "search_history.csv")

    # save two searches and make sure both come back in order
    save_search("first query", "https://www.google.com/search?q=first+query", filepath=test_file)
    save_search("second query", "https://www.google.com/search?q=second+query", filepath=test_file)

    history = load_history(filepath=test_file)
    assert len(history) == 2
    assert history[0]["query"] == "first query"
    assert history[1]["query"] == "second query"
    assert history[0]["timestamp"] != ""


def test_load_history_returns_empty_list_when_file_missing(tmp_path):
    # pointing at a file that doesn't exist yet should return an empty list instead of crashing
    missing_file = str(tmp_path / "does_not_exist.csv")
    assert load_history(filepath=missing_file) == []


def test_clear_history_wipes_rows_but_keeps_headers(tmp_path):
    test_file = str(tmp_path / "search_history.csv")

    save_search("temp query", "https://www.google.com/search?q=temp+query", filepath=test_file)
    assert len(load_history(filepath=test_file)) == 1

    # clear the rows and confirm load_history now gives back an empty list
    clear_history(filepath=test_file)
    assert load_history(filepath=test_file) == []


def test_perform_search_saves_without_opening_browser(tmp_path):
    test_file = str(tmp_path / "search_history.csv")

    # pass open_browser=False so running pytest doesn't spam browser tabs
    url = perform_search("pytest tmp_path", filepath=test_file, open_browser=False)

    assert url == "https://www.google.com/search?q=pytest+tmp_path"
    history = load_history(filepath=test_file)
    assert len(history) == 1
    assert history[0]["url"] == url
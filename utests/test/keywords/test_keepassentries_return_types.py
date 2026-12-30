from types import SimpleNamespace
from typing import List, Optional, Union, get_type_hints

import pytest
from pykeepass import create_database
from pykeepass.entry import Entry

from KeePassLibrary.keywords.keepassentries import KeePassEntries


@pytest.fixture(scope="module")
def entries(tmp_path_factory):
    database = create_database(
        tmp_path_factory.mktemp("entries") / "synthetic.kdbx",
        password="synthetic-test",
    )
    group = database.add_group(database.root_group, "group")
    database.add_entry(group, "example", "tester", "synthetic")
    return KeePassEntries(SimpleNamespace(database=database))


@pytest.mark.parametrize("first", [False, True, None])
def test_path_returns_single_entry_or_none(entries, first):
    result = entries.get_entries_by_path("group/example", first=first)
    assert isinstance(result, Entry)
    assert result.title == "example"
    assert entries.get_entries_by_path("group/absent", first=first) is None


def test_search_returns_list_or_single_entry(entries):
    result = entries.get_entries_by_title("example")
    assert isinstance(result, list)
    assert len(result) == 1
    assert isinstance(result[0], Entry)
    assert isinstance(entries.get_entries_by_title("example", first=True), Entry)
    assert entries.get_entries_by_title("absent") == []
    assert entries.get_entries_by_title("absent", first=True) is None
    assert all(isinstance(entry, Entry) for entry in entries.get_entries_all())


@pytest.mark.parametrize("method", [
    "get_entries", "get_entries_by_title", "get_entries_by_username",
    "get_entries_by_password", "get_entries_by_url", "get_entries_by_notes",
    "get_entries_by_uuid", "get_entries_by_string",
])
def test_search_return_annotation(method):
    assert get_type_hints(getattr(KeePassEntries, method))["return"] == Union[List[Entry], Entry, None]


def test_path_return_annotation():
    assert get_type_hints(KeePassEntries.get_entries_by_path)["return"] == Optional[Entry]


def test_all_return_annotation():
    assert get_type_hints(KeePassEntries.get_entries_all)["return"] == List[Entry]

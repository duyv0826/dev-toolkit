from datetime import datetime, timedelta
from pathlib import Path

from dev_toolkit import (
    calculate_hash,
    chunk_list,
    clean_text,
    count_words,
    extract_emails,
    extract_urls,
    find_files,
    flatten_dict,
    format_size,
    get_date_range,
    get_file_info,
    load_json,
    pretty_json,
    remove_duplicates,
    save_json,
    time_ago,
)


def test_file_helpers(tmp_path: Path):
    sample = tmp_path / "hello.txt"
    sample.write_text("hello world", encoding="utf-8")

    info = get_file_info(str(sample))
    assert info["name"] == "hello.txt"
    assert info["size"] == 11
    assert info["is_file"] is True
    assert info["extension"] == ".txt"

    missing = get_file_info(str(tmp_path / "missing.txt"))
    assert "error" in missing

    assert format_size(500) == "500.00 B"
    assert format_size(2048) == "2.00 KB"
    assert calculate_hash(str(sample), "md5") == "5eb63bbbe01eeed093cb22bb8f5acdc3"

    nested = tmp_path / "sub"
    nested.mkdir()
    (nested / "a.py").write_text("x = 1", encoding="utf-8")
    py_files = find_files(str(tmp_path), "*.py")
    assert len(py_files) == 1
    assert py_files[0].endswith("a.py")


def test_text_helpers():
    text = "  Hello\r\n\r\n\r\nWorld\t  test@example.com  https://example.com/a?x=1  "
    assert clean_text(text) == "Hello\n\nWorld test@example.com https://example.com/a?x=1"
    assert extract_emails(text) == ["test@example.com"]
    assert extract_urls(text) == ["https://example.com/a?x=1"]

    freq = count_words("Hello hello 世界 世界 世界")
    assert freq["hello"] == 2
    assert freq["世界"] == 3


def test_time_and_data_helpers():
    now = datetime.now()
    assert time_ago(now - timedelta(seconds=10)) == "刚刚"
    assert time_ago(now - timedelta(minutes=5)) == "5 分钟前"
    assert time_ago(now - timedelta(hours=2)) == "2 小时前"
    assert time_ago(now - timedelta(days=3)) == "3 天前"

    start, end = get_date_range(7)
    assert 6.9 < (end - start).total_seconds() / 86400 < 7.1

    assert flatten_dict({"a": {"b": {"c": 1}}, "d": 2}) == {"a.b.c": 1, "d": 2}
    assert chunk_list([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert remove_duplicates([1, 2, 2, 3, 1, 4]) == [1, 2, 3, 4]


def test_json_helpers(tmp_path: Path):
    data = {"name": "测试", "items": [1, 2]}
    text = pretty_json(data)
    assert '"测试"' in text

    target = tmp_path / "data.json"
    save_json(data, str(target))
    assert load_json(str(target)) == data

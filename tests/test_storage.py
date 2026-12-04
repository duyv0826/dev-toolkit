from pathlib import Path
import pytest

from dev_toolkit import (
    Config,
    Database,
    csv_to_json,
    filter_csv,
    json_to_csv,
    read_csv,
    write_csv,
)


def test_database_crud():
    with Database(":memory:") as db:
        db.create_table(
            "users",
            {
                "id": "INTEGER PRIMARY KEY AUTOINCREMENT",
                "name": "TEXT NOT NULL",
                "age": "INTEGER",
            },
        )
        assert db.table_exists("users") is True
        assert db.table_exists("missing") is False

        row_id = db.insert("users", {"name": "张三", "age": 25})
        assert row_id == 1
        db.insert("users", {"name": "李四", "age": 30})

        rows = db.query("SELECT * FROM users ORDER BY id")
        assert len(rows) == 2

        updated = db.update("users", {"age": 26}, "name=?", ("张三",))
        assert updated == 1
        assert db.query_one("SELECT age FROM users WHERE name=?", ("张三",))["age"] == 26

        deleted = db.delete("users", "name=?", ("李四",))
        assert deleted == 1
        assert len(db.query("SELECT * FROM users")) == 1

        with pytest.raises(ValueError):
            db.insert("users; DROP TABLE users", {"name": "x"})


def test_csv_helpers(tmp_path: Path):
    csv_file = tmp_path / "users.csv"
    rows = [
        {"id": "1", "name": "Alice", "age": "25"},
        {"id": "2", "name": "Bob", "age": "32"},
    ]
    write_csv(str(csv_file), rows)
    assert read_csv(str(csv_file)) == rows

    filtered = tmp_path / "filtered.csv"
    kept = filter_csv(str(csv_file), str(filtered), lambda r: int(r["age"]) >= 30)
    assert kept == 1
    assert read_csv(str(filtered))[0]["name"] == "Bob"

    json_file = tmp_path / "users.json"
    csv_to_json(str(csv_file), str(json_file))
    roundtrip_csv = tmp_path / "roundtrip.csv"
    json_to_csv(str(json_file), str(roundtrip_csv))
    assert read_csv(str(roundtrip_csv)) == rows


def test_config_manager(tmp_path: Path):
    cfg_path = tmp_path / "nested" / "config.json"
    cfg = Config(str(cfg_path))
    cfg.create_default({"app": {"name": "MyApp", "version": "1.0.0"}})

    assert cfg.has("app.name") is True
    assert cfg.get("app.name") == "MyApp"
    assert cfg.get("missing.key", "fallback") == "fallback"

    cfg.set("database.host", "localhost")
    reloaded = Config(str(cfg_path))
    assert reloaded.get("database.host") == "localhost"

    reloaded.delete("database.host")
    assert reloaded.has("database.host") is False

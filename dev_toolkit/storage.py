"""SQLite 数据库、CSV 数据与 JSON 配置管理工具。"""

import csv
import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .core import load_json, save_json

_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _validate_identifier(name: str) -> str:
    if not _IDENTIFIER_RE.match(name):
        raise ValueError(f"非法 SQL 标识符: {name!r}")
    return name


class Database:
    """SQLite 数据库操作辅助类。"""

    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.connect()

    def connect(self) -> sqlite3.Connection:
        """连接数据库。"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        return self.conn

    def close(self) -> None:
        """关闭数据库连接。"""
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def _require_conn(self) -> sqlite3.Connection:
        if self.conn is None:
            raise RuntimeError("数据库连接已关闭")
        return self.conn

    def execute(self, sql: str, params: Optional[Tuple[Any, ...]] = None) -> sqlite3.Cursor:
        """执行 SQL 语句（INSERT/UPDATE/DELETE/DDL）。"""
        conn = self._require_conn()
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        conn.commit()
        return cursor

    def query(self, sql: str, params: Optional[Tuple[Any, ...]] = None) -> List[Dict[str, Any]]:
        """执行查询，返回字典列表。"""
        conn = self._require_conn()
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        return [dict(row) for row in cursor.fetchall()]

    def query_one(
        self, sql: str, params: Optional[Tuple[Any, ...]] = None
    ) -> Optional[Dict[str, Any]]:
        """执行查询，返回单条记录。"""
        conn = self._require_conn()
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        row = cursor.fetchone()
        return dict(row) if row else None

    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """插入一条记录，返回插入的行 ID。"""
        if not data:
            raise ValueError("插入数据不能为空")
        safe_table = _validate_identifier(table)
        safe_keys = [_validate_identifier(k) for k in data.keys()]
        keys = ", ".join(safe_keys)
        placeholders = ", ".join("?" for _ in safe_keys)
        sql = f"INSERT INTO {safe_table} ({keys}) VALUES ({placeholders})"
        cursor = self.execute(sql, tuple(data.values()))
        return cursor.lastrowid or 0

    def update(
        self,
        table: str,
        data: Dict[str, Any],
        where: str,
        where_params: Optional[Tuple[Any, ...]] = None,
    ) -> int:
        """更新记录，返回受影响的行数。"""
        if not data:
            raise ValueError("更新数据不能为空")
        safe_table = _validate_identifier(table)
        set_clause = ", ".join(f"{_validate_identifier(k)}=?" for k in data.keys())
        sql = f"UPDATE {safe_table} SET {set_clause} WHERE {where}"
        params = tuple(data.values()) + (where_params or ())
        cursor = self.execute(sql, params)
        return cursor.rowcount

    def delete(
        self, table: str, where: str, where_params: Optional[Tuple[Any, ...]] = None
    ) -> int:
        """删除记录，返回受影响的行数。"""
        safe_table = _validate_identifier(table)
        sql = f"DELETE FROM {safe_table} WHERE {where}"
        cursor = self.execute(sql, where_params)
        return cursor.rowcount

    def create_table(self, table_name: str, columns: Dict[str, str]) -> None:
        """创建表。columns 格式: {"id": "INTEGER PRIMARY KEY", "name": "TEXT NOT NULL"}"""
        safe_table = _validate_identifier(table_name)
        cols = ", ".join(
            f"{_validate_identifier(name)} {col_type}" for name, col_type in columns.items()
        )
        sql = f"CREATE TABLE IF NOT EXISTS {safe_table} ({cols})"
        self.execute(sql)

    def table_exists(self, table_name: str) -> bool:
        """检查表是否存在。"""
        result = self.query_one(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,),
        )
        return result is not None


# ============ CSV 处理 ============

def read_csv(file_path: str, delimiter: str = ",") -> List[Dict[str, str]]:
    """读取 CSV 文件，返回字典列表。"""
    with open(file_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        return [dict(row) for row in reader]


def write_csv(file_path: str, data: List[Dict[str, Any]], delimiter: str = ",") -> None:
    """将字典列表写入 CSV 文件。"""
    if not data:
        return
    fieldnames = list(data[0].keys())
    with open(file_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(data)


def csv_to_json(csv_path: str, json_path: str) -> None:
    """将 CSV 转换为 JSON。"""
    save_json(read_csv(csv_path), json_path)


def json_to_csv(json_path: str, csv_path: str) -> None:
    """将 JSON 转换为 CSV。"""
    data = load_json(json_path)
    if isinstance(data, list) and data:
        write_csv(csv_path, data)


def filter_csv(
    input_path: str, output_path: str, filter_func: Callable[[Dict[str, str]], bool]
) -> int:
    """过滤 CSV 数据，返回保留的记录数。"""
    data = read_csv(input_path)
    filtered = [row for row in data if filter_func(row)]
    write_csv(output_path, filtered)
    return len(filtered)


# ============ 配置文件管理 ============

class Config:
    """JSON 配置文件管理器（支持点号路径读写）。"""

    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self.load()

    def load(self) -> Dict[str, Any]:
        """加载配置文件。"""
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        return self.config

    def save(self) -> None:
        """保存配置文件。"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项（支持点号路径，如 'database.host'）。"""
        keys = key.split(".")
        value: Any = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """设置配置项（支持点号路径）。"""
        keys = key.split(".")
        d = self.config
        for k in keys[:-1]:
            if k not in d or not isinstance(d[k], dict):
                d[k] = {}
            d = d[k]
        d[keys[-1]] = value
        self.save()

    def delete(self, key: str) -> None:
        """删除配置项。"""
        keys = key.split(".")
        d = self.config
        for k in keys[:-1]:
            if isinstance(d, dict) and k in d:
                d = d[k]
            else:
                return
        if isinstance(d, dict) and keys[-1] in d:
            del d[keys[-1]]
            self.save()

    def has(self, key: str) -> bool:
        """检查配置项是否存在。"""
        return self.get(key) is not None

    def create_default(self, defaults: Dict[str, Any]) -> None:
        """如果配置文件不存在，则写入默认配置。"""
        if not self.config_path.exists():
            self.config = defaults
            self.save()

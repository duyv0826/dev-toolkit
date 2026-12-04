"""文件、文本、时间、数据、JSON 处理工具。"""
import re
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter
from typing import List, Dict, Any


# ============ 文件处理 ============

def get_file_info(file_path: str) -> Dict[str, Any]:
    """获取文件的基本信息。"""
    path = Path(file_path)
    if not path.exists():
        return {"error": "文件不存在"}

    stat = path.stat()
    return {
        "name": path.name,
        "size": stat.st_size,
        "size_human": format_size(stat.st_size),
        "created": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
        "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
        "extension": path.suffix,
        "is_file": path.is_file(),
        "is_dir": path.is_dir(),
    }


def format_size(size_bytes: int) -> str:
    """将字节数转换为人类可读格式。"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def find_files(directory: str, pattern: str = "*") -> List[str]:
    """递归查找匹配模式的文件。"""
    path = Path(directory)
    return [str(f) for f in path.rglob(pattern) if f.is_file()]


def calculate_hash(file_path: str, algorithm: str = "md5") -> str:
    """计算文件的哈希值。"""
    hash_func = hashlib.new(algorithm)
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_func.update(chunk)
    return hash_func.hexdigest()


# ============ 文本处理 ============

def count_words(text: str) -> Dict[str, int]:
    """统计文本中的词频（简单中英文分词）。"""
    words = re.findall(r"[\u4e00-\u9fa5]+|[a-zA-Z]+", text.lower())
    return dict(Counter(words).most_common(20))


def extract_emails(text: str) -> List[str]:
    """从文本中提取所有邮箱地址。"""
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    return re.findall(pattern, text)


def extract_urls(text: str) -> List[str]:
    """从文本中提取所有 URL。"""
    pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    return re.findall(pattern, text)


def clean_text(text: str) -> str:
    """清理文本：去除多余空白、统一换行符。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# ============ 时间处理 ============

def time_ago(dt: datetime) -> str:
    """将时间转换为"多久之前"的格式。"""
    diff = datetime.now() - dt

    if diff.days > 365:
        return f"{diff.days // 365} 年前"
    elif diff.days > 30:
        return f"{diff.days // 30} 个月前"
    elif diff.days > 0:
        return f"{diff.days} 天前"
    elif diff.seconds > 3600:
        return f"{diff.seconds // 3600} 小时前"
    elif diff.seconds > 60:
        return f"{diff.seconds // 60} 分钟前"
    else:
        return "刚刚"


def get_date_range(days: int):
    """获取从今天往前推 N 天的日期范围。"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    return start_date, end_date


# ============ 数据处理 ============

def flatten_dict(d: Dict, parent_key: str = "", sep: str = ".") -> Dict:
    """将嵌套字典扁平化。"""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """将列表分割成指定大小的块。"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def remove_duplicates(lst: List) -> List:
    """去除列表中的重复项，保持原顺序。"""
    seen = set()
    return [x for x in lst if not (x in seen or seen.add(x))]


# ============ JSON 工具 ============

def pretty_json(data: Any, indent: int = 2) -> str:
    """格式化 JSON 输出。"""
    return json.dumps(data, indent=indent, ensure_ascii=False)


def save_json(data: Any, file_path: str) -> None:
    """保存数据为 JSON 文件。"""
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_json(file_path: str) -> Any:
    """加载 JSON 文件。"""
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

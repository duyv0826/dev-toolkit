# dev-toolkit

一个**零第三方依赖**、仅基于 Python 标准库的日常开发工具集，包含文件处理、文本处理、时间与数据转换、校验与加密、性能计时、SQLite 封装、CSV 读写、JSON 配置管理、API 测试辅助与纯 Python PNG 图像工具。

## 特性

- **零依赖**：完全基于 Python 3.9+ 标准库实现
- **模块化设计**：按领域拆分为 `core`、`network`、`security`、`perf`、`storage`、`media` 六个子模块
- **开箱即用**：支持以标准 Python 包形式安装与导入

## 安装

在项目根目录执行可编辑安装（或构建分发包）：

```bash
pip install -e .
```

如需要运行测试：

```bash
pip install -e ".[dev]"
pytest
```

## 快速开始

### 1. 文件、文本与数据处理 (`core`)

```python
from dev_toolkit import clean_text, extract_emails, flatten_dict, chunk_list

print(extract_emails("联系 test@example.com 获取支持"))
print(flatten_dict({"a": {"b": {"c": 1}}, "d": 2}))  # {'a.b.c': 1, 'd': 2}
print(chunk_list([1, 2, 3, 4, 5], 2))                # [[1, 2], [3, 4], [5]]
```

### 2. 数据验证与哈希编码 (`security`)

```python
from dev_toolkit import is_valid_email, is_strong_password, sha256_hash, generate_random_string

assert is_valid_email("user@example.com")
print(is_strong_password("P@ssw0rd!123"))
print(sha256_hash("hello"))
print(generate_random_string(16))
```

### 3. SQLite 与配置管理 (`storage`)

```python
from dev_toolkit import Database, Config

with Database(":memory:") as db:
    db.create_table("users", {"id": "INTEGER PRIMARY KEY AUTOINCREMENT", "name": "TEXT"})
    db.insert("users", {"name": "Alice"})
    print(db.query("SELECT * FROM users"))

cfg = Config("config.json")
cfg.set("database.host", "localhost")
print(cfg.get("database.host"))
```

### 4. 性能分析与重试 (`perf`)

```python
from dev_toolkit import Timer, retry

with Timer("任务耗时"):
    ...

@retry(times=3, delay=0.5)
def unstable_call():
    ...
```

### 5. 网络请求与 API 测试 (`network`)

```python
from dev_toolkit import APITester, build_url

url = build_url("https://api.example.com/search", {"q": "python", "page": 1})
tester = APITester("https://api.example.com")
```

### 6. 纯标准库 PNG 图像工具 (`media`)

```python
from dev_toolkit import create_simple_image, save_image, get_image_info

img = create_simple_image(100, 100, (255, 100, 50))
save_image(img, "orange.png")
print(get_image_info("orange.png"))
```

## 项目结构

```text
dev_toolkit_project/
├── dev_toolkit/
│   ├── __init__.py
│   ├── core.py       # 文件、文本、时间、数据处理、JSON
│   ├── network.py    # HTTP 请求、URL 工具、APITester
│   ├── security.py   # 格式校验、密码强度、哈希与 Base64、安全随机串
│   ├── perf.py       # 装饰器、Timer、Logger
│   ├── storage.py    # SQLite Database、CSV 工具、Config
│   └── media.py      # 纯标准库 PNG 生成与元数据读取
├── tests/
├── pyproject.toml
├── LICENSE
└── README.md
```

## 许可证

本项目采用 [MIT License](LICENSE) 开源。

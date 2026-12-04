"""dev_toolkit - 零依赖 Python 常用开发工具集。"""

from .core import (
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
from .media import create_simple_image, get_image_info, save_image
from .network import APITester, build_url, http_get, is_valid_url
from .perf import Logger, Timer, log_execution_time, retry
from .security import (
    base64_decode,
    base64_encode,
    generate_random_string,
    is_strong_password,
    is_valid_email,
    is_valid_id_card,
    is_valid_phone,
    md5_hash,
    sha256_hash,
    validate_data,
)
from .storage import (
    Config,
    Database,
    csv_to_json,
    filter_csv,
    json_to_csv,
    read_csv,
    write_csv,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # core
    "get_file_info",
    "format_size",
    "find_files",
    "calculate_hash",
    "count_words",
    "extract_emails",
    "extract_urls",
    "clean_text",
    "time_ago",
    "get_date_range",
    "flatten_dict",
    "chunk_list",
    "remove_duplicates",
    "pretty_json",
    "save_json",
    "load_json",
    # network
    "http_get",
    "build_url",
    "is_valid_url",
    "APITester",
    # security
    "is_valid_email",
    "is_valid_phone",
    "is_valid_id_card",
    "is_strong_password",
    "validate_data",
    "md5_hash",
    "sha256_hash",
    "base64_encode",
    "base64_decode",
    "generate_random_string",
    # perf
    "log_execution_time",
    "retry",
    "Timer",
    "Logger",
    # storage
    "Database",
    "read_csv",
    "write_csv",
    "csv_to_json",
    "json_to_csv",
    "filter_csv",
    "Config",
    # media
    "create_simple_image",
    "save_image",
    "get_image_info",
]

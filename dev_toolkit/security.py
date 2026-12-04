"""数据验证与哈希/编码工具。"""

import base64
import hashlib
import re
import secrets
import string
from typing import Any, Dict, List, Optional


# ============ 数据验证 ============

def is_valid_email(email: str) -> bool:
    """验证邮箱格式。"""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def is_valid_phone(phone: str) -> bool:
    """验证中国大陆手机号格式。"""
    pattern = r"^1[3-9]\d{9}$"
    return bool(re.match(pattern, phone))


def is_valid_id_card(id_card: str) -> bool:
    """验证中国大陆 18 位身份证号基础格式。"""
    pattern = (
        r"^[1-9]\d{5}(19|20)\d{2}((0[1-9])|(1[0-2]))"
        r"(([0-2][1-9])|10|20|30|31)\d{3}[0-9Xx]$"
    )
    return bool(re.match(pattern, id_card))


def is_strong_password(password: str, min_length: int = 8) -> Dict[str, Any]:
    """检查密码强度。"""
    issues: List[str] = []
    score = 0

    if len(password) < min_length:
        issues.append(f"密码长度至少{min_length}位")
    else:
        score += 1

    if not re.search(r"[a-z]", password):
        issues.append("应包含小写字母")
    else:
        score += 1

    if not re.search(r"[A-Z]", password):
        issues.append("应包含大写字母")
    else:
        score += 1

    if not re.search(r"\d", password):
        issues.append("应包含数字")
    else:
        score += 1

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        issues.append("应包含特殊字符")
    else:
        score += 1

    strength = "弱" if score <= 2 else "中" if score <= 4 else "强"

    return {
        "valid": len(issues) == 0,
        "strength": strength,
        "score": score,
        "issues": issues,
    }


def validate_data(data: Dict[str, Any], rules: Dict[str, Dict[str, Any]]) -> Dict[str, List[str]]:
    """通用字典数据校验。"""
    errors: Dict[str, List[str]] = {}

    for field, field_rules in rules.items():
        field_errors: List[str] = []
        value = data.get(field)

        if field_rules.get("required") and (value is None or value == ""):
            errors[field] = [f"{field}是必填项"]
            continue

        if value is None or value == "":
            continue

        expected_type = field_rules.get("type")
        if expected_type:
            type_mismatch = not isinstance(value, expected_type) or (
                expected_type is int and isinstance(value, bool)
            )
            if type_mismatch:
                field_errors.append(f"{field}应为{expected_type.__name__}类型")

        if isinstance(value, (str, list)):
            max_len = field_rules.get("max_length")
            min_len = field_rules.get("min_length")
            if max_len is not None and len(value) > max_len:
                field_errors.append(f"{field}长度不能超过{max_len}")
            if min_len is not None and len(value) < min_len:
                field_errors.append(f"{field}长度不能少于{min_len}")

        if isinstance(value, (int, float)) and not isinstance(value, bool):
            max_val = field_rules.get("max")
            min_val = field_rules.get("min")
            if max_val is not None and value > max_val:
                field_errors.append(f"{field}不能大于{max_val}")
            if min_val is not None and value < min_val:
                field_errors.append(f"{field}不能小于{min_val}")

        if field_errors:
            errors[field] = field_errors

    return errors


# ============ 哈希与编码 ============

def md5_hash(text: str) -> str:
    """计算字符串的 MD5 哈希值（仅适用于非安全校验场景）。"""
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def sha256_hash(text: str) -> str:
    """计算字符串的 SHA256 哈希值。"""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def base64_encode(text: str) -> str:
    """Base64 编码。"""
    return base64.b64encode(text.encode("utf-8")).decode("utf-8")


def base64_decode(encoded: str) -> str:
    """Base64 解码。"""
    return base64.b64decode(encoded.encode("utf-8")).decode("utf-8")


def generate_random_string(length: int = 16, chars: Optional[str] = None) -> str:
    """使用密码学安全随机源生成随机字符串。"""
    if length < 0:
        raise ValueError("length 不能为负数")
    alphabet = chars if chars is not None else (string.ascii_letters + string.digits)
    return "".join(secrets.choice(alphabet) for _ in range(length))

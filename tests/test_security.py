import pytest

from dev_toolkit import (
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


def test_validators():
    assert is_valid_email("user.name+1@example.com") is True
    assert is_valid_email("bad-email") is False

    assert is_valid_phone("13800138000") is True
    assert is_valid_phone("12800138000") is False

    assert is_valid_id_card("11010519491231002X") is True
    assert is_valid_id_card("12345") is False

    weak = is_strong_password("123")
    assert weak["valid"] is False
    assert weak["strength"] == "弱"

    strong = is_strong_password("P@ssw0rd!123")
    assert strong["valid"] is True
    assert strong["strength"] == "强"
    assert strong["score"] == 5


def test_validate_data():
    rules = {
        "name": {"required": True, "type": str, "min_length": 2, "max_length": 10},
        "age": {"type": int, "min": 0, "max": 120},
    }
    assert validate_data({"name": "Alice", "age": 30}, rules) == {}

    errors = validate_data({"name": "", "age": 150}, rules)
    assert "name" in errors
    assert "age" in errors

    bool_age_errors = validate_data({"name": "Bob", "age": True}, rules)
    assert "age" in bool_age_errors


def test_crypto_and_encoding():
    assert md5_hash("abc") == "900150983cd24fb0d6963f7d28e17f72"
    assert (
        sha256_hash("abc")
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )

    text = "Hello, 世界!"
    encoded = base64_encode(text)
    assert base64_decode(encoded) == text

    token = generate_random_string(24)
    assert len(token) == 24
    assert token.isalnum()

    with pytest.raises(ValueError):
        generate_random_string(-1)

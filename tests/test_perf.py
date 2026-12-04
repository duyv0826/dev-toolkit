from pathlib import Path
import pytest

from dev_toolkit import Logger, Timer, log_execution_time, retry


def test_timer_and_decorator(capsys):
    with Timer("unit-task") as t:
        _ = sum(range(100))
    assert t.elapsed >= 0.0

    @log_execution_time
    def add(a: int, b: int) -> int:
        return a + b

    assert add(2, 3) == 5
    out = capsys.readouterr().out
    assert "add 执行时间" in out


def test_retry_decorator():
    attempts = {"count": 0}

    @retry(times=3, delay=0)
    def flaky():
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise RuntimeError("temporary")
        return "ok"

    assert flaky() == "ok"
    assert attempts["count"] == 3

    @retry(times=2, delay=0)
    def always_fail():
        raise ValueError("boom")

    with pytest.raises(ValueError):
        always_fail()


def test_logger(tmp_path: Path):
    log_file = tmp_path / "app.log"
    logger = Logger(name="test_dev_toolkit_logger", log_file=str(log_file))
    logger.info("hello log")
    logger.close()

    content = log_file.read_text(encoding="utf-8")
    assert "hello log" in content

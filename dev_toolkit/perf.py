"""装饰器、计时器与日志工具。"""

import logging
import time
from functools import wraps
from typing import Callable, Optional, TypeVar

T = TypeVar("T")


def log_execution_time(func: Callable[..., T]) -> Callable[..., T]:
    """装饰器：打印函数执行耗时。"""

    @wraps(func)
    def wrapper(*args, **kwargs) -> T:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        print(f"{func.__name__} 执行时间: {end - start:.4f}秒")
        return result

    return wrapper


def retry(times: int = 3, delay: float = 1.0) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """装饰器：函数失败时自动重试。"""
    if times < 1:
        raise ValueError("times 必须 >= 1")

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            for i in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if i == times - 1:
                        raise
                    print(f"{func.__name__} 第{i + 1}次失败: {e}, {delay}秒后重试...")
                    if delay > 0:
                        time.sleep(delay)
            raise RuntimeError("Unreachable")

        return wrapper

    return decorator


class Timer:
    """计时器上下文管理器。"""

    def __init__(self, name: str = "Task", verbose: bool = True):
        self.name = name
        self.verbose = verbose
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None

    def __enter__(self) -> "Timer":
        self.start_time = time.perf_counter()
        if self.verbose:
            print(f"开始: {self.name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.end_time = time.perf_counter()
        if self.verbose:
            print(f"完成: {self.name} (耗时: {self.elapsed:.4f}秒)")

    @property
    def elapsed(self) -> float:
        if self.start_time is not None and self.end_time is not None:
            return self.end_time - self.start_time
        return 0.0


class Logger:
    """简易日志记录器。"""

    def __init__(self, name: str = "app", level: str = "INFO", log_file: Optional[str] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        if not self.logger.handlers:
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)

            if log_file:
                file_handler = logging.FileHandler(log_file, encoding="utf-8")
                file_handler.setFormatter(formatter)
                self.logger.addHandler(file_handler)

    def debug(self, msg: str) -> None:
        self.logger.debug(msg)

    def info(self, msg: str) -> None:
        self.logger.info(msg)

    def warning(self, msg: str) -> None:
        self.logger.warning(msg)

    def error(self, msg: str) -> None:
        self.logger.error(msg)

    def critical(self, msg: str) -> None:
        self.logger.critical(msg)

    def close(self) -> None:
        """关闭所有日志处理器（释放文件句柄）。"""
        for handler in list(self.logger.handlers):
            handler.close()
            self.logger.removeHandler(handler)

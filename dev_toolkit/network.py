"""网络请求、URL 工具与 API 测试辅助。"""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional


def http_get(
    url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 10
) -> Dict[str, Any]:
    """发送 HTTP GET 请求。"""
    try:
        req = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            content = response.read().decode("utf-8", errors="ignore")
            return {"status": response.status, "data": content, "url": url, "error": None}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "data": None, "url": url, "error": str(e)}
    except urllib.error.URLError as e:
        return {"status": None, "data": None, "url": url, "error": str(e)}
    except Exception as e:
        return {"status": None, "data": None, "url": url, "error": str(e)}


def build_url(base: str, params: Optional[Dict[str, Any]] = None) -> str:
    """构建带查询参数的 URL。"""
    if not params:
        return base
    query = urllib.parse.urlencode(params)
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}{query}"


def is_valid_url(url: str) -> bool:
    """验证 URL 格式是否有效。"""
    pattern = re.compile(
        r"^https?://"
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,63}\.?|"
        r"localhost|"
        r"\d{1,3}(?:\.\d{1,3}){3})"
        r"(?::\d+)?"
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE,
    )
    return bool(pattern.match(url))


class APITester:
    """API 测试辅助工具。"""

    def __init__(self, base_url: str, headers: Optional[Dict[str, str]] = None):
        self.base_url = base_url.rstrip("/")
        self.headers = headers or {"Content-Type": "application/json"}
        self.results: list[Dict[str, Any]] = []

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """发送 GET 请求并记录测试结果。"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        if params:
            url = build_url(url, params)

        start_time = time.perf_counter()
        response = http_get(url, headers=self.headers)
        elapsed = time.perf_counter() - start_time

        result = {
            "method": "GET",
            "url": url,
            "status": response.get("status"),
            "response_time": f"{elapsed:.3f}s",
            "success": response.get("status") == 200,
            "data": response.get("data"),
            "error": response.get("error"),
        }
        self.results.append(result)
        return result

    def post(
        self, endpoint: str, data: Optional[Dict[str, Any]] = None, timeout: int = 10
    ) -> Dict[str, Any]:
        """发送 POST 请求并记录测试结果。"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        json_data = json.dumps(data).encode("utf-8") if data is not None else None
        req = urllib.request.Request(
            url, data=json_data, headers=self.headers, method="POST"
        )

        start_time = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                content = response.read().decode("utf-8", errors="ignore")
                status = response.status
                error = None
        except urllib.error.HTTPError as e:
            content = None
            status = e.code
            error = str(e)
        except urllib.error.URLError as e:
            content = None
            status = None
            error = str(e)
        except Exception as e:
            content = None
            status = None
            error = str(e)

        elapsed = time.perf_counter() - start_time

        result = {
            "method": "POST",
            "url": url,
            "status": status,
            "response_time": f"{elapsed:.3f}s",
            "success": status in (200, 201),
            "data": content,
            "error": error,
        }
        self.results.append(result)
        return result

    def get_summary(self) -> Dict[str, Any]:
        """获取测试摘要。"""
        total = len(self.results)
        success = sum(1 for r in self.results if r["success"])

        return {
            "total_requests": total,
            "successful": success,
            "failed": total - success,
            "success_rate": f"{(success / total * 100):.1f}%" if total > 0 else "0%",
        }

    def print_report(self) -> None:
        """打印测试报告。"""
        print("\n" + "=" * 60)
        print("API 测试报告")
        print("=" * 60)

        for i, result in enumerate(self.results, 1):
            status_icon = "[PASS]" if result["success"] else "[FAIL]"
            print(f"\n{status_icon} 测试 #{i}")
            print(f"  方法: {result['method']}")
            print(f"  URL: {result['url']}")
            print(f"  状态码: {result['status']}")
            print(f"  响应时间: {result['response_time']}")
            if result["error"]:
                print(f"  错误: {result['error']}")

        summary = self.get_summary()
        print("\n" + "-" * 60)
        print(
            f"总结: {summary['successful']}/{summary['total_requests']} 成功 "
            f"({summary['success_rate']})"
        )
        print("=" * 60)

"""零依赖纯标准库 PNG 图像工具。"""

import struct
import zlib
from typing import Any, Dict, Tuple

from .core import format_size

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _create_png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    length = struct.pack(">I", len(data))
    chunk_data = chunk_type + data
    crc = struct.pack(">I", zlib.crc32(chunk_data) & 0xFFFFFFFF)
    return length + chunk_data + crc


def create_simple_image(
    width: int, height: int, color: Tuple[int, int, int] = (255, 255, 255)
) -> bytes:
    """创建简单的纯色 RGB PNG 图像，返回 PNG 字节流。"""
    if width <= 0 or height <= 0:
        raise ValueError("width 和 height 必须为正整数")
    if len(color) != 3 or any(not (0 <= c <= 255) for c in color):
        raise ValueError("color 必须是 0-255 范围内的 (R, G, B) 三元组")

    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    ihdr = _create_png_chunk(b"IHDR", ihdr_data)

    pixel_row = b"\x00" + bytes(color) * width
    raw_data = pixel_row * height
    compressed_data = zlib.compress(raw_data)
    idat = _create_png_chunk(b"IDAT", compressed_data)
    iend = _create_png_chunk(b"IEND", b"")

    return _PNG_SIGNATURE + ihdr + idat + iend


def save_image(image_data: bytes, file_path: str) -> None:
    """保存图像字节数据到文件。"""
    with open(file_path, "wb") as f:
        f.write(image_data)


def get_image_info(file_path: str) -> Dict[str, Any]:
    """读取并解析 PNG 图像元数据。"""
    with open(file_path, "rb") as f:
        data = f.read()

    if len(data) < 26 or data[:8] != _PNG_SIGNATURE:
        return {"error": "不是有效的 PNG 文件"}

    width, height = struct.unpack(">II", data[16:24])
    bit_depth = data[24]
    color_type = data[25]
    color_types = {0: "灰度", 2: "RGB", 3: "索引色", 4: "灰度+透明", 6: "RGBA"}

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_types.get(color_type, f"未知({color_type})"),
        "file_size": len(data),
        "file_size_human": format_size(len(data)),
    }

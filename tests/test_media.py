from pathlib import Path
import pytest

from dev_toolkit import create_simple_image, get_image_info, save_image


def test_png_image_creation_and_inspection(tmp_path: Path):
    img_bytes = create_simple_image(64, 32, (255, 100, 50))
    img_path = tmp_path / "sample.png"
    save_image(img_bytes, str(img_path))

    info = get_image_info(str(img_path))
    assert info["width"] == 64
    assert info["height"] == 32
    assert info["bit_depth"] == 8
    assert info["color_type"] == "RGB"
    assert info["file_size"] == len(img_bytes)

    bad_file = tmp_path / "not_png.bin"
    bad_file.write_bytes(b"not a png")
    assert "error" in get_image_info(str(bad_file))

    with pytest.raises(ValueError):
        create_simple_image(0, 10)
    with pytest.raises(ValueError):
        create_simple_image(10, 10, (256, 0, 0))

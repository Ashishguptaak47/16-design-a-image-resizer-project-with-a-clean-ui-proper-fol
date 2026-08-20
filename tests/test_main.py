import os
import pytest
from PIL import Image
from app.utils import calculate_new_dimensions, is_supported_image
from app.resizer import ImageResizer


@pytest.fixture
def create_temp_image(tmp_path):
    """Utility fixture to generate a dummy test image."""
    def _make_image(filename="test.png", size=(800, 600), color="red", fmt="PNG"):
        file_path = tmp_path / filename
        img = Image.new("RGB", size, color=color)
        img.save(file_path, format=fmt)
        return str(file_path)
    return _make_image


def test_is_supported_image():
    assert is_supported_image("photo.jpg") is True
    assert is_supported_image("graphic.PNG") is True
    assert is_supported_image("document.pdf") is False
    assert is_supported_image("script.py") is False


def test_calculate_new_dimensions():
    # Aspect ratio kept, target width only
    w, h = calculate_new_dimensions(1000, 500, target_width=500, keep_aspect=True)
    assert w == 500
    assert h == 250

    # Aspect ratio kept, bounded by width & height
    w, h = calculate_new_dimensions(1000, 500, target_width=400, target_height=400, keep_aspect=True)
    assert w == 400
    assert h == 200

    # Ignore aspect ratio
    w, h = calculate_new_dimensions(1000, 500, target_width=400, target_height=400, keep_aspect=False)
    assert w == 400
    assert h == 400

    # Percentage scaling
    w, h = calculate_new_dimensions(1000, 500, scale_percent=50)
    assert w == 500
    assert h == 250


def test_resize_single(create_temp_image, tmp_path):
    input_img = create_temp_image("source.jpg", size=(1200, 800), fmt="JPEG")
    output_path = str(tmp_path / "out.jpg")

    res_path = ImageResizer.resize_single(
        input_path=input_img,
        output_path=output_path,
        target_width=600,
        keep_aspect=True,
    )

    assert os.path.exists(res_path)
    with Image.open(res_path) as img:
        assert img.size == (600, 400)


def test_batch_resize_and_format_conversion(create_temp_image, tmp_path):
    img1 = create_temp_image("img1.png", size=(500, 500), fmt="PNG")
    img2 = create_temp_image("img2.png", size=(600, 400), fmt="PNG")
    out_dir = tmp_path / "batch_output"

    results = ImageResizer.batch_resize(
        file_paths=[img1, img2],
        output_dir=str(out_dir),
        scale_percent=50,
        out_format="JPEG",
    )

    assert len(results) == 2
    for res_path in results:
        assert os.path.exists(res_path)
        assert res_path.endswith(".jpeg")
        with Image.open(res_path) as img:
            assert img.format == "JPEG"

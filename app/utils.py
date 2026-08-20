import os
from typing import Tuple, Optional

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}


def is_supported_image(filename: str) -> bool:
    """Check if the file has a supported image extension."""
    return os.path.splitext(filename)[1].lower() in SUPPORTED_EXTENSIONS


def calculate_new_dimensions(
    orig_width: int,
    orig_height: int,
    target_width: Optional[int] = None,
    target_height: Optional[int] = None,
    keep_aspect: bool = True,
    scale_percent: Optional[float] = None,
) -> Tuple[int, int]:
    """Calculate resized dimensions based on target parameters."""
    if scale_percent is not None and scale_percent > 0:
        w = max(1, int(orig_width * (scale_percent / 100.0)))
        h = max(1, int(orig_height * (scale_percent / 100.0)))
        return w, h

    if target_width and target_height:
        if not keep_aspect:
            return max(1, target_width), max(1, target_height)
        # Maintain aspect ratio fitting within bounds
        ratio = min(target_width / orig_width, target_height / orig_height)
        return max(1, int(orig_width * ratio)), max(1, int(orig_height * ratio))
    elif target_width:
        ratio = target_width / orig_width
        return max(1, target_width), max(1, int(orig_height * ratio))
    elif target_height:
        ratio = target_height / orig_height
        return max(1, int(orig_width * ratio)), max(1, target_height)

    return orig_width, orig_height

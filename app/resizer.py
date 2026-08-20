import os
from typing import List, Callable, Optional, Dict, Any
from PIL import Image
from app.utils import calculate_new_dimensions


class ImageResizer:
    """Core image processing engine."""

    @staticmethod
    def resize_single(
        input_path: str,
        output_path: str,
        target_width: Optional[int] = None,
        target_height: Optional[int] = None,
        keep_aspect: bool = True,
        scale_percent: Optional[float] = None,
        out_format: Optional[str] = None,
        quality: int = 90,
    ) -> str:
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        with Image.open(input_path) as img:
            orig_w, orig_h = img.size
            new_w, new_h = calculate_new_dimensions(
                orig_w,
                orig_h,
                target_width=target_width,
                target_height=target_height,
                keep_aspect=keep_aspect,
                scale_percent=scale_percent,
            )

            # High-quality Lanczos resampling
            resized_img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            # Determine output format
            target_fmt = (
                out_format.upper()
                if out_format and out_format.upper() != "ORIGINAL"
                else (img.format or "JPEG")
            )
            if target_fmt in ("JPG", "JPEG"):
                target_fmt = "JPEG"

            # Convert color mode for formats that don't support RGBA/P
            if target_fmt == "JPEG" and resized_img.mode in ("RGBA", "P", "LA"):
                resized_img = resized_img.convert("RGB")

            save_kwargs: Dict[str, Any] = {}
            if target_fmt in ("JPEG", "WEBP"):
                save_kwargs["quality"] = quality
            elif target_fmt == "PNG":
                save_kwargs["optimize"] = True

            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            resized_img.save(output_path, format=target_fmt, **save_kwargs)
            return output_path

    @staticmethod
    def batch_resize(
        file_paths: List[str],
        output_dir: str,
        target_width: Optional[int] = None,
        target_height: Optional[int] = None,
        keep_aspect: bool = True,
        scale_percent: Optional[float] = None,
        out_format: Optional[str] = None,
        quality: int = 90,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> List[str]:
        results = []
        total = len(file_paths)

        for idx, filepath in enumerate(file_paths):
            filename = os.path.basename(filepath)
            base_name, original_ext = os.path.splitext(filename)

            if out_format and out_format.upper() != "ORIGINAL":
                ext = f".{out_format.lower()}"
            else:
                ext = original_ext

            out_filename = f"{base_name}_resized{ext}"
            out_path = os.path.join(output_dir, out_filename)

            try:
                res_path = ImageResizer.resize_single(
                    filepath,
                    out_path,
                    target_width=target_width,
                    target_height=target_height,
                    keep_aspect=keep_aspect,
                    scale_percent=scale_percent,
                    out_format=out_format,
                    quality=quality,
                )
                results.append(res_path)
                if progress_callback:
                    progress_callback(idx + 1, total, f"Success: {filename}")
            except Exception as e:
                if progress_callback:
                    progress_callback(idx + 1, total, f"Error: {filename} ({e})")

        return results

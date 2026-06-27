import os
import subprocess
import tempfile
from PIL import Image

class PreviewGenerator:
    def __init__(self, ffmpeg_path: str):
        self._PIXELATION_FACTOR = 4
        self._ffmpeg_path = ffmpeg_path
    
    def generate_preview(
            self,
            file_path: str,
            image_extensions: list[str],
            video_extensions: list[str],
            available_width: int,
            available_height: int
        ) -> Image.Image | None:
        file_path = os.path.abspath(file_path)

        preview_image = None
        
        if file_path.lower().endswith(tuple(image_extensions)):
            preview_image = self._extract_image(file_path)    
        elif file_path.lower().endswith(tuple(video_extensions)):
            preview_image = self._extract_video_frame(file_path)
        
        if preview_image is None:
            return
        
        return self._pixelate(preview_image, available_width, available_height)

    def _extract_image(self, image_path: str):
        try:
            return Image.open(image_path).copy()
        except:
            return

    def _extract_video_frame(self, video_path):
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            temp_file.close()

            subprocess.run(
                [
                    self._ffmpeg_path,
                    "-y",
                    "-i", video_path,
                    "-vframes", "1",
                    "-q:v", "2",
                    temp_file.name
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )

            frame_image = Image.open(temp_file.name).copy()
            os.unlink(temp_file.name)
            return frame_image
        except:
            return

    def _pixelate(self, preview_image: Image.Image, width, height):
        preview_width = max(1, width // self._PIXELATION_FACTOR)
        preview_height = max(1, height // self._PIXELATION_FACTOR)

        return preview_image.resize(
            (preview_width, preview_height),
            Image.Resampling.NEAREST
        ).resize(
            (width, height),
            Image.Resampling.NEAREST
        )

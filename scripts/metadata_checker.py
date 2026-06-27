import os
from PIL import Image, ExifTags
import subprocess
import json

class MetadataChecker:
    def __init__(self, ffprobe_path: str):
        self._ffprobe_path = ffprobe_path

    def check_file_metadata(
            self,
            file_path: str,
            image_extensions: list[str],
            video_extensions: list[str]
        ) -> set[str] | None:
        file_path = os.path.abspath(file_path)

        if file_path.lower().endswith(tuple(image_extensions)):
            return self._get_image_metadata_tags(file_path)
        elif file_path.lower().endswith(tuple(video_extensions)):
            return self._get_video_metadata_tags(file_path)

    def _get_image_metadata_tags(self, image_path):
        image = Image.open(image_path)

        # EXIF is the type of metadata that images store. It contains metadata tag IDs, not tag names.
        exif_metadata = image.getexif()
        if not exif_metadata:
            return
        
        metadata_tags: set[str] = set()
        for id in exif_metadata:
            tag: str = ExifTags.TAGS.get(id, id)
            metadata_tags.add(tag)
        return metadata_tags

    def _get_video_metadata_tags(self, video_path):
        command = [
            self._ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            video_path
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            return
        
        raw_metadata: dict = json.loads(result.stdout)
        if not raw_metadata:
            return
        
        metadata_tags: set[str] = set()
        # Video files store metadata on container and stream levels.
        for key in raw_metadata.get("format", {}).get("tags", {}):
            metadata_tags.add(key.lower())
        for stream in raw_metadata.get("streams", []):
            for key in stream.get("tags", {}):
                metadata_tags.add(key.lower())
        return metadata_tags

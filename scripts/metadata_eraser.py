import os
from PIL import Image, ExifTags
import subprocess
import tempfile
import shutil

class MetadataEraser:
    def __init__(self, ffmpeg_path: str):
        self._ffmpeg_path = ffmpeg_path

    def erase_file_metadata(
            self,
            file_path: str,
            image_extensions: list[str],
            video_extensions: list[str],
            image_tags: list,
            video_tags: list
        ):
        file_path = os.path.abspath(file_path)
    
        if file_path.lower().endswith(tuple(image_extensions)):
            return self._erase_image_metadata_tags(file_path, image_tags)
        elif file_path.lower().endswith(tuple(video_extensions)):
            return self._erase_video_metadata_tags(file_path, video_tags)
    
    def _erase_image_metadata_tags(self, image_path: str, image_tags: list[str]):
        # Using reverse mapping here because of further need to convert EXIF tag names into IDs.
        name_to_id = {name: id for id, name in ExifTags.TAGS.items()}
        
        with Image.open(image_path) as image:
            exif_metadata = image.getexif()
            if not exif_metadata:
                return
            
            for metadata_tag_name in image_tags:
                metadata_tag_id = name_to_id.get(metadata_tag_name)
                if metadata_tag_id in exif_metadata:
                    del exif_metadata[metadata_tag_id]
            
            image.save(image_path, exif=exif_metadata)

    def _erase_video_metadata_tags(self, video_path: str, video_tags: list[str]):
        with tempfile.NamedTemporaryFile(suffix=os.path.splitext(video_path)[1], delete=False) as temporary_file:
            temporary_file_path = temporary_file.name
        
        try:
            command = [
                self._ffmpeg_path,
                "-i", video_path,
                "-map_metadata", "-1",
                "-c", "copy",
                "-y",
                temporary_file_path
            ]
            subprocess.run(command, capture_output=True, text=True)
            shutil.move(temporary_file_path, video_path)
        except Exception:
            if os.path.exists(temporary_file_path):
                os.remove(temporary_file_path)
            raise

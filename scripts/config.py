import json

class Config:
    def __init__(self, config_path: str):
        self.image_extensions: list[str] = []
        self.image_metadata_tags: list[str] = []
        
        self.video_extensions: list[str] = []
        self.video_metadata_tags: list[str] = []

        self._default_config: dict[str, dict[str, list[str]]] = {
            "Image": {
                "Extensions": [
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".tiff",
                    ".webp"
                ],
                "MetadataTags": [
                    "GPSInfo"
                ]
            },
            "Video": {
                "Extensions": [
                    ".mp4"
                ],
                "MetadataTags": [
                    "location",
                    "location-eng"
                ]
            }
        }

        self._config_path = config_path

    def load(self):
        with open(self._config_path, 'r', encoding="utf-8") as file:
            config: dict[str, dict[str, list[str]]] = json.load(file)

            self.image_extensions = config["Image"]["Extensions"]
            self.image_metadata_tags = config["Image"]["MetadataTags"]
            
            self.video_extensions = config["Video"]["Extensions"]
            self.video_metadata_tags = config["Video"]["MetadataTags"]

    def reset(self):
        with open(self._config_path, 'w', encoding="utf-8") as file:
            json.dump(self._default_config, file, ensure_ascii=False, indent=4)
        
        self.load()
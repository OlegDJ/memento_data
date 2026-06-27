import os
import webbrowser
import threading
from pathlib import Path
from scripts.config import Config
from scripts.metadata_checker import MetadataChecker
from scripts.metadata_eraser import MetadataEraser
from scripts.gui import Gui, LogLevel
from scripts.preview_generator import PreviewGenerator

class App:    
    def __init__(
        self,
        root_path: str,
        config_path: str,
        app_icon_path: str,
        font_path: str,
        ffmpeg_path: str,
        ffprobe_path: str,
        readme_path: str,
        repo_url: str
    ):
        self.selected_file_paths: list[str] = []
        self.init_logs: list[tuple[LogLevel, str]] = []

        self._root_path = root_path
        self._config_path = config_path
        self._app_icon_path = app_icon_path
        self._font_path = font_path
        self._ffmpeg_path = ffmpeg_path
        self._ffprobe_path = ffprobe_path
        self._readme_path = readme_path

        self._repo_url = repo_url

    def build(self):
        self._config = Config(self._config_path)
        if not os.path.exists(self._config_path):
            self._config.reset()
            self.init_logs.append((LogLevel.WARNING, "Could not locate config file, so it has been reset."))
        else:
            try:
                self._config.load()
                self.init_logs.append((LogLevel.LOGGING, "Successfully loaded config file."))
            except Exception as e:
                self.init_logs.append((LogLevel.ERROR, f"Could not load config file: {e}."))
                self._config.reset()
                self.init_logs.append((LogLevel.WARNING, "Config file has been reset due to possible corruption."))

        self._metadata_checker = MetadataChecker(self._ffprobe_path)
        self.init_logs.append((LogLevel.LOGGING, "Metadata checker instance has been successfully initialized."))
        self._metadata_eraser = MetadataEraser(self._ffmpeg_path)
        self.init_logs.append((LogLevel.LOGGING, "Metadata eraser instance has been successfully initialized."))
        
        self._preview_generator = PreviewGenerator(self._ffmpeg_path)
        self.init_logs.append((LogLevel.LOGGING, "Preview generator module is ready."))

        self._gui = Gui(
            self._select_files,
            self._generate_selected_file_preview,
            self._deselect_files,
            self._check_metadata,
            self._erase_metadata,
            self._clear_log,
            self._open_config,
            self._reset_config,
            self._open_readme,
            self._visit_repo,
            self._app_icon_path,
            self._font_path
        )
        self.init_logs.append((LogLevel.LOGGING, "Successfully built GUI."))

        self.init_logs.append((LogLevel.LOGGING, "Memento Data has started successfully."))
        
        self._gui.build(self._print_init_log_messages)

    def _print_init_log_messages(self):
        if not self.init_logs:
            return
        
        for log_level, text in self.init_logs:
            self._gui.log(log_level, text)

    def _select_files(self):
        self._config.load()

        incoming_selected_file_paths = self._gui.prompt_select_files_dialog(
            self._config.image_extensions,
            self._config.video_extensions
        )
        if not incoming_selected_file_paths:
            return
        
        for file_path in incoming_selected_file_paths:
            if file_path in self.selected_file_paths:
                self._gui.log(
                    LogLevel.WARNING,
                    f"\"{os.path.basename(file_path)}\" is already selected, so it was not selected."
                )
                continue

            if file_path.lower().endswith(tuple(self._config.image_extensions+self._config.video_extensions)):
                self.selected_file_paths.append(file_path)
            else:
                self._gui.log(
                    LogLevel.ERROR,
                    f"\"{os.path.basename(file_path)}\" has an invalid extension, so it was not selected."
                )

        self._gui.update_selected_files_list(self.selected_file_paths)
    
    def _generate_selected_file_preview(self, file_selection_index: int, preview_width: int, preview_height: int):
        if file_selection_index < 0 or file_selection_index >= len(self.selected_file_paths):
            self._gui.log(
                LogLevel.ERROR,
                f"Could not generate preview for a file with list index of {file_selection_index}."
            )
            return
        
        image = self._preview_generator.generate_preview(
            self.selected_file_paths[file_selection_index],
            self._config.image_extensions,
            self._config.video_extensions,
            preview_width,
            preview_height
        )
        if not image:
            self._gui.log(
                LogLevel.ERROR,
                f"Could not generate preview for {self.selected_file_paths[file_selection_index]}."
            )
            return
        else:
            return image

    def _deselect_files(self):
        if not self.selected_file_paths:
            return
    
        self.selected_file_paths = list()
        self._gui.update_selected_files_list(self.selected_file_paths)
        self._gui.clear_preview()

    def _check_metadata(self):
        self._config.load()

        if not self.selected_file_paths:
            self._gui.log(
                LogLevel.ERROR,
                "Could not start metadata checkup. Select files before working with their metadata."
            )
            return
        
        thread = threading.Thread(target=self._check_metadata_task)
        thread.start()
    
    def _check_metadata_task(self):
        located_target_metadata_tags: set[str] = set()

        self._gui.log(LogLevel.LOGGING, "Starting metadata checkup for selected files...")
        for file_path in self.selected_file_paths:
            self._gui.log(LogLevel.LOGGING, f"{os.path.basename(file_path)}:")
            
            file_metadata = self._metadata_checker.check_file_metadata(
                file_path,
                self._config.image_extensions,
                self._config.video_extensions
            )
            if not file_metadata:
                self._gui.log(
                    LogLevel.WARNING,
                    "(x)    Could not locate file metadata. " \
                    "This may mean that the file does not contain any metadata at all."
                )
                continue
            
            for metadata_tag in file_metadata:
                metadata_tag_log: str = str()
                if metadata_tag in (self._config.image_metadata_tags+self._config.video_metadata_tags):
                    located_target_metadata_tags.add(metadata_tag)
                    metadata_tag_log += "(!)"
                metadata_tag_log += f"    {metadata_tag}"
                self._gui.log(LogLevel.LOGGING, metadata_tag_log)
            
        if located_target_metadata_tags:
            self._gui.log(LogLevel.LOGGING, "Checkup completed. Located following target metadata tags:")
            for metadata_tag in located_target_metadata_tags:
                self._gui.log(LogLevel.LOGGING, f"    {metadata_tag}")

    def _erase_metadata(self):
        self._config.load()

        if not self.selected_file_paths:
            self._gui.log(
                LogLevel.ERROR,
                "Could not begin erasing metadata. Select files before working with their metadata."
            )
            return
        
        if self._gui.prompt_erase_metadata_dialog():
            thread = threading.Thread(target=self._erase_metadata_task)
            thread.start()

    def _erase_metadata_task(self):
        self._gui.log(LogLevel.LOGGING, "Beginning erasing metadata from selected files...")
        for file_path in self.selected_file_paths:
            status: str = "Unknown"
            possible_exception: Exception | None = None
            
            try:
                self._metadata_eraser.erase_file_metadata(
                    file_path,
                    self._config.image_extensions,
                    self._config.video_extensions,
                    self._config.image_metadata_tags,
                    self._config.video_metadata_tags
                )
                status = "Success"
            except Exception as exception:
                status = "Failure"
                possible_exception = exception
            
            self._gui.log(LogLevel.LOGGING, f"{os.path.basename(file_path)} -- {status}")
            if possible_exception:
                self._gui.log(LogLevel.ERROR, f"    {possible_exception}")
        
        self._gui.log(
            LogLevel.LOGGING,
            "Finished erasing metadata. It is recommended to check files for metadata again " \
            "to make sure metadata integrity is intact and targeted metadata tags are erased.")

    def _clear_log(self):
        self._gui.clear_log()
    
    def _open_config(self):
        try:
            webbrowser.open(Path(self._config_path).as_uri())
        except Exception as e:
            self._gui.log(LogLevel.ERROR, f"Could not open config file: {e}.")

    def _reset_config(self):
        self._gui.log(LogLevel.LOGGING, "Config file has been reset.")
        self._config.reset()    

    def _open_readme(self):
        try:
            webbrowser.open(Path(self._readme_path).as_uri())
        except Exception as e:
            self._gui.log(LogLevel.ERROR, f"Could not open read-me file: {e}.")

    def _visit_repo(self):
        try:
            webbrowser.open(self._repo_url)
        except Exception as e:
            self._gui.log(LogLevel.ERROR, f"Could not open GitHub repository: {e}.")

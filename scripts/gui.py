import sys
import os
import ctypes
from typing import Callable
import tkinter as tk
from tkinter import filedialog
from tkextrafont import Font
from tkinter import messagebox
from PIL import ImageTk
from enum import Enum
from datetime import datetime

class Gui:
    def __init__(
            self,
            on_select_files: Callable,
            generate_file_preview: Callable,
            on_deselect_files: Callable,
            on_check_metadata: Callable,
            on_erase_metadata: Callable,
            on_clear_log: Callable,
            on_open_config: Callable,
            on_reset_config: Callable,
            on_open_readme: Callable,
            on_visit_repo: Callable,
            app_icon_path: str,
            font_path: str
        ):
        # DPI for FHD screens (the most popular option) is 96.0, hence absolute value.
        self._ABS_DPI = 96.0
        self._ABS_MIN_WINDOW_WIDTH = 720
        self._ABS_MIN_WINDOW_HEIGHT = 480

        self._ABS_OUTER_PADDING = 10
        self._ABS_INNER_PADDING = 5
        
        self._ABS_FONT_SIZE = 7

        self._render_preview_job = None
        self._preview_image: ImageTk.PhotoImage = None

        self._on_select_files = on_select_files
        self._generate_file_preview = generate_file_preview
        self._on_deselect_files = on_deselect_files
        self._on_check_metadata = on_check_metadata
        self._on_erase_metadata = on_erase_metadata
        self._on_clear_log = on_clear_log
        self._on_open_config = on_open_config
        self._on_reset_config = on_reset_config
        self._on_open_readme = on_open_readme
        self._on_visit_repo = on_visit_repo
        
        self._app_icon_path = app_icon_path
        self._font_path = font_path

    def build(self, on_build_ready: Callable):
        # Setting true DPI reading on Windows for correct scaling.
        if sys.platform == "win32":
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        
        window = tk.Tk()
        
        window.title("Memento Data")
        
        if sys.platform == "win32":
            window.iconbitmap(self._app_icon_path)
        
        rel_dpi = window.winfo_fpixels("1i")
        scale = rel_dpi / self._ABS_DPI
        min_window_width = int(self._ABS_MIN_WINDOW_WIDTH * scale)
        min_window_height = int(self._ABS_MIN_WINDOW_HEIGHT * scale)
        outer_padding = int(self._ABS_OUTER_PADDING * scale)
        inner_padding = int(self._ABS_INNER_PADDING * scale)
        font_size = max(self._ABS_FONT_SIZE, int(self._ABS_FONT_SIZE * scale))

        window.minsize(min_window_width, min_window_height)
        window.geometry(f"{min_window_width}x{min_window_height}")

        if sys.platform == "win32":
            window.configure(bg="SystemButtonFace")
            window.option_add("*Fg", "SystemWindowText")

        # No clean execution of appending new font during runtime exists,
        # ergo Windows GDI or library "tkextrafont" are mandatory.
        if sys.platform == "win32":
            ctypes.windll.gdi32.AddFontResourceExW(self._font_path, 0x10, 0)
        else:
            Font(file=self._font_path, family="Liberation Sans")
        window.option_add("*Font", ("Liberation Sans", font_size))

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)
        window.rowconfigure(1, weight=0)

        main_section = tk.PanedWindow(
            window,
            orient="horizontal",
            sashwidth=outer_padding,
            opaqueresize=False
        )
        main_section.grid(
            column=0,
            row=0,
            sticky="wnse",
            padx=outer_padding,
            pady=(outer_padding, inner_padding)
        )

        #region File Panel
        file_panel = tk.Frame(main_section)
        main_section.add(file_panel, minsize=200*scale)

        file_panel.columnconfigure(0, weight=1)
        file_panel.rowconfigure(0, weight=0)
        file_panel.rowconfigure(1, weight=1)

        file_actions_toolbar = tk.Frame(file_panel, relief="groove", bd=2)
        file_actions_toolbar.grid(
            column=0,
            row=0,
            sticky="we",
            pady=(0, inner_padding)
        )

        select_files_button = tk.Button(
            file_actions_toolbar,
            text="Select Files",
            cursor="hand2",
            command=self._on_select_files
        )
        select_files_button.pack(side="left")

        deselect_files_button = tk.Button(
            file_actions_toolbar,
            text="Deselect Files",
            cursor="hand2",
            command=self._on_deselect_files
        )
        deselect_files_button.pack(side="right")

        verbose_selection_box = tk.PanedWindow(
            file_panel,
            orient="vertical",
            sashwidth=outer_padding,
            opaqueresize=False
        )
        verbose_selection_box.grid(
            column=0,
            row=1,
            sticky="wnse"
        )

        selected_files_box = tk.Frame(verbose_selection_box)
        verbose_selection_box.add(selected_files_box, minsize=200*scale, stretch="always")
        
        selected_files_box.columnconfigure(0, weight=0)
        selected_files_box.columnconfigure(1, weight=1)
        selected_files_box.rowconfigure(0, weight=1)
        selected_files_box.rowconfigure(1, weight=0)

        self._selected_files_variable = tk.StringVar(value=[])
        self._selected_files_list = tk.Listbox(
            selected_files_box,
            listvariable=self._selected_files_variable,
            selectmode=tk.SINGLE,
            relief="sunken"
        )
        self._selected_files_list.grid(row=0, column=1, sticky="wnse")

        selected_files_vertical_scrollbar = tk.Scrollbar(
            selected_files_box,
            orient="vertical",
            command=self._selected_files_list.yview
        )
        selected_files_vertical_scrollbar.grid(row=0, column=0, sticky="ns")

        selected_files_horizontal_scrollbar = tk.Scrollbar(
            selected_files_box,
            orient="horizontal",
            command=self._selected_files_list.xview
        )
        selected_files_horizontal_scrollbar.grid(row=1, column=1, sticky="we")

        self._selected_files_list.config(
            yscrollcommand=selected_files_vertical_scrollbar.set,
            xscrollcommand=selected_files_horizontal_scrollbar.set
        )
        
        preview_frame = tk.Frame(verbose_selection_box, bg="black")
        verbose_selection_box.add(preview_frame, minsize=200*scale, stretch="never")
        preview_frame.pack_propagate(False)
        preview_frame.grid_propagate(False)

        self._preview_label = tk.Label(preview_frame, bg="black", cursor="crosshair")
        self._preview_label.place(relwidth=1, relheight=1)

        self._selected_files_list.bind("<<ListboxSelect>>", lambda _: self._schedule_render_preview())
        self._preview_label.bind("<Configure>", lambda _: self._schedule_render_preview())
        #endregion

        #region Metadata Panel
        metadata_panel = tk.Frame(main_section)
        main_section.add(metadata_panel, minsize=450*scale)
        
        metadata_panel.columnconfigure(0, weight=1)
        metadata_panel.rowconfigure(0, weight=0)
        metadata_panel.rowconfigure(1, weight=1)

        metadata_actions_toolbar = tk.Frame(metadata_panel, relief="groove", bd=2)
        metadata_actions_toolbar.grid(
            column=0,
            row=0,
            sticky="we",
            pady=(0, inner_padding)
        )

        check_metadata_button = tk.Button(
            metadata_actions_toolbar,
            text="Check Files for Metadata",
            cursor="hand2",
            command=self._on_check_metadata
        )
        check_metadata_button.pack(side="left", padx=(0, inner_padding))

        erase_metadata_button = tk.Button(
            metadata_actions_toolbar,
            text="Erase Metadata from Files",
            cursor="hand2",
            command=self._on_erase_metadata
        )
        erase_metadata_button.pack(side="left", padx=(inner_padding, 0))

        clear_log_button = tk.Button(
            metadata_actions_toolbar,
            text="Clear Log",
            cursor="hand2",
            command=self._on_clear_log
        )
        clear_log_button.pack(side="right")
        
        logging_box = tk.Frame(metadata_panel)
        logging_box.grid(column=0, row=1, sticky="nsew")

        logging_box.columnconfigure(0, weight=1)
        logging_box.columnconfigure(1, weight=0)
        logging_box.rowconfigure(0, weight=1)
        logging_box.rowconfigure(1, weight=0)

        self._logging_field = tk.Text(
            logging_box,
            wrap = "none",
            state="disabled",
            relief="sunken",
            bd=2,
            cursor="crosshair"
        )
        self._logging_field.grid(row=0, column=0, sticky="nsew")

        logging_vertical_scrollbar = tk.Scrollbar(
            logging_box,
            orient="vertical",
            command=self._logging_field.yview
        )
        logging_vertical_scrollbar.grid(row=0, column=1, sticky="ns")

        logging_horizontal_scrollbar = tk.Scrollbar(
            logging_box,
            orient="horizontal",
            command=self._logging_field.xview
        )
        logging_horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

        self._logging_field.config(
            yscrollcommand=logging_vertical_scrollbar.set,
            xscrollcommand=logging_horizontal_scrollbar.set
        )
        #endregion

        #region Extras Toolbar
        extras_toolbar = tk.Frame(window, relief="groove", bd=2)
        extras_toolbar.grid(
            column=0,
            row=1,
            sticky="we",
            padx=outer_padding,
            pady=(inner_padding, outer_padding)
        )

        open_config_button = tk.Button(
            extras_toolbar,
            text="Open config file.",
            bd=0,
            fg="blue",
            activeforeground="purple",
            cursor="pencil",
            command=self._on_open_config
        )
        open_config_button.pack(side="left", padx=(0, inner_padding))

        reset_config_button = tk.Button(
            extras_toolbar,
            text="Reset config file.",
            bd=0,
            fg="blue",
            activeforeground="purple",
            cursor="exchange",
            command=self._on_reset_config
        )
        reset_config_button.pack(side="left", padx=(inner_padding, 0))

        visit_repo_button = tk.Button(
            extras_toolbar,
            text="Visit GitHub repository.",
            bd=0,
            fg="blue",
            activeforeground="purple",
            cursor="heart",
            command=self._on_visit_repo
        )
        visit_repo_button.pack(side="right", padx=(inner_padding, 0))

        open_readme_button = tk.Button(
            extras_toolbar, 
            text="Open read-me file.",
            bd=0,
            fg="blue",
            activeforeground="purple",
            cursor="question_arrow",
            command=self._on_open_readme
        )
        open_readme_button.pack(side="right", padx=(0, inner_padding))
        #endregion

        if on_build_ready:
            window.after(0, on_build_ready)
        window.mainloop()
    
    def log(self, log_level: LogLevel, text: str):
        self._logging_field.config(state="normal")
        
        current_time = datetime.now().strftime("%H:%M:%S:%f")[:-3]
        formatted_text = f"[{log_level.value}] [{current_time}] {text}\n"
        self._logging_field.insert("end", formatted_text)
        self._logging_field.see("end")
        
        self._logging_field.config(state="disabled")
    
    def clear_log(self):
        self._logging_field.config(state="normal")

        self._logging_field.delete(1.0, "end")
        
        self._logging_field.config(state="disabled")
            
    def prompt_select_files_dialog(self, image_extensions: list[str], video_extensions: list[str]) -> list[str]:
        return list(filedialog.askopenfilenames(
            initialdir=os.path.expanduser("~"),
            title="Select Files",
            filetypes=(
                ("All Files", ".*"),
                ("Images", image_extensions),
                ("Videos", video_extensions)
            )
        ))

    def update_selected_files_list(self, selected_file_paths: list[str]):
        formatted_list = list()
        if selected_file_paths:
            for file_path in selected_file_paths:
                file_name = os.path.basename(file_path)
                formatted_list.append(f"{file_name} ({file_path})")
        self._selected_files_variable.set(formatted_list)
    
    # Scheduling preview rendering so as to optimize frame resizing.
    def _schedule_render_preview(self):
        if self._render_preview_job is not None:
            self._preview_label.after_cancel(self._render_preview_job)
        self._render_preview_job = self._preview_label.after(10, self._render_preview)

    def _render_preview(self):
        self._render_preview_job = None
        selection = self._selected_files_list.curselection()
        if not selection:
            return
        selected_file_index = selection[0]
        
        width = self._preview_label.winfo_width()
        height = self._preview_label.winfo_height()

        image = self._generate_file_preview(selected_file_index, width, height)
        if image:
            # Since Tkinter does not cache ImageTk, preview image is stored here.
            self._preview_image = ImageTk.PhotoImage(image)
            self._preview_label.config(image=self._preview_image)
        else:
            self.clear_preview()
    
    def clear_preview(self):
        self._preview_image = None
        self._preview_label.config(image="")
    
    def prompt_erase_metadata_dialog(self) -> bool:
        return messagebox.askyesno(
            title="Erase Metadata",
            icon="question",
            message="Are you sure you want to erase metadata from selected files? " \
            "This action cannot be undone. Try erasing metadata from copies of the selected files first. " \
            "By continuing, you understand the risks and do not hold the creator responsible " \
            "for any unforeseen consequences."
        )

class LogLevel(Enum):
    LOGGING = "LOG"
    WARNING = "WRN"
    ERROR = "ERR"
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from app.resizer import ImageResizer
from app.utils import SUPPORTED_EXTENSIONS, is_supported_image

PRESETS = {
    "Custom": None,
    "1920 x 1080 (FHD)": (1920, 1080),
    "1280 x 720 (HD)": (1280, 720),
    "3840 x 2160 (4K UHD)": (3840, 2160),
    "1080 x 1080 (Square)": (1080, 1080),
    "800 x 600 (VGA)": (800, 600),
}


class ResizerUI:
    """Modern Tkinter Graphical Interface for Image Resizer."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Image Resizer Studio")
        self.root.geometry("680x620")
        self.root.minsize(600, 550)

        self.selected_files = []
        self.output_dir = os.path.join(os.path.expanduser("~"), "Resized_Images")

        self._configure_styles()
        self._build_ui()

    def _configure_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#f5f5f7")
        self.style.configure("TLabelframe", background="#f5f5f7", relief="groove")
        self.style.configure("TLabelframe.Label", background="#f5f5f7", font=("Segoe UI", 10, "bold"))
        self.style.configure("TLabel", background="#f5f5f7", font=("Segoe UI", 9))
        self.style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), background="#f5f5f7")
        self.style.configure("TButton", font=("Segoe UI", 9))
        self.style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build_ui(self):
        main_container = ttk.Frame(self.root, padding="15")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Header
        header = ttk.Label(main_container, text="🖼️ Image Resizer Studio", style="Header.TLabel")
        header.pack(anchor="w", pady=(0, 10))

        # File Selection Frame
        file_frame = ttk.LabelFrame(main_container, text=" Files Selection ", padding="10")
        file_frame.pack(fill=tk.X, pady=5)

        btn_box = ttk.Frame(file_frame)
        btn_box.pack(fill=tk.X)

        ttk.Button(btn_box, text="Select Image(s)", command=self._browse_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_box, text="Select Folder", command=self._browse_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_box, text="Clear List", command=self._clear_files).pack(side=tk.RIGHT)

        self.lbl_file_count = ttk.Label(file_frame, text="No files selected", foreground="#666666")
        self.lbl_file_count.pack(anchor="w", pady=(8, 0))

        # Resize Settings Frame
        settings_frame = ttk.LabelFrame(main_container, text=" Resize Settings ", padding="10")
        settings_frame.pack(fill=tk.X, pady=5)

        # Mode Selection
        mode_box = ttk.Frame(settings_frame)
        mode_box.pack(fill=tk.X, pady=(0, 8))

        self.resize_mode = tk.StringVar(value="dimensions")
        ttk.Radiobutton(mode_box, text="Dimensions (px)", value="dimensions", variable=self.resize_mode, command=self._toggle_mode).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(mode_box, text="Percentage (%)", value="percentage", variable=self.resize_mode, command=self._toggle_mode).pack(side=tk.LEFT)

        # Preset Selector
        preset_box = ttk.Frame(settings_frame)
        preset_box.pack(fill=tk.X, pady=3)
        ttk.Label(preset_box, text="Preset:").pack(side=tk.LEFT, padx=(0, 10))
        self.combo_presets = ttk.Combobox(preset_box, values=list(PRESETS.keys()), state="readonly", width=25)
        self.combo_presets.current(0)
        self.combo_presets.pack(side=tk.LEFT)
        self.combo_presets.bind("<<ComboboxSelected>>", self._on_preset_change)

        # Dimension Inputs
        self.dim_frame = ttk.Frame(settings_frame)
        self.dim_frame.pack(fill=tk.X, pady=5)

        ttk.Label(self.dim_frame, text="Width:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.ent_width = ttk.Entry(self.dim_frame, width=10)
        self.ent_width.grid(row=0, column=1, padx=(0, 15))

        ttk.Label(self.dim_frame, text="Height:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.ent_height = ttk.Entry(self.dim_frame, width=10)
        self.ent_height.grid(row=0, column=3, padx=(0, 15))

        self.var_aspect = tk.BooleanVar(value=True)
        self.chk_aspect = ttk.Checkbutton(self.dim_frame, text="Keep Aspect Ratio", variable=self.var_aspect)
        self.chk_aspect.grid(row=0, column=4, padx=5)

        # Percentage Inputs
        self.scale_frame = ttk.Frame(settings_frame)
        ttk.Label(self.scale_frame, text="Scale (%):").pack(side=tk.LEFT, padx=(0, 5))
        self.ent_scale = ttk.Entry(self.scale_frame, width=10)
        self.ent_scale.insert(0, "50")
        self.ent_scale.pack(side=tk.LEFT)

        # Format & Output Options
        opt_frame = ttk.LabelFrame(main_container, text=" Output Options ", padding="10")
        opt_frame.pack(fill=tk.X, pady=5)

        grid_opt = ttk.Frame(opt_frame)
        grid_opt.pack(fill=tk.X)

        ttk.Label(grid_opt, text="Format:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.combo_format = ttk.Combobox(grid_opt, values=["Original", "JPEG", "PNG", "WEBP", "BMP"], state="readonly", width=12)
        self.combo_format.current(0)
        self.combo_format.grid(row=0, column=1, padx=(0, 20), sticky="w")

        ttk.Label(grid_opt, text="Quality (1-100):").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.slider_quality = ttk.Scale(grid_opt, from_=10, to=100, value=90, orient=tk.HORIZONTAL, length=140)
        self.slider_quality.grid(row=0, column=3, sticky="w")

        # Output Directory
        out_dir_box = ttk.Frame(opt_frame)
        out_dir_box.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(out_dir_box, text="Save to:").pack(side=tk.LEFT, padx=(0, 5))
        self.lbl_out_dir = ttk.Label(out_dir_box, text=self.output_dir, font=("Segoe UI", 8, "italic"), foreground="#333333")
        self.lbl_out_dir.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(out_dir_box, text="Change Folder", command=self._browse_output_dir).pack(side=tk.RIGHT)

        # Action Section
        action_frame = ttk.Frame(main_container)
        action_frame.pack(fill=tk.X, pady=10)

        self.btn_resize = ttk.Button(action_frame, text="🚀 Process Images", style="Accent.TButton", command=self._start_resize_thread)
        self.btn_resize.pack(fill=tk.X, ipady=5)

        # Progress Bar & Log
        self.progress = ttk.Progressbar(main_container, mode="determinate")
        self.progress.pack(fill=tk.X, pady=(5, 5))

        self.txt_log = tk.Text(main_container, height=6, font=("Consolas", 8), bg="#ffffff", relief="solid", bd=1)
        self.txt_log.pack(fill=tk.BOTH, expand=True)

    def _toggle_mode(self):
        mode = self.resize_mode.get()
        if mode == "dimensions":
            self.scale_frame.pack_forget()
            self.dim_frame.pack(fill=tk.X, pady=5)
        else:
            self.dim_frame.pack_forget()
            self.scale_frame.pack(fill=tk.X, pady=5)

    def _on_preset_change(self, event):
        selected = self.combo_presets.get()
        dim = PRESETS.get(selected)
        if dim:
            self.resize_mode.set("dimensions")
            self._toggle_mode()
            self.ent_width.delete(0, tk.END)
            self.ent_width.insert(0, str(dim[0]))
            self.ent_height.delete(0, tk.END)
            self.ent_height.insert(0, str(dim[1]))

    def _browse_files(self):
        filetypes = [("Image files", "*.jpg *.jpeg *.png *.webp *.bmp *.tiff"), ("All files", "*.*")]
        files = filedialog.askopenfilenames(title="Select Images", filetypes=filetypes)
        if files:
            self.selected_files.extend([f for f in files if f not in self.selected_files])
            self._update_file_count()

    def _browse_folder(self):
        folder = filedialog.askdirectory(title="Select Image Folder")
        if folder:
            found = []
            for root_dir, _, filenames in os.walk(folder):
                for f in filenames:
                    if is_supported_image(f):
                        found.append(os.path.join(root_dir, f))
            self.selected_files.extend([f for f in found if f not in self.selected_files])
            self._update_file_count()

    def _clear_files(self):
        self.selected_files.clear()
        self._update_file_count()
        self.txt_log.delete("1.0", tk.END)

    def _update_file_count(self):
        count = len(self.selected_files)
        self.lbl_file_count.config(text=f"{count} file(s) selected")

    def _browse_output_dir(self):
        folder = filedialog.askdirectory(title="Select Output Directory")
        if folder:
            self.output_dir = folder
            self.lbl_out_dir.config(text=self.output_dir)

    def _log(self, message: str):
        self.txt_log.insert(tk.END, message + "\n")
        self.txt_log.see(tk.END)

    def _start_resize_thread(self):
        if not self.selected_files:
            messagebox.showwarning("Warning", "Please select at least one image file.")
            return

        mode = self.resize_mode.get()
        target_w, target_h, scale = None, None, None

        try:
            if mode == "dimensions":
                w_str = self.ent_width.get().strip()
                h_str = self.ent_height.get().strip()
                if w_str:
                    target_w = int(w_str)
                if h_str:
                    target_h = int(h_str)
                if not target_w and not target_h:
                    messagebox.showerror("Error", "Please specify width or height.")
                    return
            else:
                scale = float(self.ent_scale.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Width, Height, and Scale must be valid numbers.")
            return

        self.btn_resize.config(state=tk.DISABLED)
        self.progress["value"] = 0
        self.txt_log.delete("1.0", tk.END)

        thread = threading.Thread(
            target=self._run_resizing,
            args=(target_w, target_h, scale),
            daemon=True,
        )
        thread.start()

    def _run_resizing(self, target_w, target_h, scale):
        out_fmt = self.combo_format.get()
        quality = int(self.slider_quality.get())
        keep_aspect = self.var_aspect.get()

        def update_progress(current, total, msg):
            self.root.after(0, self._log, msg)
            pct = (current / total) * 100
            self.root.after(0, lambda: self.progress.config(value=pct))

        ImageResizer.batch_resize(
            file_paths=self.selected_files,
            output_dir=self.output_dir,
            target_width=target_w,
            target_height=target_h,
            keep_aspect=keep_aspect,
            scale_percent=scale,
            out_format=out_fmt,
            quality=quality,
            progress_callback=update_progress,
        )

        self.root.after(0, lambda: self.btn_resize.config(state=tk.NORMAL))
        self.root.after(
            0,
            lambda: messagebox.showinfo("Complete", f"Processing finished! Saved to:\n{self.output_dir}"),
        )

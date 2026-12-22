"""Graphical interface for the Rail Fence Cipher project."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from file_processor import process_file
from rail_fence import validate_key


class RailFenceGUI:
    def __init__(self, root):
        self.root = root
        root.title("Rail Fence Cipher - File Encryption Tool")
        root.geometry("940x740")
        root.minsize(740, 650)
        root.configure(bg="#eef2f6")
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#eef2f6")
        style.configure("TLabel", background="#eef2f6", foreground="#24364b", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10), padding=7)
        style.configure("Accent.TButton", background="#225d93", foreground="white")
        style.map("Accent.TButton", background=[("active", "#17466f")])

        header = tk.Frame(root, bg="#16334f", padx=24, pady=17)
        header.pack(fill="x")
        tk.Label(header, text="Rail Fence Cipher", bg="#16334f", fg="white",
                 font=("Arial", 22, "bold")).pack(anchor="w")
        tk.Label(header, text="CS433 Computer Security | File Encryption and Decryption",
                 bg="#16334f", fg="#c4d9ec", font=("Arial", 10)).pack(anchor="w", pady=(4, 0))

        main = ttk.Frame(root, padding=16)
        main.pack(fill="both", expand=True)
        settings = ttk.Frame(main)
        settings.pack(fill="x", pady=(0, 12))
        ttk.Label(settings, text="Key (number of rails):").pack(side="left")
        self.key = tk.StringVar(value="3")
        ttk.Entry(settings, textvariable=self.key, width=8).pack(side="left", padx=8)
        ttk.Label(settings, text="Use an integer of 2 or more.").pack(side="left", padx=8)

        self.file_tab = ttk.Frame(main, padding=12)
        self.file_tab.pack(fill="both", expand=True)

        self.build_file_tab()
        self.status = tk.StringVar(value="Ready")
        ttk.Label(main, textvariable=self.status, wraplength=850).pack(fill="x", pady=(9, 0))


    def text_area(self, parent, row, column, padx, height, span=1, wrap="word"):
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=column, columnspan=span, sticky="nsew", padx=padx)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        area = tk.Text(frame, wrap=wrap, height=height, font=("Consolas", 11),
                       bg="white", fg="#16334f", relief="solid", bd=1, padx=9, pady=9,
                       undo=True)
        area.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=area.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        area.configure(yscrollcommand=scroll.set)
        if wrap == "none":
            horizontal = ttk.Scrollbar(frame, orient="horizontal", command=area.xview)
            horizontal.grid(row=1, column=0, sticky="ew")
            area.configure(xscrollcommand=horizontal.set)
        return area

    def build_file_tab(self):
        tab = self.file_tab
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(7, weight=1)
        self.source = tk.StringVar()
        self.destination = tk.StringVar()
        self.mode = tk.StringVar(value="Encrypt")
        self.source_kind = tk.StringVar(value="file")
        ttk.Label(tab, text="Select a file or folder to encrypt or decrypt.", wraplength=700).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))
        ttk.Label(tab, text="Source:").grid(row=1, column=0, sticky="w")
        ttk.Entry(tab, textvariable=self.source, state="readonly").grid(row=1, column=1, sticky="ew", padx=8)
        buttons = ttk.Frame(tab)
        buttons.grid(row=1, column=2)
        ttk.Button(buttons, text="Select file", command=self.select_file).pack(side="left", padx=(0, 4))
        ttk.Button(buttons, text="Select folder", command=self.select_folder).pack(side="left")
        ttk.Label(tab, text="Output folder:").grid(row=2, column=0, sticky="w", pady=10)
        ttk.Entry(tab, textvariable=self.destination, state="readonly").grid(row=2, column=1, sticky="ew", padx=8)
        ttk.Button(tab, text="Browse", command=self.select_destination).grid(row=2, column=2, sticky="w")
        ttk.Label(tab, text="Operation:").grid(row=3, column=0, sticky="w")
        ttk.Combobox(tab, textvariable=self.mode, values=("Encrypt", "Decrypt"), state="readonly", width=16).grid(row=3, column=1, sticky="w", padx=8)
        ttk.Button(tab, text="Process files", style="Accent.TButton", command=self.run_files).grid(row=4, column=1, sticky="w", padx=8, pady=12)
        ttk.Label(tab, text="Original files are not modified. New files are saved in the selected output folder.", wraplength=650).grid(row=5, column=0, columnspan=3, sticky="w", pady=(0, 10))
        ttk.Label(tab, text="Processing log").grid(row=6, column=0, columnspan=3, sticky="w")
        self.log = self.text_area(tab, 7, 0, (0, 0), 8, span=3)
        self.log.config(state="disabled")

    def get_key(self):
        raw = self.key.get().strip()
        try:
            rails = int(raw)
        except ValueError:
           raise ValueError("The key must be an integer.")
        return validate_key(rails)

    def replace_text(self, widget, value):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", value)
        widget.config(state="disabled")

    def select_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if path:
            self.source.set(path)
            self.source_kind.set("file")

    def select_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.source.set(path)
            self.source_kind.set("folder")

    def select_destination(self):
        path = filedialog.askdirectory()
        if path:
            self.destination.set(path)

    def run_files(self):
        try:
            rails = self.get_key()
            if not self.source.get() or not self.destination.get():
                raise ValueError("Select a source and an output folder first.")
            source = Path(self.source.get())
            destination = Path(self.destination.get())
            if not destination.is_dir():
                raise ValueError("The output folder does not exist.")
            if self.source_kind.get() == "folder":
                if not source.is_dir():
                    raise ValueError("The source folder does not exist.")
                files = sorted(p for p in source.iterdir() if p.is_file() and p.suffix.lower() == ".txt")
            else:
                if not source.is_file() or source.suffix.lower() != ".txt":
                    raise ValueError("Select a valid .txt file.")
                files = [source]
            if not files:
                raise ValueError("No text files were found in the selected folder.")
            messages = []
            completed = 0
            for file in files:
                try:
                   output = process_file(file, destination, rails, self.mode.get())
                   messages.append(f"OK: {file.name} -> {output.name}")
                   completed += 1
                except (OSError, ValueError) as error:
                    messages.append(f"FAILED: {file.name}: {error}")
            self.replace_text(self.log, "\n".join(messages))
            self.status.set(f"Processed {completed} of {len(files)} files successfully.")
        except (OSError, ValueError) as error:
            self.status.set("File operation failed.")
            messagebox.showerror("File processing error", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = RailFenceGUI(root)
    root.mainloop()

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    BaseTk = TkinterDnD.Tk
except Exception:
    DND_FILES = None
    BaseTk = tk.Tk

APP_TITLE = "PDF Merger — Gokul Charan"
SUPPORTED = [("PDF & Images", "*.pdf *.jpg *.jpeg *.png *.bmp *.webp"), ("PDF", "*.pdf"), ("Images", "*.jpg *.jpeg *.png *.bmp *.webp"), ("All files", "*.*")]

class App(BaseTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("760x560")
        self.minsize(640, 460)
        self.configure(bg="#0B1220")
        self.files = []
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 11, "bold"), padding=10)
        tk.Label(self, text="📄  PDF Merger", font=("Segoe UI", 28, "bold"), fg="white", bg="#0B1220").pack(pady=(22, 2))
        tk.Label(self, text="Drag & drop PDF, JPG, PNG files here — or click Add files", font=("Segoe UI", 12), fg="#94A3B8", bg="#0B1220").pack(pady=(0, 16))
        frame = tk.Frame(self, bg="#16213A", highlightbackground="#2A3A5F", highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=22, pady=6)
        self.listbox = tk.Listbox(frame, font=("Segoe UI", 11), bg="#0F1930", fg="white", selectbackground="#2563EB", activestyle="none", borderwidth=0)
        self.listbox.pack(fill="both", expand=True, padx=14, pady=14)
        self.status = tk.Label(self, text="No files added", font=("Segoe UI", 11), fg="#A7F3D0", bg="#0B1220")
        self.status.pack(pady=8)
        row = tk.Frame(self, bg="#0B1220"); row.pack(pady=6)
        ttk.Button(row, text="➕ Add files", command=self.add_files).grid(row=0, column=0, padx=5)
        ttk.Button(row, text="⬆ Move up", command=lambda: self.move(-1)).grid(row=0, column=1, padx=5)
        ttk.Button(row, text="⬇ Move down", command=lambda: self.move(1)).grid(row=0, column=2, padx=5)
        ttk.Button(row, text="✕ Remove", command=self.remove).grid(row=0, column=3, padx=5)
        ttk.Button(row, text="Clear", command=self.clear).grid(row=0, column=4, padx=5)
        merge = tk.Button(self, text="MERGE INTO ONE PDF", font=("Segoe UI", 14, "bold"), fg="white", bg="#059669", activebackground="#047857", borderwidth=0, padx=28, pady=14, command=self.merge)
        merge.pack(pady=(10, 22))
        if DND_FILES:
            for widget in (self, frame, self.listbox):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", self.on_drop)

    def on_drop(self, event):
        for path in self.tk.splitlist(event.data):
            if os.path.isfile(path) and path not in self.files:
                self.files.append(path)
        self.refresh()

    def refresh(self):
        self.listbox.delete(0, tk.END)
        for i, path in enumerate(self.files, 1):
            self.listbox.insert(tk.END, f"{i}.  {os.path.basename(path)}")
        self.status.config(text=f"{len(self.files)} file(s) ready" if self.files else "No files added")

    def add_files(self):
        paths = filedialog.askopenfilenames(title="Select PDF / image files", filetypes=SUPPORTED)
        for p in paths:
            if p not in self.files:
                self.files.append(p)
        self.refresh()

    def selected(self):
        sel = self.listbox.curselection()
        return sel[0] if sel else None

    def move(self, delta):
        i = self.selected()
        if i is None: return
        j = i + delta
        if 0 <= j < len(self.files):
            self.files[i], self.files[j] = self.files[j], self.files[i]
            self.refresh(); self.listbox.selection_set(j)

    def remove(self):
        i = self.selected()
        if i is not None:
            del self.files[i]; self.refresh()

    def clear(self):
        self.files.clear(); self.refresh()

    def merge(self):
        if fitz is None:
            messagebox.showerror(APP_TITLE, "PyMuPDF is missing."); return
        if not self.files:
            messagebox.showwarning(APP_TITLE, "Add at least one file first."); return
        out = filedialog.asksaveasfilename(title="Save merged PDF", defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="merged.pdf")
        if not out: return
        try:
            doc = fitz.open()
            for path in self.files:
                ext = os.path.splitext(path)[1].lower()
                if ext == ".pdf":
                    with fitz.open(path) as src:
                        doc.insert_pdf(src)
                else:
                    with fitz.open(path) as img:
                        pdf_bytes = img.convert_to_pdf()
                    with fitz.open("pdf", pdf_bytes) as src:
                        doc.insert_pdf(src)
            doc.save(out, garbage=4, deflate=True)
            pages = doc.page_count
            doc.close()
            messagebox.showinfo(APP_TITLE, f"Done!\n{pages} page(s) merged into:\n{out}")
            self.status.config(text=f"✅ Saved {pages} page(s): {os.path.basename(out)}")
        except Exception as e:
            messagebox.showerror(APP_TITLE, f"Could not merge:\n{e}")

if __name__ == "__main__":
    App().mainloop()

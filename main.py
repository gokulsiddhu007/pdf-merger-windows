import io
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None
try:
    from PIL import Image, ImageTk
except Exception:
    Image = ImageTk = None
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
        self.geometry("920x700")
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
        self.canvas = tk.Canvas(frame, bg="#0F1930", highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.cards_frame = tk.Frame(self.canvas, bg="#0F1930")
        self.cards_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=14)
        scrollbar.pack(side="right", fill="y", pady=14)
        self.thumb_refs = []
        self.drag_index = None
        self.status = tk.Label(self, text="No files added", font=("Segoe UI", 11), fg="#A7F3D0", bg="#0B1220")
        self.status.pack(pady=8)
        row = tk.Frame(self, bg="#0B1220"); row.pack(pady=6)
        ttk.Button(row, text="➕ Add files", command=self.add_files).grid(row=0, column=0, padx=5)
        ttk.Button(row, text="Clear all", command=self.clear).grid(row=0, column=1, padx=5)
        merge = tk.Button(self, text="MERGE INTO ONE PDF", font=("Segoe UI", 14, "bold"), fg="white", bg="#059669", activebackground="#047857", borderwidth=0, padx=28, pady=14, command=self.merge)
        merge.pack(pady=(10, 22))
        if DND_FILES:
            for widget in (self, frame, self.canvas):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", self.on_drop)
        self.refresh()

    def add_files(self):
        paths = filedialog.askopenfilenames(title="Select PDF / image files", filetypes=SUPPORTED)
        for path in paths:
            if path not in self.files:
                self.files.append(path)
        self.refresh()

    def on_drop(self, event):
        for path in self.tk.splitlist(event.data):
            if os.path.isfile(path) and path not in self.files:
                self.files.append(path)
        self.refresh()

    def thumbnail(self, path):
        if Image is None or fitz is None:
            return None
        try:
            ext = os.path.splitext(path)[1].lower()
            if ext == ".pdf":
                with fitz.open(path) as doc:
                    page = doc[0]
                    pix = page.get_pixmap(matrix=fitz.Matrix(0.35, 0.35))
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
            else:
                img = Image.open(path)
            img.thumbnail((110, 130))
            photo = ImageTk.PhotoImage(img)
            self.thumb_refs.append(photo)
            return photo
        except Exception:
            return None

    def refresh(self):
        for child in self.cards_frame.winfo_children():
            child.destroy()
        self.thumb_refs = []
        if not self.files:
            tk.Label(self.cards_frame, text="Drag files here\nPDF • JPG • PNG", font=("Segoe UI", 16), fg="#64748B", bg="#0F1930").grid(row=0, column=0, padx=40, pady=60)
        cols = 4
        for i, path in enumerate(self.files):
            card = tk.Frame(self.cards_frame, bg="#1E293B", highlightbackground="#334155", highlightthickness=1, cursor="hand2")
            card.grid(row=i // cols, column=i % cols, padx=8, pady=8, sticky="n")
            photo = self.thumbnail(path)
            if photo:
                tk.Label(card, image=photo, bg="#1E293B").pack(padx=8, pady=(8, 2))
            else:
                tk.Label(card, text="📄", font=("Segoe UI", 34), bg="#1E293B").pack(padx=8, pady=(8, 2))
            tk.Label(card, text=f"{i+1}. {os.path.basename(path)}", font=("Segoe UI", 9), fg="white", bg="#1E293B", wraplength=130).pack(padx=6)
            btns = tk.Frame(card, bg="#1E293B"); btns.pack(pady=6)
            for label, action in [("👁", lambda i=i: self.view_document(i)), ("⏮", lambda i=i: self.move_to(i, 0)), ("⬆", lambda i=i: self.move(i, -1)), ("⬇", lambda i=i: self.move(i, 1)), ("⏭", lambda i=i: self.move_to(i, len(self.files)-1)), ("✕", lambda i=i: self.remove(i))]:
                tk.Button(btns, text=label, font=("Segoe UI", 10), fg="white", bg="#334155", activebackground="#2563EB", borderwidth=0, padx=5, pady=2, command=action).pack(side="left", padx=2)
            card.card_index = i
            # Bind drag to the card and its labels (not the buttons), and
            # resolve the drop target from the pointer position on release:
            # Tk sends the release to the pressed widget, not the one under
            # the pointer, so the target must be looked up by coordinates.
            for widget in [card] + [w for w in card.winfo_children() if not isinstance(w, tk.Frame)]:
                widget.bind("<ButtonPress-1>", lambda e, i=i: setattr(self, "drag_index", i))
                widget.bind("<Double-Button-1>", lambda e, i=i: self.view_document(i))
                widget.bind("<ButtonRelease-1>", self.drop_at_pointer)
        self.status.config(text=f"{len(self.files)} file(s) ready — double-click / 👁 to view, drag cards or use ⏮ ⬆ ⬇ ⏭ to reorder" if self.files else "No files added")

    def drop_at_pointer(self, event):
        widget = self.winfo_containing(event.x_root, event.y_root)
        while widget is not None and not hasattr(widget, "card_index"):
            widget = widget.master
        if widget is not None:
            self.drop_on(widget.card_index)
        else:
            self.drag_index = None

    def drop_on(self, target):
        src = self.drag_index
        self.drag_index = None
        if src is None or src == target:
            return
        item = self.files.pop(src)
        self.files.insert(target, item)
        self.refresh()

    def move_to(self, i, target):
        item = self.files.pop(i)
        self.files.insert(target, item)
        self.refresh()

    def move(self, i, delta):
        j = i + delta
        if 0 <= j < len(self.files):
            self.files[i], self.files[j] = self.files[j], self.files[i]
            self.refresh()

    def remove(self, i):
        del self.files[i]
        self.refresh()

    def clear(self):
        self.files.clear(); self.refresh()


    def view_document(self, index):
        path = self.files[index]
        win = tk.Toplevel(self)
        win.title(os.path.basename(path))
        win.geometry("900x800")
        win.configure(bg="#0F172A")
        state = {"page": 0, "zoom": 1.0, "photo": None}
        header = tk.Frame(win, bg="#0F172A"); header.pack(fill="x", padx=12, pady=8)
        title = tk.Label(header, text=os.path.basename(path), font=("Segoe UI", 13, "bold"), fg="white", bg="#0F172A"); title.pack(side="left")
        page_label = tk.Label(header, text="", font=("Segoe UI", 11), fg="#94A3B8", bg="#0F172A"); page_label.pack(side="right")
        canvas = tk.Canvas(win, bg="#1E293B", highlightthickness=0)
        vs = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        hs = ttk.Scrollbar(win, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        canvas.pack(fill="both", expand=True, padx=12)
        vs.pack(side="right", fill="y"); hs.pack(fill="x", padx=12)
        controls = tk.Frame(win, bg="#0F172A"); controls.pack(fill="x", padx=12, pady=10)
        def render():
            try:
                ext = os.path.splitext(path)[1].lower()
                if ext == ".pdf":
                    with fitz.open(path) as doc:
                        total = len(doc)
                        state["page"] = max(0, min(state["page"], total - 1))
                        page = doc[state["page"]]
                        pix = page.get_pixmap(matrix=fitz.Matrix(1.6 * state["zoom"], 1.6 * state["zoom"]))
                        img = Image.open(io.BytesIO(pix.tobytes("png")))
                        page_label.config(text=f"Page {state['page']+1} / {total}")
                else:
                    img = Image.open(path).convert("RGB")
                    w = int(img.width * state["zoom"]); h = int(img.height * state["zoom"])
                    img = img.resize((max(1,w), max(1,h)))
                    page_label.config(text="Image")
                state["photo"] = ImageTk.PhotoImage(img)
                canvas.delete("all")
                canvas.create_image(10, 10, anchor="nw", image=state["photo"])
                canvas.configure(scrollregion=(0, 0, img.width + 20, img.height + 20))
            except Exception as exc:
                page_label.config(text=str(exc))
        for label, cmd in [("◀ Prev", lambda: (state.update(page=state["page"]-1), render())),
                           ("Next ▶", lambda: (state.update(page=state["page"]+1), render())),
                           ("－ Zoom", lambda: (state.update(zoom=max(0.3, state["zoom"]-0.2)), render())),
                           ("＋ Zoom", lambda: (state.update(zoom=min(3.0, state["zoom"]+0.2)), render())),
                           ("Close", win.destroy)]:
            ttk.Button(controls, text=label, command=cmd).pack(side="left", padx=4)
        render()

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

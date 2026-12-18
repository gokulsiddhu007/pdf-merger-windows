import datetime
import io
import random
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
        self.configure(bg="#F5F5F5")
        self.files = []
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 11, "bold"), padding=10)
        top = tk.Frame(self, bg="#2D2D2D"); top.pack(fill="x")
        tk.Label(top, text="  PDF Merger", font=("Segoe UI", 13, "bold"), fg="white", bg="#2D2D2D").pack(side="left", pady=10)
        tk.Label(top, text="Combine files  ", font=("Segoe UI", 11), fg="#CCCCCC", bg="#2D2D2D").pack(side="right", pady=10)
        tk.Label(self, text="Combine files", font=("Segoe UI", 28, "bold"), fg="#1D1D1F", bg="#F5F5F5").pack(pady=(22, 2))
        tk.Label(self, text="Add files, drag to reorder, then combine into one PDF.", font=("Segoe UI", 12), fg="#6E6E73", bg="#F5F5F5").pack(pady=(0, 16))
        frame = tk.Frame(self, bg="#FFFFFF", highlightbackground="#D6D6D6", highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=22, pady=6)
        self.canvas = tk.Canvas(frame, bg="#FFFFFF", highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.cards_frame = tk.Frame(self.canvas, bg="#FFFFFF")
        self.cards_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=14)
        scrollbar.pack(side="right", fill="y", pady=14)
        self.thumb_refs = []
        self.drag_index = None
        self.status = tk.Label(self, text="No files added", font=("Segoe UI", 11), fg="#6E6E73", bg="#F5F5F5")
        self.status.pack(pady=8)
        row = tk.Frame(self, bg="#F5F5F5"); row.pack(pady=6)
        ttk.Button(row, text="➕ Add files", command=self.add_files).grid(row=0, column=0, padx=5)
        ttk.Button(row, text="Clear all", command=self.clear).grid(row=0, column=1, padx=5)
        merge = tk.Button(self, text="Combine", font=("Segoe UI", 14, "bold"), fg="white", bg="#1473E6", activebackground="#0D66D0", borderwidth=0, padx=28, pady=14, command=self.merge)
        merge.pack(pady=(10, 22))
        if DND_FILES:
            for widget in (self, frame, self.canvas):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", self.on_drop)
        self.refresh()

    def add_files(self):
        paths = filedialog.askopenfilenames(title="Select PDF / image files", filetypes=SUPPORTED)
        added = 0
        for path in paths:
            if path not in self.files:
                self.files.append(path); added += 1
        self.refresh()

    def on_drop(self, event):
        added = 0
        for path in self.tk.splitlist(event.data):
            if os.path.isfile(path) and path not in self.files:
                self.files.append(path); added += 1
        self.refresh()


    def bubble_burst(self, count=1):
        """Bubbly pop animation when files are dropped / uploaded."""
        try:
            w, h = max(self.winfo_width(), 900), max(self.winfo_height(), 650)
            overlay = tk.Canvas(self, width=w, height=h, highlightthickness=0, bg="#F5F5F7")
            # transparent-ish overlay on Windows; harmless elsewhere
            try: overlay.attributes("-transparentcolor", "#F5F5F7")
            except Exception: pass
            overlay.place(x=0, y=0, relwidth=1, relheight=1)
            overlay.lift()
            bubbles = []
            colors = ["#7DD3FC", "#A5B4FC", "#F9A8D4", "#6EE7B7", "#FCD34D", "#C4B5FD"]
            for _ in range(28 + count * 8):
                r = random.randint(8, 34)
                x = random.randint(30, w - 30); y = h - random.randint(0, 120)
                c = random.choice(colors)
                oid = overlay.create_oval(x-r, y-r, x+r, y+r, outline=c, width=3)
                shine = overlay.create_oval(x-r//2, y-r//2, x-r//4, y-r//4, fill="white", outline="")
                bubbles.append([oid, shine, x, y, r, random.uniform(2.5, 6), random.uniform(-1.4, 1.4)])
            label = overlay.create_text(w//2, h//2, text=f"🫧 {count} file(s) added!", font=("Segoe UI", 24, "bold"), fill="#0071E3")
            steps = [0]
            def tick():
                steps[0] += 1
                for b in bubbles:
                    b[3] -= b[5]; b[2] += b[6] + (1.2 if steps[0] % 8 < 4 else -1.2)
                    r = b[4] + (2 if steps[0] % 6 == 0 else 0)
                    overlay.coords(b[0], b[2]-r, b[3]-r, b[2]+r, b[3]+r)
                    overlay.coords(b[1], b[2]-r//2, b[3]-r//2, b[2]-r//4, b[3]-r//4)
                if steps[0] == 18:
                    overlay.delete(label)
                if steps[0] < 55:
                    self.after(28, tick)
                else:
                    overlay.destroy()
            tick()
        except Exception:
            pass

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
            tk.Label(self.cards_frame, text="Drag files here\nPDF • JPG • PNG", font=("Segoe UI", 16), fg="#6E6E73", bg="#FFFFFF").grid(row=0, column=0, padx=40, pady=60)
        cols = 4
        for i, path in enumerate(self.files):
            card = tk.Frame(self.cards_frame, bg="#FFFFFF", highlightbackground="#D2D2D7", highlightthickness=1, cursor="hand2")
            card.grid(row=i // cols, column=i % cols, padx=8, pady=8, sticky="n")
            photo = self.thumbnail(path)
            if photo:
                tk.Label(card, image=photo, bg="#FFFFFF").pack(padx=8, pady=(8, 2))
            else:
                tk.Label(card, text="📄", font=("Segoe UI", 34), bg="#FFFFFF").pack(padx=8, pady=(8, 2))
            tk.Label(card, text=f"{i+1}. {os.path.basename(path)}", font=("Segoe UI", 9), fg="#1D1D1F", bg="#FFFFFF", wraplength=130).pack(padx=6)
            btns = tk.Frame(card, bg="#FFFFFF"); btns.pack(pady=6)
            for label, action in [("👁", lambda i=i: self.view_document(i)), ("⏮", lambda i=i: self.move_to(i, 0)), ("⬆", lambda i=i: self.move(i, -1)), ("⬇", lambda i=i: self.move(i, 1)), ("⏭", lambda i=i: self.move_to(i, len(self.files)-1)), ("✕", lambda i=i: self.remove(i))]:
                tk.Button(btns, text=label, font=("Segoe UI", 10), fg="#1D1D1F", bg="#E8E8ED", activebackground="#D1D1D6", borderwidth=0, padx=5, pady=2, command=action).pack(side="left", padx=2)
            card.card_index = i
            # Bind drag to the card and its labels (not the buttons), and
            # resolve the drop target from the pointer position on release:
            # Tk sends the release to the pressed widget, not the one under
            # the pointer, so the target must be looked up by coordinates.
            for widget in [card] + [w for w in card.winfo_children() if not isinstance(w, tk.Frame)]:
                widget.bind("<ButtonPress-1>", lambda e, i=i, c=card: self.start_drag(e, i, c))
                widget.bind("<B1-Motion>", self.drag_motion)
                widget.bind("<Double-Button-1>", lambda e, i=i: self.view_document(i))
                widget.bind("<ButtonRelease-1>", self.drop_at_pointer)
        self.status.config(text=f"{len(self.files)} file(s) ready — double-click / 👁 to view, drag cards or use ⏮ ⬆ ⬇ ⏭ to reorder" if self.files else "No files added")

    def start_drag(self, event, index, card):
        self.drag_index = index
        self._drag_card = card
        self._drag_start = (event.x_root, event.y_root)
        self._ghost = None

    def drag_motion(self, event):
        if self.drag_index is None:
            return
        sx, sy = getattr(self, "_drag_start", (event.x_root, event.y_root))
        if abs(event.x_root - sx) + abs(event.y_root - sy) < 6:
            return
        # Floating ghost follows the pointer so the move is visible.
        if getattr(self, "_ghost", None) is None:
            ghost = tk.Toplevel(self)
            ghost.overrideredirect(True)
            ghost.attributes("-alpha", 0.85)
            name = os.path.basename(self.files[self.drag_index])
            tk.Label(ghost, text=f"📄 {name}", font=("Segoe UI", 11, "bold"),
                     fg="#1D1D1F", bg="#EAF2FE", highlightbackground="#1473E6",
                     highlightthickness=2, padx=14, pady=10).pack()
            self._ghost = ghost
            if getattr(self, "_drag_card", None) is not None:
                self._drag_card.configure(highlightbackground="#1473E6", highlightthickness=2)
        self._ghost.geometry(f"+{event.x_root + 14}+{event.y_root + 14}")
        # Highlight the card under the pointer as the drop target.
        widget = self.winfo_containing(event.x_root, event.y_root)
        while widget is not None and not hasattr(widget, "card_index"):
            widget = widget.master
        for child in self.cards_frame.winfo_children():
            if hasattr(child, "card_index"):
                child.configure(highlightbackground="#1473E6" if child is widget else "#D2D2D7",
                                highlightthickness=2 if child is widget else 1)

    def drop_at_pointer(self, event):
        if getattr(self, "_ghost", None) is not None:
            self._ghost.destroy()
            self._ghost = None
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
        win.configure(bg="#F5F5F7")
        state = {"page": 0, "zoom": 1.0, "photo": None}
        header = tk.Frame(win, bg="#F5F5F7"); header.pack(fill="x", padx=12, pady=8)
        title = tk.Label(header, text=os.path.basename(path), font=("Segoe UI", 13, "bold"), fg="#1D1D1F", bg="#F5F5F7"); title.pack(side="left")
        page_label = tk.Label(header, text="", font=("Segoe UI", 11), fg="#6E6E73", bg="#F5F5F7"); page_label.pack(side="right")
        canvas = tk.Canvas(win, bg="#FFFFFF", highlightthickness=0)
        vs = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        hs = ttk.Scrollbar(win, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        canvas.pack(fill="both", expand=True, padx=12)
        vs.pack(side="right", fill="y"); hs.pack(fill="x", padx=12)
        controls = tk.Frame(win, bg="#F5F5F7"); controls.pack(fill="x", padx=12, pady=10)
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
        out = filedialog.asksaveasfilename(title="Save merged PDF", defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile=f"Combined_{datetime.date.today().isoformat()}.pdf")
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

import os
import tkinter as tk

from . import vcp as vcpmod
from .worker import Worker

FONT = ("Tahoma", 8)
FONTB = ("Tahoma", 8, "bold")
BG = "#f0f0f0"

class App:
    def __init__(self, root):
        self.root = root
        self.worker = Worker()
        self.worker.start()
        self.model = []
        self.cur = 0
        self.slider_vars = {}
        self.table_win = None
        self.table_tree = None

        root.title("Lumen - Monitor Control")
        root.geometry("480x660")
        root.minsize(440, 420)
        try:
            root.tk_setPalette(background=BG, foreground="#000000",
                               activeBackground="#d8d8d8", activeForeground="#000000")
        except Exception:
            pass
        root.option_add("*Font", "{Tahoma} 8")
        try:
            root.iconbitmap(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumen.ico"))
        except Exception:
            pass

        mbar = tk.Menu(root)
        m_file = tk.Menu(mbar, tearoff=0)
        m_file.add_command(label="Refresh", accelerator="F5", command=self.refresh)
        m_file.add_command(label="Read Current Values", command=self.read_values)
        m_file.add_separator()
        m_file.add_command(label="Exit", command=self.close)
        mbar.add_cascade(label="File", menu=m_file)
        m_view = tk.Menu(mbar, tearoff=0)
        m_view.add_command(label="VCP Feature Table...", command=self.open_vcp_table)
        mbar.add_cascade(label="View", menu=m_view)
        m_help = tk.Menu(mbar, tearoff=0)
        m_help.add_command(label="About Lumen...", command=self.about)
        mbar.add_cascade(label="Help", menu=m_help)
        root.config(menu=mbar)
        root.bind("<F5>", lambda e: self.refresh())

        tb = tk.Frame(root, relief="raised", bd=1)
        tb.pack(fill="x")
        tk.Button(tb, text="Refresh", width=8, command=self.refresh).pack(side="left", padx=2, pady=2)
        tk.Button(tb, text="VCP Table", width=9, command=self.open_vcp_table).pack(side="left", padx=(0, 2), pady=2)
        tk.Frame(tb, width=2, bd=1, relief="sunken").pack(side="left", fill="y", padx=3, pady=2)
        tk.Label(tb, text="Monitor:").pack(side="left", padx=(4, 2))
        self.mon_var = tk.StringVar(value="")
        self.mon_menu = tk.OptionMenu(tb, self.mon_var, "")
        self.mon_menu.config(width=22, anchor="w")
        self.mon_menu.pack(side="left", padx=2, pady=2)

        mid = tk.Frame(root, relief="sunken", bd=1)
        mid.pack(fill="both", expand=True, padx=3, pady=3)
        self.canvas = tk.Canvas(mid, highlightthickness=0, bg=BG)
        sb = tk.Scrollbar(mid, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=BG)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win, width=e.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units"))

        self.status = tk.Label(root, text=" Scanning for monitors...", relief="sunken",
                               bd=1, anchor="w")
        self.status.pack(fill="x", side="bottom")

        self._loading()
        self.worker.submit("enumerate")
        self.root.after(30, self._poll)

    def _poll(self):
        try:
            while True:
                msg = self.worker.out_q.get_nowait()
                if msg[0] == "monitors":
                    self.model = msg[1]
                    self._on_model()
                elif msg[0] == "value":
                    _, mid, code, cur, mx = msg
                    if mid == self.cur and code in self.slider_vars:
                        self.slider_vars[code].set(cur)
                elif msg[0] == "vcptable":
                    self._fill_table(msg[1], msg[2])
                elif msg[0] == "error":
                    self.status.config(text=" " + msg[1])
        except Exception:
            pass
        self.root.after(30, self._poll)

    def _loading(self):
        for w in self.inner.winfo_children():
            w.destroy()
        tk.Label(self.inner, text="Scanning for monitors...", bg=BG).pack(pady=40)

    def _on_model(self):
        menu = self.mon_menu["menu"]
        menu.delete(0, "end")
        for mon in self.model:
            menu.add_command(label=mon["name"],
                             command=lambda i=mon["id"]: self._switch(i))
        if not self.model:
            for w in self.inner.winfo_children():
                w.destroy()
            tk.Label(self.inner, text="No DDC/CI monitors found.", bg=BG).pack(pady=40)
            self.status.config(text=" No monitors found")
            return
        self.cur = min(self.cur, len(self.model) - 1)
        self.mon_var.set(self.model[self.cur]["name"])
        self._build(self.cur)

    def _switch(self, idx):
        self.cur = idx
        self.mon_var.set(self.model[idx]["name"])
        self._build(idx)

    def refresh(self):
        self.status.config(text=" Refreshing...")
        self._loading()
        self.worker.submit("enumerate")

    def read_values(self):
        for code in self.slider_vars:
            self.worker.submit("read", self.cur, code)

    def _build(self, idx):
        for w in self.inner.winfo_children():
            w.destroy()
        self.slider_vars = {}
        mon = self.model[idx]

        groups = {}
        for c in mon["controls"]:
            groups.setdefault(c["group"], []).append(c)

        for g in vcpmod.GROUP_ORDER:
            if g not in groups:
                continue
            box = tk.LabelFrame(self.inner, text=" " + g + " ", font=FONTB, bg=BG,
                                padx=6, pady=4, relief="groove", bd=2)
            box.pack(fill="x", padx=6, pady=4)
            for c in groups[g]:
                self._control(box, c, mon["id"])

        self.status.config(text=f"  {mon['name']}   |   {len(mon['controls'])} controls   |   DDC/CI ready")

    def _control(self, box, c, mid):
        kind, code = c["kind"], c["code"]
        row = tk.Frame(box, bg=BG)
        row.pack(fill="x", pady=1)

        if kind == "slider":
            tk.Label(row, text=c["name"], width=14, anchor="w", bg=BG).pack(side="left")
            var = tk.IntVar(value=c.get("cur", 0))
            self.slider_vars[code] = var
            tk.Label(row, textvariable=var, width=4, anchor="e", bg=BG).pack(side="right")
            sc = tk.Scale(row, from_=0, to=max(1, c.get("max", 100)), orient="horizontal",
                          showvalue=0, variable=var, resolution=1, bg=BG,
                          troughcolor="#d9d9d9", highlightthickness=0, sliderlength=16,
                          command=lambda v, code=code: self.worker.submit("set", mid, code, int(float(v))))
            sc.pack(side="left", fill="x", expand=True, padx=(2, 6))

        elif kind == "enum":
            tk.Label(row, text=c["name"], width=14, anchor="w", bg=BG).pack(side="left")
            labels = c.get("labels", {})
            opts = [(v, labels.get(v, f"0x{v:02X}")) for v in c.get("allowed", [])]
            cur = c.get("cur")
            if len(opts) <= 4:
                var = tk.IntVar(value=cur if cur is not None else (opts[0][0] if opts else 0))
                for v, label in opts:
                    tk.Radiobutton(row, text=label, variable=var, value=v, bg=BG,
                                   activebackground=BG, selectcolor="#ffffff",
                                   command=lambda code=code, var=var: self.worker.submit("set", mid, code, var.get())
                                   ).pack(side="left")
            else:
                l2v = {label: v for v, label in opts}
                curlabel = dict(opts).get(cur, opts[0][1] if opts else "")
                var = tk.StringVar(value=curlabel)
                om = tk.OptionMenu(row, var, *[label for _, label in opts],
                                   command=lambda label, code=code, m=l2v: self.worker.submit("set", mid, code, m[label]))
                om.config(width=18, anchor="w")
                om.pack(side="left", padx=2)

        elif kind == "toggle":
            var = tk.BooleanVar(value=(c.get("cur") == c.get("on", 1)))
            tk.Checkbutton(row, text=c["name"], variable=var, bg=BG, activebackground=BG,
                           selectcolor="#ffffff",
                           command=lambda code=code, c=c, var=var:
                           self.worker.submit("set", mid, code, c["on"] if var.get() else c["off"])
                           ).pack(side="left")

        elif kind == "power":
            tk.Button(row, text="Turn Off Display", width=18,
                      command=lambda code=code: self.worker.submit("set", mid, code, 4)).pack(side="left")

        elif kind == "action":
            tk.Button(row, text=c["name"], width=26, anchor="w",
                      command=lambda code=code: self.worker.submit("action", mid, code, 1)).pack(side="left")

    def open_vcp_table(self):
        if not self.model:
            return
        from tkinter import ttk
        if self.table_win and tk.Toplevel.winfo_exists(self.table_win):
            self.table_win.lift()
        else:
            win = tk.Toplevel(self.root)
            win.title("VCP Feature Table - " + self.model[self.cur]["name"])
            win.geometry("560x420")
            try:
                win.iconbitmap(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumen.ico"))
            except Exception:
                pass
            cols = ("code", "name", "cur", "max", "poss")
            tree = ttk.Treeview(win, columns=cols, show="headings")
            for c, t, w in (("code", "Code", 50), ("name", "VCP Feature Name", 220),
                            ("cur", "Current", 60), ("max", "Maximum", 60),
                            ("poss", "Possible Values", 150)):
                tree.heading(c, text=t)
                tree.column(c, width=w, anchor=("center" if c in ("code", "cur", "max") else "w"))
            vs = tk.Scrollbar(win, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=vs.set)
            vs.pack(side="right", fill="y")
            tree.pack(fill="both", expand=True)
            self.table_win, self.table_tree = win, tree
        self.status.config(text=" Reading full VCP feature table...")
        self.worker.submit("vcptable", self.cur)

    def _fill_table(self, mid, rows):
        if not (self.table_win and self.table_tree and tk.Toplevel.winfo_exists(self.table_win)):
            return
        self.table_tree.delete(*self.table_tree.get_children())
        for r in rows:
            self.table_tree.insert("", "end", values=r)
        self.status.config(text=f"  {self.model[self.cur]['name']}   |   VCP table: {len(rows)} features")

    def about(self):
        from tkinter import messagebox
        messagebox.showinfo(
            "About Lumen",
            "Lumen - Monitor Control\n\n"
            "Adjust brightness, contrast, colour, volume, input and more over\n"
            "DDC/CI - the same channel the monitor's physical buttons use.\n\n"
            "No admin rights, no drivers. Native Python + dxva2.")

    def close(self):
        self.worker.submit("stop")
        self.root.destroy()

def run():
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Lumen.MonitorControl")
    except Exception:
        pass
    root = tk.Tk()
    app = App(root)
    root.protocol("WM_DELETE_WINDOW", app.close)

    shot = os.environ.get("LUMEN_SHOT")
    if shot:
        def _cap():
            try:
                from PIL import ImageGrab, Image
                root.lift()
                root.attributes("-topmost", True)
                root.update()
                if os.environ.get("LUMEN_FULL"):
                    cv, inner = app.canvas, app.inner
                    content, view = inner.winfo_height(), cv.winfo_height()
                    cx, cyt, cw = cv.winfo_rootx(), cv.winfo_rooty(), cv.winfo_width()
                    wx, wy = root.winfo_rootx(), root.winfo_rooty()
                    ww, wh = root.winfo_width(), root.winfo_height()
                    header = ImageGrab.grab(bbox=(wx, wy, wx + ww, cyt))
                    status = ImageGrab.grab(bbox=(wx, cyt + view, wx + ww, wy + wh))
                    out = Image.new("RGB", (ww, header.height + content + status.height), (240, 240, 240))
                    out.paste(header, (0, 0))
                    p = 0
                    while p < content:
                        cv.yview_moveto(p / max(1, content))
                        root.update()
                        top = int(round(cv.yview()[0] * content))
                        bh = min(view, content - top)
                        out.paste(ImageGrab.grab(bbox=(cx, cyt, cx + cw, cyt + bh)), (0, header.height + top))
                        if bh < view:
                            break
                        p = top + view
                    out.paste(status, (0, header.height + content))
                    out.save(shot)
                else:
                    sc = os.environ.get("LUMEN_SCROLL")
                    if sc:
                        app.canvas.yview_moveto(float(sc))
                        root.update()
                    x, y = root.winfo_rootx(), root.winfo_rooty()
                    ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height())).save(shot)
            except Exception as ex:
                print("shot failed", ex)
            root.destroy()
        root.after(int(os.environ.get("LUMEN_SHOT_MS", "2200")), _cap)
    root.mainloop()


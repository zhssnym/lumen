import threading
import queue
from . import ddc
from . import caps as capsmod
from . import vcp as vcpmod

class Worker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.cmd_q = queue.Queue()
        self.out_q = queue.Queue()
        self.monitors = []

    def submit(self, *cmd):
        self.cmd_q.put(cmd)

    def run(self):
        while True:
            batch = [self.cmd_q.get()]
            try:
                while True:
                    batch.append(self.cmd_q.get_nowait())
            except queue.Empty:
                pass

            if any(c[0] == "stop" for c in batch):
                self._cleanup()
                self.out_q.put(("stopped",))
                return

            sets = {}
            for c in batch:
                if c[0] == "set":
                    sets[(c[1], c[2])] = c[3]
            for c in batch:
                if c[0] == "enumerate":
                    self._enumerate()
                elif c[0] == "read":
                    self._read(c[1], c[2])
                elif c[0] == "action":
                    self._write(c[1], c[2], c[3])
                elif c[0] == "vcptable":
                    self._vcptable(c[1])
            for (mid, code), val in sets.items():
                self._write(mid, code, val)

    def _enumerate(self):
        self._cleanup()
        self.monitors = ddc.enumerate_monitors()
        model = []
        for idx, m in enumerate(self.monitors):
            m.caps_raw = m.read_caps()
            cp = capsmod.parse_caps(m.caps_raw)
            m.cp = cp
            m.model = cp.get("model") or m.devstring or "Display"
            m.name = (f"{m.vendor} {m.model}".strip()) or f"Display {idx + 1}"
            model.append(dict(
                id=idx,
                name=m.name or f"Display {idx + 1}",
                subtitle=f"{(cp.get('type') or 'LCD').upper()}  ·  {m.device}",
                controls=self._build_controls(m, cp),
            ))
        self.out_q.put(("monitors", model))

    def _build_controls(self, m, cp):
        supported = set(cp.get("vcp", {}).keys())
        out = []
        for code, meta in vcpmod.VCP.items():
            if code not in supported:
                continue
            e = dict(code=code, **meta)
            kind = meta["kind"]
            if kind == "slider":
                r = m.read(code)
                if not r:
                    continue
                e["cur"], e["max"] = r
            elif kind == "enum":
                allowed = cp["vcp"].get(code) or []
                if not allowed:
                    continue
                r = m.read(code)
                e["cur"] = r[0] if r else allowed[0]
                e["allowed"] = allowed
            elif kind == "toggle":
                r = m.read(code)
                e["cur"] = r[0] if r else meta.get("off", 0)
            elif kind == "power":
                r = m.read(code)
                e["cur"] = r[0] if r else 1
            out.append(e)
        for code, meta in vcpmod.ACTIONS.items():
            if code in supported:
                out.append(dict(code=code, kind="action", **meta))
        return out

    def _write(self, mid, code, val):
        try:
            if 0 <= mid < len(self.monitors):
                if not self.monitors[mid].write(code, val):
                    self.out_q.put(("error", f"Set 0x{code:02X} failed"))
        except Exception as ex:
            self.out_q.put(("error", str(ex)))

    def _vcptable(self, mid):
        if not (0 <= mid < len(self.monitors)):
            return
        m = self.monitors[mid]
        rows = []
        for code, allowed in sorted(getattr(m, "cp", {}).get("vcp", {}).items()):
            r = m.read(code)
            cur = r[0] if r else ""
            mx = r[1] if r else ""
            name = vcpmod.VCP_NAMES.get(code, f"VCP 0x{code:02X}")
            poss = " ".join(f"{v:02X}" for v in allowed)
            rows.append((f"{code:02X}", name, cur, mx, poss))
        self.out_q.put(("vcptable", mid, rows))

    def _read(self, mid, code):
        try:
            if 0 <= mid < len(self.monitors):
                r = self.monitors[mid].read(code)
                if r:
                    self.out_q.put(("value", mid, code, r[0], r[1]))
        except Exception as ex:
            self.out_q.put(("error", str(ex)))

    def _cleanup(self):
        for m in self.monitors:
            m.close()
        self.monitors = []


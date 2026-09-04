import ctypes as C
from ctypes import wintypes as W
import re
import time

user32 = C.WinDLL("user32", use_last_error=True)
dxva2 = C.WinDLL("dxva2", use_last_error=True)

HMONITOR = W.HANDLE
HANDLE = W.HANDLE

class PHYSICAL_MONITOR(C.Structure):
    _fields_ = [("hPhysicalMonitor", HANDLE),
                ("szPhysicalMonitorDescription", W.WCHAR * 128)]

class MONITORINFOEXW(C.Structure):
    _fields_ = [("cbSize", W.DWORD), ("rcMonitor", W.RECT), ("rcWork", W.RECT),
                ("dwFlags", W.DWORD), ("szDevice", W.WCHAR * 32)]

class DISPLAY_DEVICEW(C.Structure):
    _fields_ = [("cb", W.DWORD), ("DeviceName", W.WCHAR * 32),
                ("DeviceString", W.WCHAR * 128), ("StateFlags", W.DWORD),
                ("DeviceID", W.WCHAR * 128), ("DeviceKey", W.WCHAR * 128)]

MONITORENUMPROC = C.WINFUNCTYPE(W.BOOL, HMONITOR, W.HDC, C.POINTER(W.RECT), W.LPARAM)

user32.EnumDisplayMonitors.argtypes = [W.HDC, C.POINTER(W.RECT), MONITORENUMPROC, W.LPARAM]
user32.EnumDisplayMonitors.restype = W.BOOL
user32.GetMonitorInfoW.argtypes = [HMONITOR, C.POINTER(MONITORINFOEXW)]
user32.GetMonitorInfoW.restype = W.BOOL
user32.EnumDisplayDevicesW.argtypes = [W.LPCWSTR, W.DWORD, C.POINTER(DISPLAY_DEVICEW), W.DWORD]
user32.EnumDisplayDevicesW.restype = W.BOOL

for fn, args in {
    "GetNumberOfPhysicalMonitorsFromHMONITOR": [HMONITOR, C.POINTER(W.DWORD)],
    "GetPhysicalMonitorsFromHMONITOR": [HMONITOR, W.DWORD, C.POINTER(PHYSICAL_MONITOR)],
    "GetVCPFeatureAndVCPFeatureReply": [HANDLE, W.BYTE, C.POINTER(W.DWORD), C.POINTER(W.DWORD), C.POINTER(W.DWORD)],
    "SetVCPFeature": [HANDLE, W.BYTE, W.DWORD],
    "GetCapabilitiesStringLength": [HANDLE, C.POINTER(W.DWORD)],
    "CapabilitiesRequestAndCapabilitiesReply": [HANDLE, C.c_char_p, W.DWORD],
    "DestroyPhysicalMonitor": [HANDLE],
}.items():
    f = getattr(dxva2, fn)
    f.argtypes = args
    f.restype = W.BOOL

_PNP_VENDORS = {
    "AOC": "AOC", "DEL": "Dell", "GSM": "LG", "SAM": "Samsung", "ACR": "Acer",
    "BNQ": "BenQ", "HWP": "HP", "LEN": "Lenovo", "MSI": "MSI", "VSC": "ViewSonic",
    "AUS": "ASUS", "GBT": "Gigabyte", "PHL": "Philips", "NEC": "NEC", "EIZ": "EIZO",
    "IVM": "iiyama", "DEN": "Denon", "APP": "Apple",
}

class Monitor:

    def __init__(self, hmon, phys, desc, device, devstring, devid):
        self.hmon = hmon
        self.h = phys
        self.desc = desc
        self.device = device
        self.devstring = devstring
        self.devid = devid
        self.caps_raw = ""
        self.model = ""
        self.vendor = self._vendor_from_devid(devid)
        self.name = ""

    @staticmethod
    def _vendor_from_devid(devid):
        m = re.search(r"\b([A-Z]{3})[0-9A-Fa-f]{4}\b", devid or "")
        code = m.group(1) if m else ""
        return _PNP_VENDORS.get(code, code)

    def read(self, code, retries=2):
        cur, mx = W.DWORD(), W.DWORD()
        for attempt in range(retries + 1):
            if dxva2.GetVCPFeatureAndVCPFeatureReply(self.h, code, None, C.byref(cur), C.byref(mx)):
                return cur.value, mx.value
            time.sleep(0.02)
        return None

    def write(self, code, value):
        return bool(dxva2.SetVCPFeature(self.h, code, int(value)))

    def read_caps(self):
        ln = W.DWORD()
        if not dxva2.GetCapabilitiesStringLength(self.h, C.byref(ln)) or not ln.value:
            return ""
        buf = C.create_string_buffer(ln.value)
        if dxva2.CapabilitiesRequestAndCapabilitiesReply(self.h, buf, ln.value):
            return buf.value.decode("ascii", "replace")
        return ""

    def close(self):
        try:
            dxva2.DestroyPhysicalMonitor(self.h)
        except Exception:
            pass

def enumerate_monitors():

    hmons = []

    def _cb(h, hdc, rect, lparam):
        hmons.append(h)
        return True

    proc = MONITORENUMPROC(_cb)
    user32.EnumDisplayMonitors(None, None, proc, 0)

    mons = []
    for hmon in hmons:
        mi = MONITORINFOEXW()
        mi.cbSize = C.sizeof(mi)
        device = ""
        if user32.GetMonitorInfoW(hmon, C.byref(mi)):
            device = mi.szDevice
        devstring = devid = ""
        dd = DISPLAY_DEVICEW()
        dd.cb = C.sizeof(dd)
        if user32.EnumDisplayDevicesW(device, 0, C.byref(dd), 0):
            devstring, devid = dd.DeviceString, dd.DeviceID

        n = W.DWORD()
        if not dxva2.GetNumberOfPhysicalMonitorsFromHMONITOR(hmon, C.byref(n)) or not n.value:
            continue
        arr = (PHYSICAL_MONITOR * n.value)()
        if not dxva2.GetPhysicalMonitorsFromHMONITOR(hmon, n.value, arr):
            continue
        for i in range(n.value):
            mons.append(Monitor(hmon, arr[i].hPhysicalMonitor,
                                arr[i].szPhysicalMonitorDescription,
                                device, devstring, devid))
    return mons


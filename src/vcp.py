INPUT_LABELS = {0x01: "VGA 1", 0x02: "VGA 2", 0x03: "DVI 1", 0x04: "DVI 2",
                0x05: "Composite 1", 0x06: "Composite 2", 0x07: "S-Video 1",
                0x0B: "Component 1", 0x0F: "DisplayPort", 0x10: "DisplayPort 2",
                0x11: "HDMI 1", 0x12: "HDMI 2", 0x1B: "USB-C"}
PRESET_LABELS = {0x01: "sRGB", 0x02: "Native", 0x03: "4000K", 0x04: "5000K",
                 0x05: "6500K", 0x06: "7500K", 0x07: "8200K", 0x08: "9300K",
                 0x09: "10000K", 0x0A: "11500K", 0x0B: "User"}
SCALING_LABELS = {0x01: "No scaling", 0x02: "Fill", 0x03: "Aspect", 0x04: "Full",
                  0x05: "Letterbox"}
OSD_LANG = {0x01: "Chinese", 0x02: "English", 0x03: "French", 0x04: "German",
            0x05: "Italian", 0x06: "Japanese", 0x07: "Korean", 0x09: "Russian",
            0x0A: "Spanish", 0x0B: "Swedish", 0x0D: "Portuguese", 0x0E: "Turkish"}

VCP = {
    0x10: dict(name="Brightness", kind="slider", group="Display", icon="☀"),
    0x12: dict(name="Contrast", kind="slider", group="Display", icon="◐"),
    0x6C: dict(name="Red Level", kind="slider", group="Color"),
    0x6E: dict(name="Green Level", kind="slider", group="Color"),
    0x70: dict(name="Blue Level", kind="slider", group="Color"),
    0x16: dict(name="Red Gain", kind="slider", group="Color"),
    0x18: dict(name="Green Gain", kind="slider", group="Color"),
    0x1A: dict(name="Blue Gain", kind="slider", group="Color"),
    0x14: dict(name="Color Preset", kind="enum", group="Color", labels=PRESET_LABELS),
    0x62: dict(name="Volume", kind="slider", group="Audio", icon="♪"),
    0x8D: dict(name="Mute", kind="toggle", group="Audio", on=1, off=2),
    0x60: dict(name="Input Source", kind="enum", group="Input", labels=INPUT_LABELS),
    0xDC: dict(name="Picture Mode", kind="enum", group="Picture", labels={0x00: "Standard"}),
    0x86: dict(name="Display Scaling", kind="enum", group="Picture", labels=SCALING_LABELS),
    0xD6: dict(name="Power", kind="power", group="Power"),
    0xCC: dict(name="OSD Language", kind="enum", group="Advanced", labels=OSD_LANG),
}

ACTIONS = {
    0x04: dict(name="Restore Factory Defaults", group="Power"),
    0x05: dict(name="Restore Brightness/Contrast", group="Power"),
    0x08: dict(name="Restore Color Defaults", group="Power"),
}

GROUP_ORDER = ["Display", "Color", "Audio", "Input", "Picture", "Power", "Advanced"]

VCP_NAMES = {
    0x02: "New Control Value", 0x04: "Restore Factory Defaults",
    0x05: "Restore Brightness/Contrast", 0x08: "Restore Color Defaults",
    0x0B: "Color Temperature Increment", 0x0C: "Color Temperature Request",
    0x10: "Brightness", 0x12: "Contrast", 0x14: "Select Color Preset",
    0x16: "Video Gain: Red", 0x18: "Video Gain: Green", 0x1A: "Video Gain: Blue",
    0x52: "Active Control", 0x60: "Input Source", 0x62: "Speaker Volume",
    0x6C: "Video Black Level: Red", 0x6E: "Video Black Level: Green",
    0x70: "Video Black Level: Blue", 0x86: "Display Scaling",
    0x8D: "Audio Mute / Screen Blank", 0xAC: "Horizontal Frequency",
    0xAE: "Vertical Frequency", 0xB2: "Flat Panel Sub-Pixel Layout",
    0xB6: "Display Technology Type", 0xC6: "Application Enable Key",
    0xC8: "Display Controller ID", 0xCA: "OSD", 0xCC: "OSD Language",
    0xD6: "Power Mode", 0xDC: "Display Application", 0xDF: "VCP Version",
    0xED: "Manufacturer Specific", 0xFF: "Manufacturer Specific",
}

def label_for(code, meta, value):
    labels = meta.get("labels", {})
    return labels.get(value, f"0x{value:02X}")

def describe(code):

    if code in VCP:
        return dict(VCP[code])
    return dict(name=f"VCP 0x{code:02X}", kind="slider", group="Advanced")


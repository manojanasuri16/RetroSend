# The PyS60 2.0 touch path with 2.0's own names (from its key_codes.py and
# appuifwmodule.cpp): EButton1Down=0x101, EButton1Up=0x102, events are
# {"type": ..., "pos": (x, y)}; Canvas(event_callback=...).
import os, sys, types
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "fake_s60"))
sys.path.insert(0, os.path.dirname(here))
import key_codes
key_codes.EButton1Down = 0x101
key_codes.EButton1Up = 0x102
key_codes.EDrag = 0x107
import appuifw

made = []


class Canvas:
    size = (360, 640)

    def __init__(self, redraw_callback=None, event_callback=None):
        made.append(event_callback)
        self.binds = 0

    def bind(self, *a):
        self.binds = self.binds + 1

    def __getattr__(self, n):
        return lambda *a, **k: None

appuifw.Canvas = Canvas
appuifw.touch_enabled = lambda: 1
import retrosend as rs
import retrosend as _x
assert rs.touch_screen() == 1


class A(rs.App):
    def __init__(self):
        self.peers = [{"alias": u"Pixel", "ip": "192.168.1.5", "port": 53317,
                       "fingerprint": u"x", "deviceModel": u"phone"}]
        self.cfg = {"alias": u"N808", "savedir": "E:\\RetroSend\\", "sort": 1, "last": ""}
        self.picker = None
        self.client = None
        self.server = None
        self.server_error = None
        self.target_dev = None
        self.hub = None
        self.logs = []

    def transfer_screen(self):
        return None

a = A()
h = rs.Hub(a)
assert h.down == 0x101 and h.up == 0x102, (h.down, h.up)
a.hub = h
h.show()
cb = made[0]
assert cb is not None
h.draw(h.canvas)
r = h.targets[0][2]
pos = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
cb({"type": 0x101, "pos": pos})
cb({"type": 0x102, "pos": pos})
assert h.state == "device", h.state
cb({"type": 0x107, "pos": pos})   # drag is ignored
cb({"type": 1, "scancode": 5, "keycode": 5})  # key events are ignored
print("PASS pyS60 2.0 touch events")

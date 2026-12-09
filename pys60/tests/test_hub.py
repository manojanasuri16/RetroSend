# Hub: lay out at both screen sizes, tap and key through the screens.
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "fake_s60"))
sys.path.insert(0, os.path.dirname(here))
import appuifw
import retrosend as rs

SENT = []


class Cv:
    def __init__(self, size):
        self.size = size
        self.calls = 0

    def __getattr__(self, n):
        def f(*a, **k):
            self.calls = self.calls + 1
        return f


class A(rs.App):
    def __init__(self):
        self.peers = [{"alias": u"Pixel", "ip": "192.168.1.5", "port": 53317,
                       "fingerprint": u"x", "deviceModel": u"phone"}]
        self.cfg = {"alias": u"N79", "savedir": "E:\\RetroSend\\", "sort": 1, "last": ""}
        self.picker = None
        self.client = None
        self.server = None
        self.server_error = None
        self.target_dev = None
        self.touch = 0
        self.hub = None
        self.ts = None
        self.logs = []

    def transfer_screen(self):
        return None

    def scan(self):
        SENT.append("scan")

    def pick_media(self, k):
        SENT.append(k)

    def settings_menu(self):
        SENT.append("settings")

    def exit(self):
        SENT.append("exit")


fails = []
for size in [(240, 234), (360, 600), (240, 320), (360, 640)]:
    a = A()
    h = rs.Hub(a)
    h.canvas = Cv(size)
    h.draw(h.canvas)
    kinds = [t[0] for t in h.targets]
    if kinds != ["peer", "scan", "ip", "gear"]:
        fails.append("hub targets %r %r" % (size, kinds))
    for t in h.targets:
        r = t[2]
        if r[0] < 0 or r[2] > size[0] or r[3] > size[1] + 1:
            fails.append("target outside the screen %r %r" % (size, t[:3]))
    # tap the bubble, then the Photos tile, with pointer events
    h.down, h.up = 1, 2
    r = h.targets[0][2]
    pos = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    h.on_event({"type": 1, "pos": pos})
    h.on_event({"type": 2, "pos": pos})
    if h.state != "device" or a.target_dev is not a.peers[0]:
        fails.append("tap did not open the device")
    h.draw(h.canvas)
    if [t[0] for t in h.targets] != ["tile"] * 6 + ["back"]:
        fails.append("device targets")
    r = h.targets[0][2]
    pos = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    h.on_event({"type": 1, "pos": pos})
    h.on_event({"type": 2, "pos": pos})
    if SENT[-1:] != ["photo"]:
        fails.append("photo tile not pressed: %r" % SENT)
    # keys: down moves to Music? (tile 2), select presses it
    h.focus = 0
    h.move(0, 1)
    if h.focus != 2:
        fails.append("down from tile 0 went to %d" % h.focus)
    h.back()
    if h.state != "hub" or a.target_dev is not None:
        fails.append("back")
    # incoming: decline with the key path
    got = []
    h.incoming = {"dev": a.peers[0], "names": [u"a.jpg"], "count": 5, "total": 1000,
                  "answer": lambda ok, got=got: got.append(ok)}
    h.go("incoming")
    h.draw(h.canvas)
    if [t[0] for t in h.targets] != ["accept", "decline"]:
        fails.append("incoming targets")
    h.focus = 0
    h.move(0, 1)
    h.activate()
    if got != [0]:
        fails.append("decline gave %r" % got)
print(fails and ("FAIL " + "; ".join(fails)) or "PASS hub")
sys.exit(len(fails))

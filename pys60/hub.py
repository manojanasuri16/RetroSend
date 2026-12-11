# Device hub screen for RetroSend (pasted into the app by build_sis.sh).
# Python 2.2 compatible. Uses the app module's helpers at call time
# (appuifw, key_codes, to_u, clip, wrap_text, human_size, draw_card, on_off).
#
# One Canvas, three screens:
#   hub       this phone in the centre, nearby devices as bubbles in fixed
#             slots, Scan and Add-by-IP buttons, a settings button
#   device    "Send to <name>": six tiles (Photos Videos Music Files
#             Contacts Message)
#   incoming  full-screen Accept / Decline
# Everything is laid out from the canvas size. Targets (what can be tapped or
# focused) are collected while drawing, so touch and keys share one layout:
# arrows move the focus, the centre key presses, Options has every action.
# Touch comes from the canvas event_callback (EButton1Down/Up); Python for
# S60 1.4.5 never sends those, so there the keys and Options menu are used.

H_BG = 0x000000
H_FG = 0xEEF1FB
H_SUB = 0x8A90A8
H_ACC = 0x5B8CFF
H_CARD = 0x10131D
H_LINE = 0x1F2433
H_RING = 0x161A26
H_OFF = 0x2A3043
H_COLS = [0x5B8CFF, 0x8B5CF6, 0x0EA5E9, 0x10B981, 0xF59E0B, 0xEC4899]
H_SLOTS = [(-62, -62), (62, -55), (-74, -14), (74, -8), (-50, 70), (50, 72)]
H_TILES = [(u"IMG", u"Photos", "photo"), (u"VID", u"Videos", "video"),
           (u"MUS", u"Music", "music"), (u"DIR", u"Files", "files"),
           (u"VCF", u"Contacts", "contacts"), (u"TXT", u"Message", "message")]

def h_center_text(c, cx, y, s, fill, font, cw, maxw=None):
    if maxw is None:
        maxw = cx * 2
    ctext(c, cx, y, s, fill, font, maxw, cw)


class Hub:
    def __init__(self, app):
        self.app = app
        self.canvas = None
        self.state = "hub"      # "hub", "device", "incoming"
        self.dev = None
        self.focus = 0
        self.targets = []       # (kind, arg, (x1, y1, x2, y2), ellipse flag)
        self.press = None
        self.incoming = None
        self.msg = u""
        self.timer = None
        # pointer events exist only in Python for S60 2.0
        self.down = getattr(key_codes, "EButton1Down", None)
        self.up = getattr(key_codes, "EButton1Up", None)

    # ---- showing

    def make_canvas(self):
        cb = None
        if self.down is not None:
            cb = self.on_event
        try:
            self.canvas = appuifw.Canvas(redraw_callback=self.redraw, event_callback=cb)
        except:
            self.canvas = appuifw.Canvas(redraw_callback=self.redraw)
        try:
            # PyS60 2.0 draws a virtual d-pad over the bottom of touch screens
            appuifw.app.directional_pad = (1 == 0)
        except:
            pass
        c = self.canvas
        c.bind(key_codes.EKeyUpArrow, lambda self=self: self.move(0, -1))
        c.bind(key_codes.EKeyDownArrow, lambda self=self: self.move(0, 1))
        c.bind(key_codes.EKeyLeftArrow, lambda self=self: self.move(-1, 0))
        c.bind(key_codes.EKeyRightArrow, lambda self=self: self.move(1, 0))
        c.bind(key_codes.EKeySelect, self.activate)
        try:
            c.bind(key_codes.EKey5, self.activate)
        except:
            pass

    def show(self):
        a = appuifw.app
        try:
            a.set_tabs([], None)
        except:
            pass
        if self.canvas is None:
            self.make_canvas()
        a.body = self.canvas
        a.exit_key_handler = self.back
        a.title = u"RetroSend"
        self.set_menu()
        self.redraw(None)

    def visible(self):
        """True while the hub is the screen (no picker or progress view over it)."""
        if self.canvas is None or self.app.picker is not None:
            return 0
        try:
            if appuifw.app.body is not self.canvas:
                return 0  # a text page, list or other screen is showing
        except:
            pass
        ts = self.app.transfer_screen()
        if ts is not None and ts.visible():
            return 0
        return 1

    def go(self, state, focus=0):
        self.state = state
        self.focus = focus
        self.msg = u""
        self.set_menu()
        self.redraw(None)

    # ---- actions

    def open_device(self, dev):
        self.dev = dev
        self.app.target_dev = dev
        self.go("device")

    def back(self):
        if self.state == "device":
            self.app.target_dev = None
            self.go("hub")
        elif self.state == "incoming":
            self.answer(0)
        else:
            self.app.exit()

    def say(self, text):
        self.msg = text
        self.redraw(None)
        try:
            self.timer = e32.Ao_timer()
            self.timer.after(4, self.clear_msg)
        except:
            pass

    def clear_msg(self):
        self.msg = u""
        self.redraw(None)

    def do_scan(self):
        self.app.scan()
        self.say(u"Scanning the Wi-Fi...")

    def do_ip(self):
        self.app.add_by_ip(lambda dev, self=self: self.open_device(dev))

    def more(self):
        peers = self.ordered()
        labels = []
        for p in peers:
            labels.append(p["alias"] + u" (" + to_u(p["ip"]) + u")")
        i = appuifw.popup_menu(labels, u"Devices")
        if i is not None:
            self.open_device(peers[i])

    def tile(self, what):
        a = self.app
        if what == "photo" or what == "video" or what == "music":
            a.pick_media(what)
        elif what == "files":
            a.pick_from_drives()
        elif what == "contacts":
            a.send_contacts()
        else:
            a.send_text()

    def activate(self):
        if not self.targets:
            return
        if self.focus >= len(self.targets):
            self.focus = 0
        kind, arg = self.targets[self.focus][:2]
        self.press = None
        if kind == "peer":
            self.open_device(arg)
        elif kind == "more":
            self.more()
        elif kind == "scan":
            self.do_scan()
        elif kind == "ip":
            self.do_ip()
        elif kind == "gear":
            self.app.settings_menu()
        elif kind == "back":
            self.back()
        elif kind == "tile":
            self.tile(arg)
        elif kind == "accept":
            self.answer(1)
        elif kind == "decline":
            self.answer(0)

    # ---- incoming transfer

    def show_incoming(self, dev, files, total, answer):
        names = []
        for f in files[:4]:
            names.append(to_u(jget(f, u"fileName", u"")))
        self.incoming = {"dev": dev, "names": names, "count": len(files),
                         "total": total, "answer": answer}
        self.show()
        self.go("incoming")
        try:
            e32.ao_yield()
        except:
            pass

    def answer(self, ok):
        inc = self.incoming
        self.incoming = None
        self.state = "hub"
        if self.app.target_dev is not None:
            self.state = "device"
        self.set_menu()
        self.redraw(None)
        if inc is not None:
            inc["answer"](ok)

    # ---- menu (the key phones' and the fallback way to every action)

    def ordered(self):
        last = self.app.cfg.get("last")
        first = []
        rest = []
        for p in self.app.peers:
            if p["ip"] == last:
                first.append(p)
            else:
                rest.append(p)
        return first + rest

    def set_menu(self):
        a = self.app
        if not self.visible():
            return  # the transfer screen or a picker owns the menu now
        menu = []
        if a.client is not None:
            menu.append((u"Cancel sending", a.cancel_send))
        if a.server is not None and a.server.receiving():
            menu.append((u"Stop receiving", a.stop_receiving))
        if self.state == "hub":
            for p in self.ordered()[:8]:
                menu.append((u"Send to " + p["alias"], lambda self=self, p=p: self.open_device(p)))
            menu.append((u"Scan for devices", self.do_scan))
            menu.append((u"Add device by IP", self.do_ip))
            menu.append((u"Settings", a.settings_menu))
            menu.append((u"Exit", a.exit))
        elif self.state == "device":
            for g, name, what in H_TILES:
                menu.append((u"Send " + name.lower(), lambda self=self, what=what: self.tile(what)))
            menu.append((u"Back to devices", self.back))
        else:
            menu.append((u"Accept", lambda self=self: self.answer(1)))
            menu.append((u"Decline", lambda self=self: self.answer(0)))
        try:
            appuifw.app.menu = menu
        except:
            pass

    # ---- keys and touch

    def move(self, dx, dy):
        n = len(self.targets)
        if not n:
            return
        if self.focus >= n:
            self.focus = 0
        r = self.targets[self.focus][2]
        fx = (r[0] + r[2]) / 2
        fy = (r[1] + r[3]) / 2
        best = None
        bi = -1
        for i in range(n):
            if i == self.focus:
                continue
            t = self.targets[i][2]
            tx = (t[0] + t[2]) / 2 - fx
            ty = (t[1] + t[3]) / 2 - fy
            along = tx * dx + ty * dy
            if along <= 0:
                continue
            across = abs(tx * dy) + abs(ty * dx)
            score = along + across * 2
            if best is None or score < best:
                best = score
                bi = i
        if bi < 0:
            # nothing that way: step through the list instead
            bi = (self.focus + dx + dy) % n
        self.focus = bi
        self.redraw(None)

    def hit(self, pos):
        x, y = pos[0], pos[1]
        i = len(self.targets) - 1
        while i >= 0:
            r = self.targets[i][2]
            if r[0] <= x <= r[2] and r[1] <= y <= r[3]:
                return i
            i = i - 1
        return None

    def on_event(self, ev):
        try:
            t = ev["type"]
            if t == self.down:
                i = self.hit(ev["pos"])
                self.press = i
                if i is not None:
                    self.focus = i
                    self.redraw(None)
            elif t == self.up:
                i = self.hit(ev["pos"])
                p = self.press
                self.press = None
                if i is not None and i == p:
                    self.focus = i
                    self.activate()
        except:
            self.app.log(u"touch: " + err_text())

    # ---- drawing

    def size(self):
        try:
            return self.canvas.size
        except:
            return (240, 320)

    def redraw(self, rect):
        if self.canvas is None or not self.visible():
            return
        try:
            self.draw(self.canvas)
        except:
            self.app.log(u"hub draw: " + err_text())

    def add(self, kind, arg, rect, ell=None):
        self.targets.append((kind, arg, rect, ell))

    def draw(self, c):
        w, h = self.size()
        self.targets = []
        c.clear(H_BG)
        if self.state == "device":
            self.draw_device(c, w, h)
        elif self.state == "incoming":
            self.draw_incoming(c, w, h)
        else:
            self.draw_hub(c, w, h)
        rank = {"peer": 0, "more": 0, "tile": 0, "accept": 0, "scan": 1, "decline": 1,
                "ip": 2, "gear": 3, "back": 3}
        buckets = [[], [], [], []]
        for t in self.targets:
            buckets[rank[t[0]]].append(t)
        self.targets = buckets[0] + buckets[1] + buckets[2] + buckets[3]
        if self.focus >= len(self.targets):
            self.focus = 0
        if self.targets:
            self.draw_focus(c, self.targets[self.focus])

    def draw_focus(self, c, t):
        r = t[2]
        e = t[3]
        if e is not None:
            r = e
            c.ellipse((r[0] - 2, r[1] - 2, r[2] + 2, r[3] + 2), outline=H_ACC, width=3)
        else:
            c.rectangle((r[0], r[1], r[2], r[3]), outline=H_ACC, width=3)

    def header(self, c, w, title, back):
        hb = h_bar(self.size()[1])
        if back:
            self.add("back", None, (0, 0, hb * 2, hb))
            c.line((hb * 2 / 3, hb / 2, hb / 3, hb / 2), outline=H_FG, width=2)
            c.line((hb / 3, hb / 2, hb / 2, hb / 3), outline=H_FG, width=2)
            c.line((hb / 3, hb / 2, hb / 2, hb * 2 / 3), outline=H_FG, width=2)
            x = hb * 2 / 3 + hb / 3
        else:
            x = hb / 3
        th = text_h(c, "title", 14)
        c.text((x + 4, hb / 2 + th / 2 - 2), fit(c, title, w - x - hb - 8, "title", 8),
               fill=H_FG, font="title")
        return hb

    def button(self, c, rect, label, filled, kind, arg=None):
        x1, y1, x2, y2 = rect
        if filled:
            draw_card(c, x1, y1, x2, y2, H_ACC, H_ACC)
            fg = H_BG
        else:
            draw_card(c, x1, y1, x2, y2, H_LINE, H_OFF)
            fg = H_FG
        th = text_h(c, "title", 14)
        h_center_text(c, (x1 + x2) / 2, (y1 + y2) / 2 + th / 2 - 2, label, fg, "title", 8,
                      x2 - x1 - 8)
        self.add(kind, arg, rect)

    # -- hub

    def status_text(self):
        a = self.app
        if a.server_error:
            return u"Not receiving"
        if a.server is None:
            return u"Starting..."
        if a.cfg.get("web"):
            return u"Receiving + browser"
        return u"Receiving"

    def draw_hub(self, c, w, h):
        a = self.app
        hb = self.header(c, w, u"RetroSend", 0)
        # settings button: three bars at the right of the header
        gx = w - hb
        self.add("gear", None, (gx - hb / 3, 0, w, hb))
        for k in range(3):
            y = hb / 4 + k * hb / 5 + 2
            c.line((gx, y, w - hb / 3, y), outline=H_FG, width=2)
        pad = 8
        bh = h / 12
        if bh < 26:
            bh = 26
        by1 = h - pad - bh
        hint = self.msg
        if not hint:
            if a.peers:
                hint = u"Tap a device to send"
            else:
                hint = u"No devices yet. Scan, or add by IP."
        lh = text_h(c, "dense", 12)
        h_center_text(c, w / 2, by1 - lh / 2, hint, H_SUB, "dense", 6, w - 2 * pad)
        mid = w / 2
        self.button(c, (pad, by1, mid - 4, by1 + bh), u"Scan", 0, "scan")
        self.button(c, (mid + 4, by1, w - pad, by1 + bh), u"Add by IP", 0, "ip")
        top = hb + 2
        bottom = by1 - lh * 2
        ah = bottom - top
        cx = w / 2
        cy = (top + bottom) / 2
        big = w
        if ah < big:
            big = ah
        for r, col in [(big * 17 / 100, H_LINE), (big * 32 / 100, H_LINE), (big * 46 / 100, H_RING)]:
            c.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=2)
        # this phone
        r0 = big / 8
        if r0 < 16:
            r0 = 16
        c.ellipse((cx - r0, cy - r0, cx + r0, cy + r0), fill=H_FG)
        tt = text_h(c, "title", 14)
        h_center_text(c, cx, cy + tt / 2 - 2, u"ME", H_BG, "title", 8, r0 * 2)
        h_center_text(c, cx, cy + r0 + lh + 2, a.cfg["alias"], H_FG, "dense", 6, w * 3 / 4)
        h_center_text(c, cx, cy + r0 + lh * 2 + 6, self.status_text(), H_ACC, "dense", 6, w * 3 / 4)
        # nearby devices in fixed slots
        rb = w / 10
        if ah / 9 < rb:
            rb = ah / 9
        if rb < 14:
            rb = 14
        peers = self.ordered()
        n = len(peers)
        shown = n
        if n > len(H_SLOTS):
            shown = len(H_SLOTS) - 1
        for i in range(len(H_SLOTS)):
            if i >= n:
                break
            sx = cx + H_SLOTS[i][0] * (w / 2) / 100
            sy = cy + H_SLOTS[i][1] * (ah / 2) / 100
            if i < shown:
                p = peers[i]
                self.bubble(c, sx, sy, rb, p["alias"], p, w)
            else:
                self.bubble(c, sx, sy, rb, u"+%d" % (n - shown), None, w)

    def bubble(self, c, x, y, rb, name, peer, w):
        col = H_OFF
        sub = u"more devices"
        if peer is not None:
            tot = 0
            for ch in name:
                tot = tot + ord(ch)
            col = H_COLS[tot % len(H_COLS)]
            sub = to_u(peer.get("deviceModel") or peer["ip"])
        e = (x - rb, y - rb, x + rb, y + rb)
        c.ellipse(e, fill=col)
        tt = text_h(c, "title", 14)
        lh = text_h(c, "dense", 12)
        h_center_text(c, x, y + tt / 2 - 2, name[:1].upper(), H_FG, "title", 8, rb * 2)
        mw = w * 2 / 5
        if mw > 2 * x - 4:
            mw = 2 * x - 4
        if mw > 2 * (w - x) - 4:
            mw = 2 * (w - x) - 4
        h_center_text(c, x, y + rb + lh + 2, name, H_FG, "dense", 6, mw)
        h_center_text(c, x, y + rb + lh * 2 + 6, sub, H_SUB, "dense", 6, mw)
        kind = "peer"
        if peer is None:
            kind = "more"
        self.add(kind, peer, (x - rb - 8, y - rb, x + rb + 8, y + rb + lh * 2 + 8), e)

    # -- device

    def draw_device(self, c, w, h):
        dev = self.dev
        if dev is None:
            self.state = "hub"
            self.draw_hub(c, w, h)
            return
        hb = self.header(c, w, u"Send to " + dev["alias"], 1)
        m = w / 30
        if m < 8:
            m = 8
        info = h_bar(h) - 4
        top = hb + m
        bottom = h - info - m
        th = (bottom - top - 2 * m) / 3
        tw = (w - 3 * m) / 2
        for i in range(len(H_TILES)):
            g, name, what = H_TILES[i]
            x1 = m + (i % 2) * (tw + m)
            y1 = top + (i / 2) * (th + m)
            draw_card(c, x1, y1, x1 + tw, y1 + th, H_LINE, H_CARD)
            c.text((x1 + 10, y1 + 26), g, fill=H_ACC, font="title")
            c.text((x1 + 10, y1 + th - 10), name, fill=H_FG, font="title")
            self.add("tile", what, (x1, y1, x1 + tw, y1 + th))
        line = to_u(dev["ip"]) + u":%d" % dev["port"]
        if dev.get("deviceModel"):
            line = line + u"  " + to_u(dev["deviceModel"])
        c.text((m, h - m - 2), fit(c, line, w - 2 * m, "dense"), fill=H_SUB, font="dense")

    # -- incoming

    def draw_incoming(self, c, w, h):
        inc = self.incoming
        if inc is None:
            self.state = "hub"
            self.draw_hub(c, w, h)
            return
        a = self.app
        m = w / 15
        if m < 10:
            m = 10
        lh = text_h(c, "dense", 12) + 6
        th = text_h(c, "title", 14) + 8
        bh = h / 10
        if bh < 30:
            bh = 30
        by = h - m - bh * 2 - 10
        y = h / 12 + lh
        c.text((m, y), u"Incoming", fill=H_SUB, font="dense")
        y = y + th
        for line in wrap_px(c, inc["dev"]["alias"] + u" wants to send", w - 2 * m, "title", 8)[:3]:
            c.text((m, y), line, fill=H_FG, font="title")
            y = y + th
        c.text((m, y), u"%d file(s), %s" % (inc["count"], human_size(inc["total"])),
               fill=H_FG, font="dense")
        y = y + lh
        names = inc["names"]
        rows = len(names)
        if inc["count"] > rows:
            rows = rows + 1
        room = (by - lh * 2 - 16 - y) / lh
        if rows > room:
            rows = room
        if rows > 0:
            draw_card(c, m, y, w - m, y + rows * lh + 10, H_LINE, H_CARD)
            ly = y + lh + 2
            k = 0
            for nm in names:
                if k >= rows - (inc["count"] > len(names)):
                    break
                c.text((m + 8, ly), fit(c, nm, w - 2 * m - 16, "dense"), fill=H_FG, font="dense")
                ly = ly + lh
                k = k + 1
            if inc["count"] > k:
                c.text((m + 8, ly), u"+ %d more" % (inc["count"] - k), fill=H_SUB, font="dense")
        where = to_u(a.cfg["savedir"])
        if a.cfg["sort"]:
            where = where + u" (sorted)"
        sl = wrap_px(c, u"Saves to " + where, w - 2 * m, "dense")[:2]
        sy = by - 10 - (len(sl) - 1) * lh
        for t in sl:
            c.text((m, sy), t, fill=H_SUB, font="dense")
            sy = sy + lh
        self.button(c, (m, by, w - m, by + bh), u"Accept", 1, "accept")
        self.button(c, (m, by + bh + 10, w - m, by + bh * 2 + 10), u"Decline", 0, "decline")


class TextPage:
    """Read-only text on a canvas: drag or up/down to scroll, Back returns."""
    def __init__(self, app, title, text):
        self.app = app
        self.title = to_u(title)
        self.text = to_u(text)
        self.top = 0
        self.lines = None
        self.canvas = None
        self.y0 = None
        self.down = getattr(key_codes, "EButton1Down", None)
        self.up = getattr(key_codes, "EButton1Up", None)
        self.drag = getattr(key_codes, "EDrag", None)

    def show(self):
        a = appuifw.app
        try:
            a.set_tabs([], None)
        except:
            pass
        cb = None
        if self.down is not None:
            cb = self.on_event
        try:
            self.canvas = appuifw.Canvas(redraw_callback=self.redraw, event_callback=cb)
        except:
            self.canvas = appuifw.Canvas(redraw_callback=self.redraw)
        c = self.canvas
        c.bind(key_codes.EKeyUpArrow, lambda self=self: self.scroll(-3))
        c.bind(key_codes.EKeyDownArrow, lambda self=self: self.scroll(3))
        a.body = c
        a.title = self.title
        a.menu = [(u"Back", self.close)]
        a.exit_key_handler = self.close
        self.redraw(None)

    def close(self):
        self.canvas = None
        self.app.restore_main()

    def scroll(self, n):
        self.top = self.top + n
        self.redraw(None)

    def on_event(self, ev):
        try:
            t = ev["type"]
            y = ev["pos"][1]
            if t == self.down:
                self.y0 = y
            elif (t == self.drag or t == self.up) and self.y0 is not None:
                lh = text_h(self.canvas, "dense", 12) + 8
                n = (self.y0 - y) / lh
                if n:
                    self.y0 = self.y0 - n * lh
                    self.scroll(n)
                if t == self.up:
                    self.y0 = None
        except:
            pass

    def redraw(self, rect):
        c = self.canvas
        if c is None:
            return
        try:
            w, h = c.size
            m = 12
            lh = text_h(c, "dense", 12) + 8
            if self.lines is None:
                self.lines = wrap_px(c, self.text, w - 2 * m - 6, "dense")
            c.clear(H_BG)
            hb = h_bar(h)
            th = text_h(c, "title", 14)
            c.text((m, hb / 2 + th / 2 - 2), fit(c, self.title, w - 2 * m, "title", 8),
                   fill=H_FG, font="title")
            c.line((0, hb, w, hb), outline=H_LINE)
            rows = (h - hb - m) / lh
            n = len(self.lines)
            if self.top > n - rows:
                self.top = n - rows
            if self.top < 0:
                self.top = 0
            y = hb + lh + 2
            for line in self.lines[self.top:self.top + rows]:
                c.text((m, y), line, fill=H_FG, font="dense")
                y = y + lh
            if n > rows:
                span = h - hb - 8
                tl = span * rows / n
                ty = hb + 4 + (span - tl) * self.top / (n - rows)
                c.rectangle((w - 4, ty, w - 1, ty + tl), fill=H_SUB)
        except:
            self.app.log(u"text page: " + err_text())


def h_bar(h):
    b = h / 11
    if b < 28:
        b = 28
    return b

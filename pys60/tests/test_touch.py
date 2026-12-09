# Touch picker: drive it with scripted taps, check what gets sent.
import os, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "fake_s60"))
sys.path.insert(0, os.path.dirname(here))
import appuifw
import retrosend as rs

d = tempfile.mkdtemp() + "/"
open(d + "a.txt", "w").write("a")
open(d + "b.txt", "w").write("b")
taps = ["Mark files here", "Send marked"]


def popup(labels, title=u""):
    want = taps.pop(0)
    for i in range(len(labels)):
        if labels[i].startswith(want):
            return i
    raise AssertionError(want)

appuifw.popup_menu = popup
appuifw.multi_selection_list = lambda names, style="checkbox": (1,)


class A(rs.App):
    def __init__(self):
        self.pick_target = None

    def picked(self, paths, names=None):
        self.got = paths

a = A()
a.touch_browse(d)
assert a.got == [d + "b.txt"]
print("touch picker ok")

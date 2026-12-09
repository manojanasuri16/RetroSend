# Python for S60 2.0 (Python 2.5) pieces, shared by the Retro* apps

Everything here is **data**: nothing downloaded was ever run. Packages are
built with our own trusted ensymble source (`../ensymble/src`, shared Python
2.7 at `../mamba/py27`), patched in `ensymble/actions/py2sis.py`.

| file | what | source | sha256 |
|---|---|---|---|
| `dl/Python_2.0.0.sis` | PyS60 2.0.0 runtime, UID 0x20022ee8, version 2.0.0, name "Python runtime" (version read from its SISInfo with `decodesisx.py`) | github.com/pymo/pymo `symbian/PythonForS60/PyS60Dependencies/` | 9ba80177ae5c317297c3be876d76e6013db56813ed66b6ca1466747d314447f4 |
| `dl/pips.sis` | PIPS / Open C, UID 0x20013851, needed by the runtime on S60 3rd Ed | same folder | a58e80614b68a87cd4f95382dd4c8b2ee43789f5ad5629d69bee7ab38bb3b4d9 |
| `templates/python_ui.exe` | UI app stub (UID3 0xF020151B), embedded into each app SIS | github.com/pymo/pymo `symbian/PythonForS60/templates/` | 47e493bec6bd148b0c9648a90bc2a74f109a961625d71e676a05a5a0919e978a |
| `templates/python_console.exe` | console stub (unused) | same | 5af9263706e7485b5ae17e034535a8b1e3d5701e086006096a17e4850660626d |
| `templates/launcher.py` | what the stub runs (`execfile('default.py')`), from the 2.0 source `ext/amaretto/python_ui/src/launcher.py` | same | c824c44ca859b9adf59d821be943063f8b7d0e664a83509d5f4af5b3e00dcd8d |

The SourceForge pys60 project has no 2.0 files (1.4.5 and older only); the
2.0.0 source is at github.com/tuankien2601/PyS60 (no binaries). A second copy
of the runtime from dl.cihar.com/gammu/s60/ has the same UID but another size
(2079104 bytes); not kept. The pymo files are third-party copies of Nokia's
unmodified release, not verified against a Nokia hash.

## Building a 2.0 package

Set `PYS60_2_TEMPLATES` to the absolute path of `templates/` before running
our ensymble `py2sis`. It then writes: dependency on runtime 0x20022ee8
2.0.0, platform UIDs 0x101F7961 and 0x1028315F, the `python_ui.exe` stub,
and `launcher.py` next to `default.py` in `\private\<uid>\` (the 2.0 appui
runs launcher.py, which runs default.py). Without the variable the 1.4.5
package is built as before.

- RetroSend: `PYS60=2 sh retrosend/pys60/build_sis.sh` -> `dist/RetroSend_pys60_2.sis`
- Others (RetroBuds `RUNTIME=2.0`, SymbioLink): export `PYS60_2_TEMPLATES`
  and call the same `py2sis`; a native `.pyd` for 2.0 must be named
  `kf_<name>_0x<uid>.pyd` (2.0 ensymble rule: `${{PREFIX}}` = `kf_`, uid suffix)
  and loaded through the runtime's import hook; not done here.

## Phone side

Install order: `pips.sis` (if the phone lacks Open C), `Python_2.0.0.sis`,
then the app. The runtime SIS is signed by Nokia; expired certificate, so the
date trick may be needed. Runtime install is not tested on any phone.
Release notes name only S60 3rd Ed (all FPs) and 5th Ed; Symbian^3/Belle
(Nokia 808) is not listed and unverified.

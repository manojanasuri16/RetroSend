# RetroSend

Send and receive photos, videos, music, any file and text messages between an **old Nokia phone** (S60 3rd Edition such as the N79 and N82, and the touch-screen Nokia 808 PureView) and the **[LocalSend](https://localsend.org) app** on Android, iPhone, Windows, macOS or Linux, over Wi-Fi.

RetroSend speaks the LocalSend v2 protocol, so the other device just runs the normal LocalSend app. No cable, no Bluetooth pairing and no PC in between.

| | |
|---|---|
| **Phones** | Nokia N79 (tested on hardware), N82 (FP1, made to work, not re-tested each release) and Nokia 808 PureView (Belle, tested on hardware with the PyS60 2.0 build since 1.4.2) |
| **Other side** | LocalSend on any platform, with **Encryption turned off** |
| **Network** | Both devices on the same Wi-Fi |
| **Install** | Phone memory or memory card (tested on the N79 from the memory card) |

---

## Nokia 808 PureView (Belle)

Since 1.4.2 the PyS60 2.0 build is tested on a real 808 (Belle FP2): sending, receiving, accept/decline, cancel, browser sharing, settings and help pages all work over Wi-Fi. Installed on E: (mass memory) with Python for S60 2.0.

- `RetroSend-<version>.sis` needs Python for S60 **1.4.5**. That version sends no touch events, so on a touch phone use the keys, the centre key and the **Options** menu. Touch screens pick files from the phone's own lists (no thumbnails).
- `RetroSend-<version>-pys60-2.0.sis` needs the **Python for S60 2.0** runtime (Python 2.5, plus PIPS/Open C) and **touch works** there: tap a device, then a tile.
- Without custom firmware, install RetroSend on the same drive as Python. On the 808 the memory card is usually the **F:** drive (the file pickers also look in `F:\DCIM`, `F:\Images`, `F:\Videos`, `F:\Music`, `F:\Sounds`); received files still go to `E:\` when it exists, otherwise `C:\Data\RetroSend\`.

## Contents

- [Features](#features)
- [S60 3rd Edition FP1 phones](#s60-3rd-edition-fp1-phones)
- [Requirements](#requirements)
- [Install](#install)
- [Using RetroSend](#using-retrosend)
- [Troubleshooting](#troubleshooting)
- [Building from source](#building-from-source)
- [How it works](#how-it-works)
- [Project layout](#project-layout)
- [Credits](#credits)

---

## Features

- **Send** photos, videos, music, any file, or a text message to a LocalSend device.
- **Multi-select:** mark several files, even in different folders, and send them in one transfer.
- **Send a whole folder:** the folder structure is kept on the other device (`Album/song.mp3`).
- **Device hub:** the home screen shows this phone in the middle and the nearby LocalSend devices around it. Tap a device (or move with the arrow keys and press the centre key), then pick Photos, Videos, Music, Files, Contacts or Message. Scan, Add by IP and Settings are on the same screen.
- **Photo grid:** "Send a photo" opens a thumbnail grid (switch to the list view in Options). Touch phones use the phone's own lists instead.
- **Send contacts:** pick contacts and send them as a `.vcf` file.
- **Browser sharing:** turn it on, and any phone or PC on the Wi-Fi can open `http://<phone-ip>:53317/` in a normal browser to download the files you shared or upload files and text to the phone. No app needed on the other side.
- **Previews in the file picker:**
  - photos: the camera's built-in thumbnail (fast, even for 5 MP photos)
  - music: album art plus title, artist and album from the MP3's ID3 tags
  - videos: length and size, read from the MP4/3GP header
- **Receive** one or many files from LocalSend, with an Accept/Decline prompt (or auto-accept). Photos, music and videos are saved to `E:\Images`, `E:\Music` and `E:\Videos`, so Gallery and the Music player find them. Everything else goes to `E:\RetroSend\` (the sorting can be switched off).
- **Open received files** in the phone's own viewer or player, straight from RetroSend.
- **Cancel sending / Stop receiving** from the Options menu, at any time during a transfer.
- **Speed and time left** in the title bar while sending or receiving (e.g. `45% 120 KB/s 0:32 left`).
- **Remembers devices:** devices you've used are listed right away after a restart, and their addresses are re-checked automatically.
- **Receive text messages**, shown on screen.
- **Finds devices automatically:** remembered devices are re-checked at start. New LocalSend devices are located with a fast UDP search, about 12 seconds (needed on S60, see [How it works](#how-it-works)). You can also add a device by IP.
- **Transfer screen:** a full-screen progress bar with file name, file N of M, size, speed and time left, plus Cancel. It ends with a clear done/failed result.
- **Easy repeat sends:** the device you sent to last is listed first on the hub.
- **No permission pop-ups:** it's a native app, so it gets its permissions once, at install, and it remembers your Wi-Fi network.

## S60 3rd Edition FP1 phones

RetroSend runs on S60 3rd Edition FP1 phones (Symbian OS 9.2) as well as FP2:
that includes the **Nokia N82** and the other FP1 models. The Python
app and the memory-card helper use nothing that FP1 lacks, so the same `.sis`
installs and runs on both.

The home screen is a drawn device hub, so it does not depend on the tab bar. Everything — sending, receiving, browser sharing, the picker — is the same on FP1 and FP2.

## Requirements

**RetroSend does not need a hacked phone to install or run its features.** Every binary in the package (the Python app and its native helper) is built with only user-grantable capabilities (NetworkServices, LocalServices, ReadUserData, WriteUserData, UserEnvironment; checked in the built files and in `pys60/build_sis.sh`), and the package is self-signed. On a stock S60 3rd Edition phone, set *Software installation* to **All** and *Online certificate check* to **Off** (App. mgr. > Options > Settings) so it accepts the self-signed package. The package's own helper has no capabilities.

**Only the memory-card option uses the hack.** To start from a different drive than Python, the installer runs a small helper that writes into `\resource`, which needs an unlocked phone (Easy Hack Kit: EasyHackKit 2.0, which installs **RomPatcher+**, with **Open4All rp+** ticked and applied before you install; see the [unlock guide](https://github.com/manojanasuri16/symbian-unlock-guide)). Without it you will see **"Update error"** or **"requested application access not granted"** if the phone refuses that step, or the app closes at once when run from a different drive than Python. Fix: install RetroSend on the same drive as Python for S60, with no hack needed.

(Tested on a hacked N79 only; the "stock phone" statement comes from the capability check above, not from a test on a stock phone.)

## Install

Download from the **[latest release](https://github.com/manojanasuri16/RetroSend/releases/latest)**:

- **`PythonForS60_1_4_5_3rdEd.sis`**: Nokia's Python for S60 1.4.5 runtime (unchanged). Install it **once**.
- **`RetroSend-<version>.sis`**: the app for **Python for S60 1.4.5** (N79, N82 and other 3rd Edition phones; keys and the Options menu). Install it after Python, and install each new version over the old one.
- **`RetroSend-<version>-pys60-2.0.sis`**: the same app for the **Python for S60 2.0** runtime (touch works). It needs that runtime and PIPS/Open C installed instead of the 1.4.5 one; see [tools/pys60-2.0/README.md](tools/pys60-2.0/README.md). **Untested on hardware.** Install only one of the two app files.
- `retrosend-<version>.py`: the same app as a single script, to run from the Python Script Shell (useful for seeing errors).
- `SHA256SUMS.txt`: checksums.

On the phone:

1. **Menu → Applications → App. mgr. → Options → Settings**
   - *Software installation*: **All**
   - *Online certificate check*: **Off**
2. Copy the files to the phone (USB cable in *Mass storage* mode, Bluetooth, or a card reader). Open them in **File manager**.
3. Install **`PythonForS60_1_4_5_3rdEd.sis`** first. If it says **"Certificate expired"** (Nokia's certificate is old), set the phone's date to **2009**, install, then set the date back.
4. Install **`RetroSend-<version>.sis`** (or the `-pys60-2.0` one with the 2.0 runtime). You'll see **one** "untrusted supplier" warning, because RetroSend is self-signed. Accept it.
5. The installer asks for **phone memory or memory card**. Since 1.2.1 either works, wherever Python for S60 is installed, on an unlocked phone (tested on a Nokia N79 with RetroSend on the memory card and Python in phone memory). On a phone that isn't unlocked, install RetroSend on the same drive as Python (see [pys60/rscfix/README.md](pys60/rscfix/README.md)).

> **If RetroSend (or any Python app) does nothing when you open it,** the Python runtime is missing or damaged. Releases 1.0.0 to 1.1.1 offered a combined "with-Python" package, which could remove Python when it was replaced. Remove RetroSend and Python for S60 in App. mgr., then install Python and RetroSend again as above.

## Using RetroSend

### On the other device (once)
Open **LocalSend → Settings** and turn **Encryption off**. If "Require PIN" is on, turn it off too. Keep LocalSend open, on the same Wi-Fi as the phone.

### First start on the phone
RetroSend asks **once** which Wi-Fi network to use and remembers it. To change it later, go to *Settings → Change Wi-Fi*.

### Home screen (device hub)
Tap a device to open it, then tap a tile. With keys: arrows move the highlight, the centre key presses, **Options** lists every action. The top-right button (or Options → Settings) holds the Receive settings, Log and About. An incoming transfer shows a full-screen Accept / Decline.

The tiles:
- **Photos** opens a thumbnail grid (`E:\Images`, or the first of the usual photo folders found; you are asked which if several exist, including `F:` ones). **Videos / Music** open the list picker in `E:\Videos` or `E:\Music` (or the `F:` equivalents). On touch phones the lists are the phone's own.
- **Files** lets you pick a drive and browse anywhere. Use *Options → Mark whole folder* to send a folder.
- **Contacts**: tick contacts, then pick a device. They're sent as a `.vcf` file.
- **Message**: send a text.
- Browser sharing (Settings): pick files that browsers may download (see below).
- Scan, *Add by IP* and *Forget this device* are on the home screen and in Options.

**Picker keys:**

| Key | Action |
|---|---|
| Up / Down (or 2 / 8) | Move |
| Centre (or 5, or Right) | Open a folder, or mark/unmark a file |
| Left | Go up a folder |
| Options → **Send marked (N)** | Choose a device and send |
| Options → Open file | Opens it in the phone's viewer or player |
| Options → Mark whole folder | Marks every file in the selected folder |
| Options → Mark / unmark | Same as the centre key |
| Options → Mark all files here / Unmark all | |
| Options → Grid view (photos) | Switch from the list to the photo grid (the grid's Options has List view) |
| Right softkey | Back / cancel |

After *Send marked*, pick the device. If your device isn't listed, choose **Scan again** (finding a new device takes about 12 seconds) or **Enter IP address...** and type the IP shown in LocalSend.

### Receiving and settings
Open the Settings list with the top-right button (or Options → Settings):
- **Received files**: the last 30 received files. Open one, send it on, or show it in its folder.
- **Received folder: ...**: the picker over the folder files are saved to (`E:\RetroSend\` by default).
- **Auto-accept: ON/OFF**
- **Sort into Images/Music/Videos: ON/OFF**
- **Browser sharing: ON/OFF**: shows the address to open in a browser when it's on.
- **Share files to a browser**: pick the files browsers may download.
- **Device name**: rename this phone.
- **Change Wi-Fi**
- **Log**: what happened, useful for troubleshooting.
- **About and help**: the version number and a short help.
- **Can't send to a PC?**: firewall and Encryption help.
- **Exit**

### Browser sharing
Turn on **Browser sharing** in the settings. On any phone, tablet or PC on the same Wi-Fi, open `http://<phone-ip>:53317/` in a browser to:
- download the files you chose to share
- upload one or more files to the phone
- send a text message to the phone

Anyone on the same Wi-Fi can open that page while it's on, so turn it off when you're done.

When someone sends you files, RetroSend lists them and asks you to **Accept**. Progress shows in the title bar.

### Cancelling
While a transfer runs, the first Options item is **Cancel sending** (the other device is told) or **Stop receiving** (the half-received file is deleted).

### Closing
Use **Options → Exit**. On S60 the red key only hides an app. If RetroSend says *"already running in the background"*, hold the **Menu** key, select the other RetroSend and press **C**.

## Troubleshooting

| Problem | Fix |
|---|---|
| Other device not found | LocalSend open? **Encryption off**? Same Wi-Fi? Try *Scan again*, or *Enter IP address*. |
| Phone finds the PC but sending to it fails or times out | The PC is blocking the phone. In LocalSend set **Encryption off** and **restart LocalSend** (the setting only applies at start). Allow port **53317** in the firewall: Linux `sudo ufw allow from 192.168.1.0/24 to any port 53317` (use your own Wi-Fi range), Windows: allow LocalSend on *Private* networks. The app also explains this under **Settings → Can't send to a PC?** |
| Phone not found by the other device | In LocalSend, add the phone manually with the IP shown in RetroSend's About and help. |
| "Create WLAN connection in offline mode?" | The phone is in the **Offline** profile. Answer Yes, or switch to **General**. |
| App pauses 1-2 s at start | That's the phone starting Wi-Fi (a blocking system call). Normal. |
| "Certificate expired" during install | Set the date to 2009, install, set it back. |
| "needs a PIN" | Turn off *Require PIN* in LocalSend. |
| Anything else | Open the **Log**, or read `E:\retrosend_log.txt` with the phone in Mass storage mode. It records every step and error. |

## Building from source

Tested on Linux (Manjaro). Needs `curl`, `git`, `python3` and `openssl`. Everything else is downloaded into `tools/` by the setup script. Nothing is installed system-wide.

```sh
tools/setup.sh                 # private Python 2.7, patched Ensymble, PyS60 runtime
pys60/build_sis.sh             # -> pys60/dist/RetroSend.sis and retrosend.py
sh pys60/tests/run.sh          # Python 2.2 syntax check + protocol, locate, media, picker, grid, web tests
```

**PyS60 2.0 variant** (touch, Python 2.5 runtime):

```sh
PYS60=2 sh pys60/build_sis.sh  # -> pys60/dist/RetroSend_pys60_2.sis
```

This needs third-party files (the 2.0 runtime, PIPS and the `python_ui.exe` stub) in `tools/pys60-2.0/dl/` and `templates/`. They are **not in git**; sources and sha256 are in [tools/pys60-2.0/README.md](tools/pys60-2.0/README.md). Tested on a Nokia 808 since 1.4.2.

`pys60/build_sis.sh` creates a self-signed certificate in `pys60/cert/` on first run. It's valid 2008-2037; see the install notes for why. Keep the key private: it's in `.gitignore`.

**Running without installing:** install Python for S60 and its *Script Shell*, copy `retrosend-<version>.py` from the release (or `pys60/dist/retrosend.py`) to `E:\Python\`, then *Python → Options → Run script*. Errors show on screen.

## How it works

RetroSend implements the receiving and sending parts of the **[LocalSend protocol v2](https://github.com/localsend/protocol)** over plain HTTP: `register`, `info`, `prepare-upload`, `upload` and `cancel`. Discovery is a UDP multicast announcement plus a UDP halving search for devices whose address PyS60 can't see. Text messages are a `text/plain` file with a `preview` field.

The app targets **Python for S60 1.4.5** (Python 2.2.2, 2008; the optional 2.0 build runs the same code on Python 2.5), so the code avoids anything newer than Python 2.2 (`pys60/tools/check_py22.py` enforces this). Along the way it hit several PyS60 quirks, documented in **[docs/PYS60-NOTES.md](docs/PYS60-NOTES.md)**:

- Sockets only work on the **main thread**, through callbacks. A background thread has no Symbian active scheduler, and the app freezes. RetroSend is fully single-threaded and event-driven.
- `socket.close()` **stops the whole Wi-Fi connection** and closes the shared socket server, so RetroSend never closes sockets while running (it uses `shutdown()` instead).
- `bind(("", port))` fails. Use `"0.0.0.0"`.
- `accept()` reports a wrong peer address (`0.8.0.0`), and `getpeername()` isn't implemented. So when a LocalSend device registers, RetroSend finds its IP by announcing to half of the remaining addresses per round (UDP, no connections) and watching for its answer.
- `random.randint(0, 0x7fffffff)` overflows on Python 2.2.

## Project layout

```
pys60/                  native S60 app (Python for S60 1.4.5)
  retrosend.py          the app: protocol, async networking, UI, picker; VERSION is defined here
  launcher.py           tiny starter (installed as default.py): shows any start-up error on screen
  media.py              ID3 tags/album art and MP4 duration    } pasted into the app
  hub.py                device hub home screen (touch + keys)  } at build time
  grid.py               photo grid screen                      }
  webshare.py           browser sharing (web page, download/upload) }
  picker.py             file picker, previews, shared drawing helpers }
  transfer.py           full-screen transfer progress           }
  build_sis.sh          builds RetroSend.sis (reads VERSION from retrosend.py)
  icon.svg
  tests/                PC tests with stand-ins for the S60 modules (appuifw, e32, ...)
  tools/check_py22.py   rejects Python features newer than 2.2
  tools/py2sis_rscfix.py  installer step that runs the memory-card helper
  rscfix/               appuifwmodule.rsc + README for the memory-card fix
tools/setup.sh          downloads the build tools
tools/ensymble-retrosend.patch   makes Ensymble work with current OpenSSL on Linux
native/rscfix/         source of the memory-card helper (retrosend_rscfix.exe)
tools/pys60-2.0/        notes for the PyS60 2.0 build (third-party files not in git)
docs/PYS60-NOTES.md     PyS60 pitfalls found while building this
```

## More apps for the Nokia N79

- **[RetroTorch](https://github.com/manojanasuri16/RetroTorch)**: a torch app: the camera's LED flash as a steady light, plus the screen, keypad and extra lights.
- **[RetroTele](https://github.com/manojanasuri16/RetroTele)**: a Telegram client that talks to Telegram directly, no PC or proxy needed.

Like this app, both are Python for S60 1.4.5 apps that install to phone memory or the memory card.

## Source code of components

The reusable parts of RetroSend live in their own open-source repos (MIT):

- [localsend-py22](https://github.com/manojanasuri16/localsend-py22): the LocalSend protocol v2 client and server for Python 2.2 / PyS60.
- [pys60-toolbox](https://github.com/manojanasuri16/pys60-toolbox): the memory-card fix (rscfix), packaging tools and Python 2.2 checkers.
- [symbian-s60v3-toolchain](https://github.com/manojanasuri16/symbian-s60v3-toolchain): the Linux toolchain used to build native Symbian parts.

The full list is on the [RetroArchive Open source page](https://manojanasuri16.github.io/RetroArchive/opensource/), and RetroSend's own page is on [RetroArchive](https://manojanasuri16.github.io/RetroArchive/apps/retrosend/).

## Credits

- [LocalSend](https://localsend.org) and its [protocol](https://github.com/localsend/protocol). RetroSend is an independent client, not affiliated with LocalSend.
- [Python for S60](https://sourceforge.net/projects/pys60/) by Nokia. The releases include Nokia's signed Python for S60 1.4.5 runtime, unchanged.
- [Ensymble](https://github.com/essaic/ensymble) by Jussi Ylänen, for building SIS packages.

## License

MIT, see [LICENSE](LICENSE). Third-party components keep their own licences.

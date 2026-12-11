# PhoneDeck

Give an old phone a new life as a **touch dashboard for your PC**: live hardware stats,
what's playing on Spotify, Claude Code token usage, and buttons that control the PC
(volume, microphone, your own shortcuts).

The phone is just a screen: the PC runs a small Python server, and the phone shows it
full-screen in a browser, connected over the **USB cable** (`adb reverse`). No Wi-Fi is
needed, latency is low, and the phone charges at the same time.

```
PC: python3 -m phonedeck ──(SSE over USB / adb reverse)──► Phone: http://localhost:8765
     ├─ CPU, GPU, RAM, network, disk (psutil + sysfs)
     ├─ Media (MPRIS: Spotify, browsers, VLC …)
     ├─ Claude Code usage (~/.claude/projects/*.jsonl)
     └─ Actions: volume, mute, microphone, your own buttons
```

Built for and tested on a OnePlus 8 Pro + Ubuntu (also tested on a Galaxy S23). Any
Android phone and Linux PC should work. **Windows** is supported too (see
[Windows](#windows)) – it has been tested in a simulated Windows environment, not yet on
a real Windows PC.

> The user interface is in Danish. Names of pages, buttons and settings below are given
> as they appear on screen, with an English explanation.

## Features

Swipe left and right between the pages. The dots at the bottom show where you are, and
the page you last looked at is remembered. Which pages are shown, and in which order, is
chosen under *Indstillinger → Sider* (Settings → Pages).

| Page | Contents |
|---|---|
| **Forside** (home) | Build it yourself on a fixed grid (4×2 to 8×4) with CPU, GPU, RAM, network, disk, music, Claude, donut, clock, GitHub heatmap and **shortcut buttons** from your Stream Deck. Default: CPU, GPU, music, Claude, a system bar and a **Menu button** in the bottom-right corner. The Menu opens settings and the editor on the PC, and has a button for every page so you can jump straight to it. The Menu button is an ordinary element (under *System* in the editor), so it can be moved, resized, removed or put on your own pages |
| **System** | CPU with per-core load, GPU (hotspot/edge, power, clock, fan, VRAM), RAM, network and disk. The CPU/GPU charts show both load and temperature. The button in the corner of the CPU card places CPU and GPU side by side or on top of each other |
| **Musik** (music) | Large cover art, title/artist/album, playback controls, a volume slider that only changes the player, a **visualizer** that can be toggled and takes the colour of the program playing (Spotify green, Firefox orange …), a heart to **like** the song, and **next song** at the bottom. Tap it for the queue, **search** (add songs to the queue) and your **playlists** (requires the Spotify connection, see below) |
| **Claude** | A **donut** showing what's left of your plan limits (5 hours + week). It shows less detail the smaller it is, and a countdown to the reset once a limit is used up. Also tokens in the 5-hour window (input/output/cache), time to reset, today, 7 days, split per model, a usage chart for the last week (tap a bar for its number; 24 hours in the editor) and a heatmap |
| **GitHub** | A GitHub-style contribution calendar for the last year (tap a day to see its count), and the **repos you committed to** with commits and the latest commit per repo. Private repos are shown with your own token (see below) |
| **Knapper** (buttons) | A **Stream Deck**: default buttons (volume, microphone, playback, full screen, lock screen, screenshot) plus your own, with optional colours and folders. Programs with an open window are marked **Aktiv** (active), and tapping them only shows a short message that the program is already open (see *Active marking* below). Edited in the browser on the PC |
| **Lyd** (audio) | A **mixer**: volume and mute per program, choose the output (speakers/headset) and input device and their volume, a **microphone level meter** and a **push-to-talk** button (the microphone is on only while you hold it, and the PC mutes it again if the phone lets go or disconnects) |
| **Vejr** (weather) | The weather now, the next 24 hours (temperature and chance of rain) and 7 days from [Open-Meteo](https://open-meteo.com) – free, no account or key. Set your town in the settings |
| **Kalender** (calendar) | The next event with a countdown, and the agenda for the coming days from up to three calendars (the secret ICS link from Google, Outlook, iCloud …). Repeating events, exceptions and moved meetings are handled |
| **Hjem** (Home Assistant) | Your lights, switches, scenes, scripts, covers and sensors as tiles: tap to switch or run, tap the bar to dim a light. Uses a long-lived access token |
| **Netværk** (network) | Ping with a graph, average and packet loss, local and public IP, and **VPN on/off** for Tailscale and NetworkManager WireGuard/VPN connections |
| **Batterier** (batteries) | Battery level of your headset, mouse, keyboard and controllers (UPower) and of the phone itself, with a warning when one runs low |
| **Udklip** (clipboard) | **Clipboard history** – tap an entry to copy it again on the PC – and a **gallery of your latest screenshots**: view them large, copy the image or open it on the PC. The history only lives in memory and skips copies a password manager marks as secret |
| **Diske** (disks) | Free space per drive and **SMART health** of NVMe and SATA drives (wear, spare, media errors, temperature, power-on hours) via UDisks2 – no root needed |
| **FPS** | A **speedometer** of the PC's frame rate, with the program in focus, average, lowest value and a graph of the last minute. Red/green limits and the top of the scale (the monitor's refresh rate by default) are set in the settings. Measuring only runs while a speedometer is on the phone's screen |
| **Skrivebord** (desktop) | Big switches for GNOME's **night light** (with warmth), **do not disturb** and **dark/light theme** |
| **Your own pages** | Up to 10 extra grid pages, built in the editor from the same elements as the home page |

Media uses MPRIS on Linux and the system media controls on Windows (Spotify, browsers,
VLC …), so no API keys are needed. The music page can
be limited to Spotify only, or to everything except browsers.
The screen is kept on while the dashboard is open (Wake Lock API). When the PC has been
unreachable for a minute, the phone is allowed to sleep again; the screen is kept on once
more as soon as the connection is back. If the phone isn't in
full screen after 10 seconds, PhoneDeck switches to full screen (or asks you to tap the
screen once, when the browser requires it).

Burn-in protection for AMOLED: pure black background, the whole layout shifts a few
pixels every minute, and the screen dims automatically at night (23–07 by default).

### Visualizer

The visualizer shows the real frequencies of the sound the PC is playing. The audio is
captured with PipeWire's `pw-record` and analysed with numpy. Everything happens locally,
and only the bar heights are sent to the phone, never the audio itself. The bars only
move while the music is playing, so other sounds (Discord, system sounds …) don't move
them when the music is paused. Capturing only runs while the visualizer is enabled
**and** the music page is open. The phone keeps sending an "I'm still watching" signal,
and without it the PC stops capturing within 4 seconds.

### GitHub and Claude heatmaps

- **GitHub** is read from your public contributions page, so no token is needed. Set your
  user name in the settings. Private contributions are only counted if
  *Private contributions* is enabled on your profile.
- **GitHub repos** you committed to come from GitHub's commit search (7, 30 or 90 days, or
  a year). Without a token only public repos are found. To include **private repos**, make
  a [fine-grained token](https://github.com/settings/personal-access-tokens/new) with
  *Contents: Read-only* for the repos you want, paste it under *Indstillinger → GitHub*
  and switch on *Vis private repos*. The token stays on the PC and is only sent to
  api.github.com.
- **Claude Code** is counted from the local logs. Claude Code deletes old logs (after 30
  days by default), so PhoneDeck keeps the daily totals in
  `~/.cache/phonedeck/claude_daily.json`. The heatmap therefore fills up over time.

## Getting started (PC)

> **Step-by-step installation guides:** [Linux](docs/install-linux.md) · [Windows](docs/install-windows.md) – from a fresh PC to the dashboard on your phone,
> including optional packages, autostart, troubleshooting, updating and uninstalling.

Requires Python 3.11+, `psutil` and PyGObject. The visualizer also needs `numpy` and
PipeWire (`pw-record`). On Ubuntu:

```bash
sudo apt install python3-psutil python3-gi python3-numpy pipewire-bin adb
```

```bash
git clone https://github.com/baremikkel/PhoneDeck.git && cd PhoneDeck
python3 -m phonedeck
```

Open <http://localhost:8765> on the PC to see the dashboard.

### Autostart

```bash
mkdir -p ~/.config/systemd/user && cp scripts/phonedeck.service ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now phonedeck
```

The service starts with your graphical session.

### Icon in the top bar

While PhoneDeck runs, it puts a small phone icon in the top bar (like Spotify or Albert).
It is white when a phone shows the dashboard and grey otherwise, and its menu connects
the phone, opens the dashboard, editor and settings, and restarts or stops PhoneDeck.
It uses AppIndicator, which Ubuntu has built in; on other GNOME setups install the
*AppIndicator and KStatusNotifierItem Support* extension (KDE and Xfce work as they are).
Needs `gir1.2-ayatanaappindicator3-0.1` (preinstalled on Ubuntu). Turn it off with
`tray = false` under `[server]` in the config.

### Windows

1. Install **Python 3.11+** from [python.org](https://www.python.org/downloads/) (tick *Add
   to PATH*), then in the project folder:

   ```powershell
   py -m pip install -r requirements-windows.txt
   py -m phonedeck
   ```

2. **Temperatures and GPU** work without extra programs: PhoneDeck reads the GPU (load,
   VRAM, temperature, fan, clock – any brand) from the display driver and an approximate
   CPU temperature from the motherboard's thermal zone, like Task Manager does.
   *Optional:* if [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor)
   runs with *Options → Remote Web Server → Run* (port 8085), PhoneDeck also uses it for
   the exact CPU temperature, GPU power/hotspot and SMART.
3. **Phone:** install adb (`winget install Google.PlatformTools`) and run
   `powershell -ExecutionPolicy Bypass -File scripts\phone-connect.ps1`.
4. **Autostart:** `powershell -ExecutionPolicy Bypass -File scripts\install-autostart-windows.ps1`
   (adds a shortcut to your Startup folder that runs PhoneDeck without a console window;
   `-Remove` takes it away again).

What differs on Windows:

| Feature | Windows |
|---|---|
| Volume buttons | the Windows volume keys (with the usual pop-up) |
| Microphone mute, volume level | needs the optional `pycaw` package |
| Now playing (title, cover) | needs the optional `winrt-Windows.Media.Control` packages; without them the play/next buttons still work as media keys |
| Player's own volume | not available – use the Windows volume mixer |
| Visualizer | needs `numpy` and `soundcard` (listens to the speakers) |
| Programs | the shortcuts in your Start menu; *Aktiv* = the program has a visible window. No program icons (an emoji is shown) |
| Keyboard shortcuts | built in – no ydotool needed |
| Commands | run with `cmd /c` |
| Lyd page (mixer) | Linux only (PipeWire) – hidden on Windows |
| Batterier, Skrivebord | Linux only (UPower, GNOME) – hidden on Windows |
| Diske | space per drive; SMART health (wear, spare, hours, data written, temperature) via the optional LibreHardwareMonitor |
| CPU temperature | the motherboard's thermal zone (approximate); exact with the optional LibreHardwareMonitor |
| FPS | counts DirectX frames through Windows' event log (ETW), in a window and in full screen, on any GPU brand. Run `scripts\allow-fps-windows.ps1` once (adds you to *Performance Log Users*). Vulkan/OpenGL games are not measured |
| Settings | `%APPDATA%\PhoneDeck` instead of `~/.config/phonedeck` |

## The phone

1. **Enable developer options:** Settings → About phone → tap *Build number* 7 times.
2. **Enable USB debugging:** Settings → System → Developer options.
3. Connect the phone to the PC over USB and run:

   ```bash
   ./scripts/phone-connect.sh
   ```

   Accept "Allow USB debugging" on the phone the first time. The script sets up
   `adb reverse`, keeps the screen on while charging and opens the dashboard (reusing the
   same Chrome tab every time).

   **Tip:** run `./scripts/install-command.sh` once, and you can just type `phonedeck`
   from any folder. It starts PhoneDeck if it isn't running and connects the phone.
   It also has `phonedeck status`, `start`, `stop`, `restart`, `log`, `editor` and
   `settings`.
4. Tap the **clock** (or *Fuld skærm* on the buttons page) for full screen, or just wait
   10 seconds. In Chrome you can also choose *Add to Home screen*, so it opens as a
   full-screen app.

> `adb reverse` is reset when the cable is unplugged, the PC restarts or adb stops. While
> PhoneDeck runs it checks every 3 seconds and sets it up again by itself for any
> connected phone with USB debugging allowed, so after the first time you only need to
> plug the phone in. Turn it off with `adb_reverse = false` under `[server]` in the config.

## Settings

Open **<http://localhost:8765/settings>** on the PC (or tap *Menu* on the phone). The menu
on the left lists every section by category, and the search box (press `/`) shows only the
settings that match, e.g. "token" or "vibrér".

- **Sider** (pages): drag a page by its handle (⠿) to change the order you swipe through,
  and turn pages on and off. Changes are saved at once. *Layout* opens the page in the
  editor.
- **Visning** (display): night dimming (your own hours), pixel shifting against burn-in,
  automatic full screen and the number of buttons per row.
- **Extension settings**, grouped by the extension's category (AI, Musik, Udvikling …).
  For example:
  - **Spotify queue:** MPRIS doesn't expose the queue, so it's fetched from Spotify's Web
    API. Create a free app at
    [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard) with the
    redirect URI `http://127.0.0.1:8765/spotify/callback`, paste the Client ID, and press
    *Forbind Spotify* (connect Spotify). PKCE is used (no client secret) with read-only
    access to the player. The login token is stored in
    `~/.config/phonedeck/spotify_token.json` (readable only by you).
  - **Claude limits:** the donut shows how much is left of the 5-hour window and the
    week. Options (the newest numbers win when more than one is set up):
    - **Claude Code status line (recommended, Windows and Linux, no login):** run
      `py scripts/install-claude-statusline.py` (Linux: `python3 …`). It adds a status line
      to `~/.claude/settings.json` (other settings are kept; `--remove` takes it out again).
      Claude Code then hands over the plan limits itself after each reply, the same
      percentages as `/usage`. They only update while you use Claude Code, and need a
      Pro, Max or Ultra plan. It is not documented whether the Claude desktop app's Code
      tab runs status lines; the Claude Code CLI does.
    - **Also use my Claude Code login:** fetches your plan's real usage from Anthropic, so
      the numbers stay current when Claude Code isn't running. The token is read locally
      from `~/.claude/.credentials.json`, which only the Claude Code CLI writes (not the
      Claude desktop app), is only sent to `api.anthropic.com`, and is never stored,
      refreshed or shown by PhoneDeck. When it expires, PhoneDeck asks the Claude Code CLI
      to renew it (`claude -p /usage`: a local command with no model call and no tokens
      used, and no session is saved), so the numbers work from startup. The CLI is found on
      `PATH`, in `~/.local/bin` or in the VS Code extension. Claude Code's sign-in itself
      still ends now and then (logins have a maximum lifetime); then run `phonedeck login`,
      which finds the CLI the same way and opens Claude Code's sign-in. The
      endpoint isn't officially documented and may stop working. Results are cached, and
      PhoneDeck backs off when rate limited.
    - **Own estimate:** set a limit in tokens per 5-hour window and optionally per week.
      The page shows your largest block in the last 30 days as a guide.

    A separate setting flips the donut to show used instead of remaining.
  - **Vibrate when Claude is done:** run `py scripts/install-claude-hooks.py` (Linux:
    `python3 …`) once. It adds a *Stop* and a *Notification* hook to Claude Code
    (`~/.claude/settings.json`, your own hooks are kept; `--remove` takes them out). The
    phone then vibrates and shows a short message when Claude has finished an answer or
    waits for you (e.g. a permission). Only the event and the project folder's name are
    sent, to PhoneDeck on this computer. Each can be switched off under *Claude Code*. The
    phone can only vibrate while the dashboard is open and after it has been tapped once.

## Editor: pages and Stream Deck buttons

The editor (**<http://localhost:8765/editor>**) has two tabs, a row of **page buttons** like the phone's Menu (every page except *Knapper* opens in the grid editor, *Knapper* opens the Stream Deck), and below them a **live
preview** of the phone that updates while you edit, before you save.

### Sider (pages)

- Pick the page in the selector: **Forside** (home), a **standard page** (System, Claude,
  Vejr …) or one of your own pages. Choose *+ Ny side …* to create a new one. Your own
  pages can be renamed and deleted here and reordered under Settings → Pages.
- **Standard pages** open with a grid that matches their built-in look. Move, resize,
  remove or add elements and save: the phone then shows your layout, and the page is
  marked *(ændret)*. **Standardlayout** gives the page its original look back.
- Choose a grid size. **Drag across empty cells** to mark an area and pick what goes
  there, or **drag an element from the list** straight into the grid. Drag an element to
  move it, and drag its corner to resize it.
- The element list is **grouped by category** (System, AI, Musik, Udvikling, Andet), and
  the Stream Deck buttons by the folder they live in.
- **Gå til side** (go to page) in the element list places a button that switches the phone
  to another page, e.g. a Musik button on the home page.
- **Elements from extensions:** every card on an extension's page (e.g. the music player,
  the Claude donut, the 24-hour chart and the GitHub heatmap) can be placed on the home
  page and your own pages. When you add an extension, its elements show up automatically.
  An extension marks a card with `data-widget="name"` and
  `data-widget-name="Display name"` in its `page.html`.
- **Element settings** (*Indstillinger*): elements where it makes sense have their own
  settings – the Claude usage chart (7 days per day, 7 days per 6 hours, or 24 hours),
  the weather (hours ahead, number of days), the calendar agenda (how many days ahead),
  the clipboard and screenshot lists (how many) and the GitHub repo list (how many, sorted
  by latest commit or most commits). An extension declares them with `data-settings` on
  its card and reads the choice from `data-s-<key>`.
- **Display options** (*Vis*): click an element in the grid to choose what it shows – the
  header, the frame and background, and parts such as the graph, the cover, the volume or
  the numbers. Buttons can hide their name, icon or frame, or be **invisible** (still
  pressable). Every element also adapts to its size by itself, so small boxes show less.
  An extension offers its own parts by marking them with `data-opt="key"` and
  `data-opt-name="Display name"`.

### Knapper (Stream Deck)

Open the editor on the PC, or tap *Redigér knapper* (edit buttons) on the phone to open
it on the computer. A button can:

- **Open a program:** choose from your installed programs (including Steam games and
  snaps). The icon and name are filled in automatically. If the program is already
  running, the button doesn't start a second copy but shows a short message on the phone.
- **Open a website** in the default browser, e.g. Messenger. The button gets the
  website's own icon (favicon) as soon as you have typed the address. The PC fetches it
  once and keeps it in `~/.cache/phonedeck/siteicons/`.
- **Send a keyboard shortcut**, e.g. Ctrl+Shift+T. On GNOME this goes through the
  PhoneDeck GNOME helper (see *Active marking* below); on other desktops it needs
  [`ydotool`](https://github.com/ReimuNotMoe/ydotool) with `ydotoold` running, because
  Wayland allows no other way. Built in on Windows.
- **Run a command or script**, e.g. `~/shortcut_scripts/my-script.sh`.
- **Built-in actions:** volume, mute, microphone, playback and full screen.
- **Folder** (*Mappe*): on the phone the folder opens with a back button. In the editor,
  double-click a folder to open it. Drag a button onto a folder to move it in, or onto
  *Tilbage* (back) to move it out. Folders can be nested up to 3 levels, and a folder can
  also be placed on the home page.
- **Go to page** (*Gå til side*): switches the phone to a given page, e.g. Musik, Claude
  or one of your own pages. Nothing runs on the PC; handy on the home page.

Under *Visning* (display) each button can hide its name, icon or frame, or be an
**invisible** button that still works when tapped.

Drag buttons to reorder them, choose an emoji, built-in icon, program icon or the website's icon, and use
*Test på computeren* (test on the computer). When you press **Gem** (save), the phone
updates immediately. Buttons are stored in `~/.config/phonedeck/buttons.json`.

### Active marking

A program is **Aktiv** (active) when it has an open window, not merely when it runs in
the background:

- Under GNOME, Wayland hides other programs' windows. Install the small extension in
  `gnome-extension/`, and PhoneDeck gets the answer from GNOME itself:

  ```bash
  ./scripts/install-gnome-helper.sh
  ```

  Then log out and back in. The same helper also presses the **keyboard shortcuts** of
  your buttons and counts frames for the **FPS** speedometer, so neither `xdotool` nor
  `ydotool` is needed. It also reads the clipboard for the **Udklip** history: on GNOME
  under Wayland, `wl-paste` can only read it by grabbing the keyboard focus for a moment,
  which closes launchers like Albert and interrupts typing, so there the history needs
  helper version 3 and is off without it. It only answers D-Bus calls from your own user.
- Without the helper, XWayland programs (Discord, Spotify, Steam games …) are checked
  with `xdotool` if it is installed, and native Wayland programs count as active as long
  as they run.

## Extensions

Everything beyond the core (system, Stream Deck, home page, settings) is an
**extension**, and each one lives in its own folder:

```
extensions/
  music/         Musik      – player, own volume, visualizer
  spotify/       Musik      – next song, queue, like, search, playlists (Spotify Web API)
  mixer/         Musik      – volume per program, devices, mic meter, push-to-talk
  claude-code/   AI         – usage, plan donut, heatmap
  github/        Udvikling  – contribution heatmap
  weather/       Hjem       – weather now, 24 hours, 7 days (Open-Meteo)
  calendar/      Hjem       – next event + agenda from ICS links
  home-assistant/ Hjem      – lights, switches, scenes, sensors
  network/       System     – ping, IP addresses, VPN on/off
  battery/       System     – batteries of headsets, mice, controllers, the phone
  clipboard/     System     – clipboard history, screenshot gallery
  disks/         System     – space per drive, SMART health
  fps/           System     – frame-rate speedometer
  desktop/       System     – night light, do not disturb, dark/light theme (GNOME)
```

- **Add** an extension by putting a folder in `extensions/` or in
  `~/.config/phonedeck/extensions/`. It shows up on the phone and in the settings within
  a few seconds, without a restart.
- **Remove** the folder, and the extension disappears again: its page, elements and
  settings.
- **Category:** `"category"` in `extension.json` groups extensions, so e.g. Claude Code
  and a ChatGPT extension both end up under *AI*. Without a category it goes under
  *Andet* (other). Settings and editor elements use the same categories.

An extension consists of:

| File | Contents |
|---|---|
| `extension.json` | name, category, description, page title, `platforms` (e.g. `["linux"]`), elements and settings (text, number, on/off, choice, **secret** – stored but never sent back to a browser –, info, status, buttons) |
| `backend.py` | optional: `class Extension` with `state()`, `action()`, `http_get()`, `info()`, `settings_changed()`, `stop()` |
| `page.html` | optional: a page on the phone |
| `page.js` | optional: `PhoneDeck.register("<id>", {render, tick, page, rebuilt, widgets})` |
| `page.css` | optional: styling |

See `examples/hello-extension/` for a small, commented example. The format is described
at the top of `phonedeck/extensions.py`.

## Configuration

```bash
mkdir -p ~/.config/phonedeck
cp config.example.toml ~/.config/phonedeck/config.toml
```

Here you can change the host, port, update interval and GPU name. Everything else is set
on the settings page and stored in `~/.config/phonedeck/settings.json`.

Buttons set up with `[[buttons]]` in `config.toml` (the old format) are moved into the
editor automatically the first time.

## Security

By default the server only listens on `127.0.0.1`, so it can only be reached from the PC
itself and from the phone over USB. Actions are a fixed list plus the buttons you define
yourself. The API rejects requests from other websites in your browser (every call needs
a special header and the right `Host`), so a malicious page can neither press buttons nor
create new ones.
Only set `host = "0.0.0.0"` if you trust your network, because then anyone on it can
control the buttons.

## Known limitations

- **Spotify as a snap:** the snap sandbox (AppArmor) only allows D-Bus calls from
  "ordinary" processes. Running PhoneDeck from a normal terminal or as a systemd service
  works. Started from inside another sandbox, the call is rejected.
- **Claude token numbers** come from Claude Code's local logs, i.e. usage from *this* PC.
  The plan donut is only exact with the status line or the login option; otherwise the
  5-hour window is an estimate.

## Ideas / roadmap

- [x] Automatic `adb reverse` when the phone is plugged in
- [ ] Turn off/dim the screen when the PC is locked or asleep
- [ ] Battery protection (stop charging at ~60 % with ACC/Magisk)
- [x] More pages (calendar, weather, Home Assistant)
- [x] Windows support (built-in sensors, LibreHardwareMonitor optional) – not yet tested on a real Windows PC
- [x] FPS speedometer
- [x] Website icons (favicons) on Stream Deck buttons
- [ ] Minimal Android ROM (LineageOS without Google) in kiosk mode

### Extension ideas

Extensions that would make sense on a desk deck (each one a folder in `extensions/`):

**AI**
- [ ] ChatGPT / OpenAI usage and limits, next to Claude Code
- [ ] Local models: Ollama status, loaded model, VRAM use, tokens/s

**Udvikling (development)**
- [ ] GitHub notifications, open PRs and review requests, CI status for your repos
- [ ] Docker containers: running/stopped, CPU/RAM, start/stop/restart buttons
- [ ] Git status of your project folders (branch, uncommitted changes, ahead/behind)
- [ ] systemd services: status and restart buttons
- [ ] Pomodoro / focus timer with session history

**Kommunikation (communication)**
- [ ] Discord: mute/deafen, current voice channel, who is talking
- [ ] Unread counts for mail, Slack, Messenger etc.
- [x] Today's calendar (ICS link) with a countdown to the next meeting

**Musik og lyd (music and audio)**
- [x] Audio mixer: volume per app (PipeWire) and switching output/input device
- [x] Spotify: like the current song, playlists, search and add to queue
- [x] Microphone level meter and push-to-talk button

**System**
- [x] Network: ping/latency, public IP, VPN on/off (Tailscale, WireGuard)
- [x] Battery of connected devices (headset, mouse, controller via UPower)
- [x] Clipboard history and screenshot gallery
- [x] Disk space per drive and SMART health
- [x] Night light, do-not-disturb and dark/light theme toggles for GNOME

**Hjem og andet (home and other)**
- [x] Home Assistant: lights, scenes, sensors and buttons
- [x] Weather (rain radar still open)
- [ ] OBS Studio: scenes, start/stop recording and streaming, live indicator
- [ ] Steam: friends online, current game, recently played
- [ ] Twitch: followed channels that are live
- [ ] Stocks / crypto ticker (read-only)
- [ ] Notes / to-do list synced with a local file

## License

MIT

# Jota Tribute

A tray-only Windows 10/11 app that plays YNWA every day at 20:00.

## Behaviour
- Runs quietly in the Windows system tray. There is no main window or console window.
- Registers itself to start when the current Windows user signs in.
- Plays the included `YNWA.mp3` at 20:00, once per calendar day.
- If the PC is off at 20:00, that day's playback is skipped.
- Right-click the tray icon for **Play tribute now** or **Exit**.
- Exiting closes the app but leaves auto-start enabled.
- Manual playback counts as that day's playback.

## Build on Windows
1. Install Python 3.11 or newer from https://www.python.org/downloads/ and enable **Add Python to PATH**.
2. Download or clone this repository, keeping `JotaTribute.py`, `Build JotaTribute.bat`, and `YNWA.mp3` together.
3. Double-click `Build JotaTribute.bat`.
4. The finished app will be at `dist\JotaTribute.exe`. The MP3 is bundled inside the EXE.
5. Move the EXE to a permanent folder, such as `%LOCALAPPDATA%\JotaTribute`.
6. Run it once. It appears in the system tray and registers itself for Windows startup.

The build script uses a terminal window only while building. The finished EXE runs without a terminal window.

## Logs and playback state
- Log: `%LOCALAPPDATA%\JotaTribute\app.log`
- Once-per-day state: `%LOCALAPPDATA%\JotaTribute\state.json`

Keep the EXE in the same permanent location after its first launch, because the Windows startup entry points to that file.

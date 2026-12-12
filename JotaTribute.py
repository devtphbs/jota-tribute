import sys
import json
import logging
import winreg
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import QTimer, QUrl, Qt, QStandardPaths
from PySide6.QtGui import QAction, QIcon, QPainter, QPen, QBrush, QColor, QFont, QPixmap
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

APP_NAME = "JotaTribute"
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

STATE_DIR = Path.home() / "AppData" / "Local" / APP_NAME
STATE_FILE = STATE_DIR / "state.json"
LOG_FILE = STATE_DIR / "app.log"
STATE_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
)

def find_audio_file() -> Path:
    # Prefer the MP3 bundled into the EXE by PyInstaller.
    if getattr(sys, "frozen", False):
        bundled = Path(sys._MEIPASS) / "YNWA.mp3"
        if bundled.is_file():
            return bundled

    # Also support running the Python source beside YNWA.mp3.
    beside_app = Path(__file__).resolve().parent / "YNWA.mp3"
    if beside_app.is_file():
        return beside_app

    # Final fallback: the user's Documents folder.
    documents = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.DocumentsLocation
    )
    return Path(documents or (Path.home() / "Documents")) / "DiogoJota" / "YNWA.mp3"

AUDIO_FILE = find_audio_file()

def make_tray_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor("#8f1024"), 2))
    painter.setBrush(QBrush(QColor("#8f1024")))
    painter.drawEllipse(3, 3, 58, 58)
    painter.setPen(QPen(QColor("#ffffff")))
    painter.setFont(QFont("Arial", 31, QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "J")
    painter.end()
    return QIcon(pixmap)

class JotaTribute:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName(APP_NAME)
        self.app.setQuitOnLastWindowClosed(False)

        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(1.0)

        self.tray = QSystemTrayIcon(make_tray_icon(), self.app)
        self.tray.setToolTip("Jota Tribute — daily remembrance at 20:00")

        menu = QMenu()
        play_now = QAction("Play tribute now")
        play_now.triggered.connect(self.play_manual)
        menu.addAction(play_now)
        menu.addSeparator()
        exit_action = QAction("Exit")
        exit_action.triggered.connect(self.exit_app)
        menu.addAction(exit_action)
        self.tray.setContextMenu(menu)
        self.tray.show()

        self.player.errorOccurred.connect(self.on_audio_error)

        self.timer = QTimer()
        self.timer.timeout.connect(self.check_schedule)
        self.timer.start(1000)

        self.enable_startup()
        self.check_schedule()
        logging.info("Started. Audio file: %s", AUDIO_FILE)

    def read_state(self):
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def already_played_today(self):
        return self.read_state().get("last_played_date") == datetime.now().date().isoformat()

    def mark_played_today(self):
        state = self.read_state()
        state["last_played_date"] = datetime.now().date().isoformat()
        STATE_FILE.write_text(json.dumps(state), encoding="utf-8")

    def play_audio(self):
        if not AUDIO_FILE.is_file():
            logging.error("Audio file not found: %s", AUDIO_FILE)
            self.tray.showMessage(
                "Jota Tribute",
                "YNWA.mp3 could not be found.",
                QSystemTrayIcon.MessageIcon.Warning,
                5000,
            )
            return

        self.player.stop()
        self.player.setSource(QUrl.fromLocalFile(str(AUDIO_FILE)))
        self.player.play()
        self.mark_played_today()
        logging.info("Playback started")

    def play_manual(self):
        self.play_audio()

    def check_schedule(self):
        now = datetime.now()
        if now.hour == 20 and now.minute == 0 and not self.already_played_today():
            self.play_audio()

    def on_audio_error(self, error, error_string):
        if error != QMediaPlayer.Error.NoError:
            logging.error("Audio error: %s", error_string)

    def enable_startup(self):
        try:
            if getattr(sys, "frozen", False):
                command = f'"{sys.executable}"'
            else:
                pythonw = Path(sys.executable).with_name("pythonw.exe")
                runner = pythonw if pythonw.exists() else Path(sys.executable)
                command = f'"{runner}" "{Path(__file__).resolve()}"'

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_SET_VALUE
            ) as key:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, command)
            logging.info("Windows startup entry registered")
        except Exception:
            logging.exception("Could not register Windows startup")

    def exit_app(self):
        self.timer.stop()
        self.player.stop()
        self.tray.hide()
        # Keep the startup entry so it opens again at the next Windows sign-in.
        self.app.quit()

    def run(self):
        return self.app.exec()

if __name__ == "__main__":
    instance = JotaTribute()
    sys.exit(instance.run())

"""
main.py — Application entry point.

Run with:
    python main.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor, QPalette

from constants import DARK_BG, PANEL_BG, TEXT_MAIN
from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("passRVAE vs passBiRVAE")

    p = QPalette()
    p.setColor(QPalette.ColorRole.Window,        QColor(DARK_BG))
    p.setColor(QPalette.ColorRole.WindowText,    QColor(TEXT_MAIN))
    p.setColor(QPalette.ColorRole.Base,          QColor(PANEL_BG))
    p.setColor(QPalette.ColorRole.AlternateBase, QColor(DARK_BG))
    p.setColor(QPalette.ColorRole.Text,          QColor(TEXT_MAIN))
    p.setColor(QPalette.ColorRole.Button,        QColor(PANEL_BG))
    p.setColor(QPalette.ColorRole.ButtonText,    QColor(TEXT_MAIN))
    app.setPalette(p)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

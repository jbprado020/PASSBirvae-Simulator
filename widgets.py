"""
widgets.py — Reusable PyQt6 widget helpers: GlossaryLabel, StepButton,
             make_log_box, and styled_group.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QLabel, QPushButton, QTextEdit, QGroupBox
from PyQt6.QtCore import Qt

from constants import (
    PANEL_BG, PANEL_BG2, BORDER_COL,
    BIRVAE_COL, TEXT_MAIN, TEXT_DIM,
    ACCENT_GRN, ACCENT_YLW,
    GLOSSARY,
)


# ── Factory helpers ────────────────────────────────────────────────────────────

def make_log_box(border: str = BORDER_COL) -> QTextEdit:
    """Create a read-only, monospaced log/output text box."""
    box = QTextEdit()
    box.setReadOnly(True)
    box.setStyleSheet(f"""
        QTextEdit {{
            background-color: {PANEL_BG};
            color: {TEXT_MAIN};
            border: 1px solid {border};
            border-radius: 6px;
            padding: 10px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 11px;
            line-height: 1.6;
        }}
    """)
    return box


def styled_group(title: str, color: str) -> QGroupBox:
    """Create a QGroupBox with a colored border and title."""
    g = QGroupBox(title)
    g.setStyleSheet(f"""
        QGroupBox {{
            border: 1px solid {color};
            border-radius: 8px;
            margin-top: 14px;
            padding: 6px;
            font-size: 12px;
            font-weight: bold;
            color: {color};
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 6px;
        }}
    """)
    return g


# ── Custom widgets ─────────────────────────────────────────────────────────────

class GlossaryLabel(QLabel):
    """A label that displays a glossary term with a hover tooltip definition."""

    def __init__(self, term: str, parent=None):
        short, full = GLOSSARY.get(term, (term, "No definition available."))
        super().__init__(f"  ❓ {short}", parent)
        self.setToolTip(full)
        self.setCursor(Qt.CursorShape.WhatsThisCursor)
        self.setStyleSheet(f"""
            color: {ACCENT_YLW};
            font-size: 10px;
            background: {PANEL_BG2};
            border: 1px solid {BORDER_COL};
            border-radius: 4px;
            padding: 2px 6px;
        """)


class StepButton(QPushButton):
    """Sidebar step button with idle / active / done visual states."""

    def __init__(self, num: int, label: str):
        super().__init__(f"  {num}. {label}")
        self._idle()

    # ── State styles ───────────────────────────────────────────────────────────

    def _idle(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background: {PANEL_BG};
                color: {TEXT_DIM};
                border: 1px solid {BORDER_COL};
                border-radius: 6px;
                padding: 9px 12px;
                text-align: left;
            }}
            QPushButton:hover {{
                border-color: {BIRVAE_COL};
                color: {TEXT_MAIN};
            }}
        """)

    def set_active(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background: {BIRVAE_COL}22;
                color: {BIRVAE_COL};
                border: 2px solid {BIRVAE_COL};
                border-radius: 6px;
                padding: 9px 12px;
                font-weight: bold;
                text-align: left;
            }}
        """)

    def set_done(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background: {ACCENT_GRN}18;
                color: {ACCENT_GRN};
                border: 1px solid {ACCENT_GRN};
                border-radius: 6px;
                padding: 9px 12px;
                text-align: left;
            }}
        """)

    def reset(self):
        self._idle()

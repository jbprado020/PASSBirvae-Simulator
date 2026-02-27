"""
main_window.py — MainWindow: UI layout and all step-rendering logic.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import math

import numpy as np
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFrame, QSplitter,
    QProgressBar, QGroupBox, QTabWidget, QScrollArea,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QTextCharFormat, QTextCursor

from constants import (
    DARK_BG, PANEL_BG, BORDER_COL,
    RVAE_COL, BIRVAE_COL,
    TEXT_MAIN, TEXT_DIM,
    ACCENT_GRN, ACCENT_YLW, ACCENT_PRP,
    ENTROPY_COL,
    GLOBAL_STYLE, GLOSSARY, STEP_DEFS,
)
from simulators import PassRVAESimulator, PassBiRVAESimulator
from utils import (
    password_entropy, shannon_entropy, strength_label,
    entropy_bar, encrypt_latent, decrypt_latent,
)
from widgets import GlossaryLabel, StepButton, make_log_box, styled_group

import hashlib


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("passRVAE  vs  passBiRVAE  —  Educational Comparison")
        self.setMinimumSize(1340, 860)
        self.setStyleSheet(GLOBAL_STYLE)
        self.rvae         = PassRVAESimulator()
        self.birvae       = PassBiRVAESimulator()
        self.current_step = 0
        self.password     = ""
        self.step_data    = {}
        self._build_ui()

    # ══════════════════════════════════════════════════════════════════════════
    # UI Construction
    # ══════════════════════════════════════════════════════════════════════════

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        vlay = QVBoxLayout(root)
        vlay.setContentsMargins(14, 14, 14, 10)
        vlay.setSpacing(10)

        vlay.addWidget(self._header())
        vlay.addWidget(self._input_row())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(2)
        splitter.setStyleSheet(f"QSplitter::handle{{background:{BORDER_COL};}}")
        splitter.addWidget(self._sidebar())
        splitter.addWidget(self._main_area())
        splitter.setSizes([270, 1060])
        vlay.addWidget(splitter, stretch=1)

        vlay.addWidget(self._bottom_bar())

    def _header(self):
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        top   = QHBoxLayout()
        title = QLabel("🔐  passRVAE  vs  passBiRVAE")
        title.setFont(QFont("Consolas", 15, QFont.Weight.Bold))
        title.setStyleSheet(f"color:{TEXT_MAIN};")
        sub = QLabel("Interactive Step-by-Step Algorithm Comparison  ·  with Entropy & Encryption")
        sub.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px;")
        sub.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        top.addWidget(title)
        top.addWidget(sub, stretch=1)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color:{BORDER_COL};")

        lay.addLayout(top)
        lay.addWidget(sep)
        return w

    def _input_row(self):
        w   = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        lbl = QLabel("Password:")
        lbl.setStyleSheet(f"color:{TEXT_DIM};")

        self.pwd_input = QLineEdit("password123")
        self.pwd_input.setMinimumHeight(36)
        self.pwd_input.setStyleSheet(f"""
            QLineEdit {{
                background:{PANEL_BG}; color:{TEXT_MAIN};
                border:1px solid {BORDER_COL}; border-radius:6px;
                padding:4px 10px; font-size:13px;
            }}
            QLineEdit:focus {{ border-color:{BIRVAE_COL}; }}
        """)

        self.btn_start = QPushButton("▶  Start Comparison")
        self.btn_start.setMinimumHeight(36)
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.setStyleSheet(f"""
            QPushButton {{
                background:{BIRVAE_COL}; color:{DARK_BG};
                border:none; border-radius:6px;
                padding:4px 18px; font-weight:bold; font-size:12px;
            }}
            QPushButton:hover {{ background:#A5D6FF; }}
        """)
        self.btn_start.clicked.connect(self._on_start)

        lay.addWidget(lbl)
        lay.addWidget(self.pwd_input, stretch=1)
        lay.addWidget(self.btn_start)
        return w

    def _sidebar(self):
        w   = QWidget()
        w.setMaximumWidth(280)
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        hdr = QLabel("ALGORITHM STEPS")
        hdr.setStyleSheet(f"color:{TEXT_DIM}; font-size:10px; letter-spacing:2px; padding:2px 0;")
        lay.addWidget(hdr)

        self.step_buttons = []
        for num, label, _ in STEP_DEFS:
            btn = StepButton(num, label)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, n=num: self._run_step(n))
            lay.addWidget(btn)
            self.step_buttons.append(btn)

        lay.addSpacing(10)

        # Glossary box
        gbox = QGroupBox("📖  Term Glossary")
        gbox.setStyleSheet(f"""
            QGroupBox {{
                border:1px solid {BORDER_COL}; border-radius:8px;
                margin-top:10px; padding:4px;
                color:{ACCENT_YLW}; font-size:11px; font-weight:bold;
            }}
            QGroupBox::title {{ subcontrol-origin:margin; left:10px; padding:0 4px; }}
        """)
        glay = QVBoxLayout(gbox)
        glay.setSpacing(3)
        hint = QLabel("Hover over any  ❓  label\nin the step panels to read\nthe full definition.")
        hint.setStyleSheet(f"color:{TEXT_DIM}; font-size:10px;")
        glay.addWidget(hint)

        scroll  = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background:transparent; border:none;")
        inner   = QWidget()
        ilay    = QVBoxLayout(inner)
        ilay.setSpacing(2)
        ilay.setContentsMargins(0, 0, 0, 0)
        for term in GLOSSARY:
            ilay.addWidget(GlossaryLabel(term))
        ilay.addStretch()
        scroll.setWidget(inner)
        glay.addWidget(scroll)
        lay.addWidget(gbox, stretch=1)

        # Legend
        leg = QWidget()
        leg.setStyleSheet(
            f"background:{PANEL_BG}; border:1px solid {BORDER_COL}; border-radius:6px;")
        ll = QVBoxLayout(leg)
        ll.setContentsMargins(8, 6, 8, 6)
        ll.setSpacing(3)
        leg_title = QLabel("LEGEND")
        leg_title.setStyleSheet(f"color:{TEXT_DIM}; font-size:9px; letter-spacing:2px;")
        ll.addWidget(leg_title)
        for col, name, desc in [
            (RVAE_COL,    "passRVAE",   "Unidirectional GRU"),
            (BIRVAE_COL,  "passBiRVAE", "Bidirectional GRU"),
            (ENTROPY_COL, "Entropy",    "Strength Analysis"),
            (ACCENT_PRP,  "Encrypt",    "XOR + SHA-256 Key"),
        ]:
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color:{col}; font-size:13px;")
            txt = QLabel(
                f"<b style='color:{col};'>{name}</b>"
                f"<span style='color:{TEXT_DIM}; font-size:10px;'>  {desc}</span>")
            row.addWidget(dot)
            row.addWidget(txt, stretch=1)
            ll.addLayout(row)
        lay.addWidget(leg)

        return w

    def _main_area(self):
        w   = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 0, 0, 0)
        lay.setSpacing(6)

        self.step_title = QLabel("Select a step from the sidebar  →")
        self.step_title.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
        self.step_title.setStyleSheet(f"color:{TEXT_DIM};")
        self.step_desc_lbl = QLabel("")
        self.step_desc_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px;")
        lay.addWidget(self.step_title)
        lay.addWidget(self.step_desc_lbl)

        self.diff_banner = QLabel("")
        self.diff_banner.setWordWrap(True)
        self.diff_banner.setStyleSheet(f"""
            background:{PANEL_BG};
            border-left:3px solid {ACCENT_GRN};
            color:{ACCENT_GRN};
            padding:6px 12px;
            font-size:11px;
            border-radius:0 6px 6px 0;
        """)
        self.diff_banner.hide()
        lay.addWidget(self.diff_banner)

        self.tabs = QTabWidget()

        # Tab 1: side-by-side comparison
        cmp_tab = QWidget()
        cmp_lay = QVBoxLayout(cmp_tab)
        cmp_lay.setContentsMargins(6, 6, 6, 6)
        cmp_lay.setSpacing(6)

        panels = QWidget()
        prow   = QHBoxLayout(panels)
        prow.setContentsMargins(0, 0, 0, 0)
        prow.setSpacing(8)

        grp_r = styled_group("passRVAE  (Original)", RVAE_COL)
        gl_r  = QVBoxLayout(grp_r)
        self.log_rvae = make_log_box(RVAE_COL + "55")
        gl_r.addWidget(self.log_rvae)

        grp_b = styled_group("passBiRVAE  (Enhanced)", BIRVAE_COL)
        gl_b  = QVBoxLayout(grp_b)
        self.log_birvae = make_log_box(BIRVAE_COL + "55")
        gl_b.addWidget(self.log_birvae)

        prow.addWidget(grp_r)
        prow.addWidget(grp_b)
        cmp_lay.addWidget(panels, stretch=1)
        self.tabs.addTab(cmp_tab, "⚖  Side-by-Side Comparison")

        # Tab 2: entropy & encryption
        ent_tab = QWidget()
        ent_lay = QVBoxLayout(ent_tab)
        ent_lay.setContentsMargins(6, 6, 6, 6)
        grp_e = styled_group("Entropy & Encryption Analysis", ENTROPY_COL)
        gl_e  = QVBoxLayout(grp_e)
        self.log_entropy = make_log_box(ENTROPY_COL + "55")
        gl_e.addWidget(self.log_entropy)
        ent_lay.addWidget(grp_e)
        self.tabs.addTab(ent_tab, "🔒  Entropy & Encrypt/Decrypt")

        lay.addWidget(self.tabs, stretch=1)

        prog_row = QHBoxLayout()
        plbl = QLabel("Progress:")
        plbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:10px;")
        self.progress = QProgressBar()
        self.progress.setRange(0, len(STEP_DEFS))
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(5)
        self.progress.setStyleSheet(f"""
            QProgressBar {{ background:{PANEL_BG}; border:none; border-radius:3px; }}
            QProgressBar::chunk {{ background:{BIRVAE_COL}; border-radius:3px; }}
        """)
        prog_row.addWidget(plbl)
        prog_row.addWidget(self.progress, stretch=1)
        lay.addLayout(prog_row)
        return w

    def _bottom_bar(self):
        w   = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 2, 0, 0)
        lay.setSpacing(6)

        def nav_btn(label, color):
            b = QPushButton(label)
            b.setMinimumHeight(34)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(f"""
                QPushButton {{
                    background:{color}22; color:{color};
                    border:1px solid {color}; border-radius:6px;
                    padding:4px 16px; font-weight:bold;
                }}
                QPushButton:hover {{ background:{color}44; }}
                QPushButton:disabled {{ opacity:0.3; }}
            """)
            return b

        self.btn_prev  = nav_btn("◀  Previous", TEXT_DIM)
        self.btn_next  = nav_btn("Next  ▶",     BIRVAE_COL)
        self.btn_reset = nav_btn("↺  Reset",    RVAE_COL)

        self.btn_prev.clicked.connect(lambda: self._run_step(self.current_step - 1))
        self.btn_next.clicked.connect(lambda: self._run_step(self.current_step + 1))
        self.btn_reset.clicked.connect(self._on_reset)

        self.status_lbl = QLabel("Ready — enter a password and click  ▶ Start Comparison")
        self.status_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px;")

        lay.addWidget(self.btn_prev)
        lay.addWidget(self.btn_next)
        lay.addStretch()
        lay.addWidget(self.status_lbl)
        lay.addStretch()
        lay.addWidget(self.btn_reset)
        self._update_nav()
        return w

    # ══════════════════════════════════════════════════════════════════════════
    # Event Handlers
    # ══════════════════════════════════════════════════════════════════════════

    def _on_start(self):
        pwd = self.pwd_input.text().strip()
        if not pwd:
            self._status("⚠  Enter a password first.", RVAE_COL)
            return
        if len(pwd) > 40:
            self._status("⚠  Max 40 characters.", RVAE_COL)
            return
        self.password     = pwd
        self.current_step = 0
        self._precompute(pwd)
        self._reset_visuals()
        self._run_step(1)

    def _on_reset(self):
        self.step_data    = {}
        self.current_step = 0
        self.password     = ""
        self._reset_visuals()
        self._status("Reset — enter a password and click  ▶ Start", TEXT_DIM)

    # ══════════════════════════════════════════════════════════════════════════
    # Precomputation
    # ══════════════════════════════════════════════════════════════════════════

    def _precompute(self, pwd: str):
        d, r, b = {}, self.rvae, self.birvae
        d['password'] = pwd

        # Tokenization
        d['r_tokens'] = r.tokenize(pwd)
        d['b_tokens'] = b.tokenize(pwd)

        # Embeddings
        d['r_embeds'] = r.simple_embedding(d['r_tokens'])
        d['b_embeds'] = b.contextual_embedding(d['b_tokens'])

        # GRU encoding
        d['r_hidden'] = r.unidirectional_encoding(d['r_embeds'])
        d['b_hidden'] = b.bidirectional_encoding(d['b_embeds'])

        # VAE latent space
        d['r_z'], d['r_mu'], d['r_lv'] = r.vae_latent_space(d['r_hidden'])
        d['b_z'], d['b_mu'], d['b_lv'] = b.vae_latent_space(d['b_hidden'])

        # Decoding
        d['r_decoded'] = r.decode(d['r_z'], len(pwd))
        d['b_decoded'] = b.decode(d['b_z'], len(pwd))

        # Losses
        d['r_recon'], d['r_kl'], d['r_total'] = r.compute_loss(pwd, d['r_decoded'], d['r_mu'], d['r_lv'])
        d['b_recon'], d['b_kl'], d['b_total'] = b.compute_loss(pwd, d['b_decoded'], d['b_mu'], d['b_lv'])

        # Entropy
        d['entropy_bits'], d['charset'] = password_entropy(pwd)
        d['shannon_h']                  = shannon_entropy(pwd)
        d['strength'], d['strength_col'] = strength_label(d['entropy_bits'])

        # Encrypt / decrypt
        d['r_enc_bytes'], d['r_enc_b64'] = encrypt_latent(d['r_z'], pwd)
        d['b_enc_bytes'], d['b_enc_b64'] = encrypt_latent(d['b_z'], pwd)
        d['r_z_dec'] = decrypt_latent(d['r_enc_bytes'], pwd, r.latent_dim)
        d['b_z_dec'] = decrypt_latent(d['b_enc_bytes'], pwd, b.latent_dim)

        self.step_data = d

    # ══════════════════════════════════════════════════════════════════════════
    # Step Runner
    # ══════════════════════════════════════════════════════════════════════════

    def _run_step(self, step_num: int):
        if not self.step_data:
            self._status("⚠  Click '▶ Start Comparison' first.", RVAE_COL)
            return
        if step_num < 1 or step_num > len(STEP_DEFS):
            return

        self.current_step = step_num
        _, label, desc    = STEP_DEFS[step_num - 1]

        for i, btn in enumerate(self.step_buttons):
            if   i + 1 < step_num:  btn.set_done()
            elif i + 1 == step_num: btn.set_active()
            else:                   btn.reset()

        self.step_title.setText(f"Step {step_num} / {len(STEP_DEFS)}  —  {label}")
        self.step_title.setStyleSheet(
            f"color:{BIRVAE_COL}; font-size:14px; font-weight:bold;")
        self.step_desc_lbl.setText(desc)
        self.progress.setValue(step_num)
        self.log_rvae.clear()
        self.log_birvae.clear()
        self.diff_banner.hide()

        if step_num in (7, 8):
            self.tabs.setCurrentIndex(1)
            self.log_entropy.clear()
        else:
            self.tabs.setCurrentIndex(0)

        {
            1: self._step1, 2: self._step2, 3: self._step3,
            4: self._step4, 5: self._step5, 6: self._step6,
            7: self._step7, 8: self._step8,
        }[step_num]()

        self._update_nav()
        self._status(f"Step {step_num}: {label}", ACCENT_GRN)

    # ══════════════════════════════════════════════════════════════════════════
    # Log-box Writing Helpers
    # ══════════════════════════════════════════════════════════════════════════

    def _w(self, box, text, color=None):
        cur = box.textCursor()
        cur.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color or TEXT_MAIN))
        cur.insertText(text + "\n", fmt)
        box.setTextCursor(cur)
        box.ensureCursorVisible()

    def _h(self, box, t, col):  self._w(box, t, col)
    def _p(self, box):          self._w(box, "")
    def _dim(self, box, t):     self._w(box, t, TEXT_DIM)
    def _ok(self, box, t):      self._w(box, t, ACCENT_GRN)

    def _banner(self, text: str):
        self.diff_banner.setText(f"💡  KEY DIFFERENCE:  {text}")
        self.diff_banner.show()

    def _gref(self, box, *terms):
        self._w(box, "  📖 Terms: " + "  |  ".join(terms), ACCENT_YLW)
        self._p(box)

    # ══════════════════════════════════════════════════════════════════════════
    # Step Rendering Methods
    # ══════════════════════════════════════════════════════════════════════════

    def _step1(self):
        d, pwd = self.step_data, self.step_data['password']
        for box, tokens, tag, col in [
            (self.log_rvae,   d['r_tokens'], "passRVAE",   RVAE_COL),
            (self.log_birvae, d['b_tokens'], "passBiRVAE", BIRVAE_COL),
        ]:
            self._h(box, f"━━  TOKENIZATION  [{tag}]  ━━", col)
            self._gref(box, "Tokenization", "Token")
            self._dim(box, "Tokenization converts each character to a numeric index")
            self._dim(box, "so the neural network can process the password as numbers.")
            self._p(box)
            self._h(box, f"  Input: '{pwd}'  (length={len(pwd)})", col)
            self._p(box)
            self._h(box, "  Char    ASCII    Token-idx", col)
            self._dim(box, "  " + "─" * 28)
            for i, (ch, tk) in enumerate(zip(pwd, tokens)):
                self._w(box, f"  [{i:02d}]  '{ch}'  →  {ord(ch):3d}   →  {tk:3d}")
            self._p(box)
            self._ok(box, f"  Token array: {tokens}")
            self._p(box)
            self._dim(box, "✓ Vocabulary: ASCII 33–126  (95 printable characters)")
            self._dim(box, "✓ Both algorithms share identical tokenization.")
        self._banner(
            "Tokenization is identical in both algorithms — differences begin at Step 2 (Embedding).")

    def _step2(self):
        d, pwd = self.step_data, self.step_data['password']
        toks   = d['r_tokens']

        self._h(self.log_rvae, "━━  SIMPLE EMBEDDING  [passRVAE]  ━━", RVAE_COL)
        self._gref(self.log_rvae, "Embedding", "Token")
        self._dim(self.log_rvae, "DEFINITION: Embedding maps each token ID to a dense")
        self._dim(self.log_rvae, "vector of real numbers representing that character.")
        self._p(self.log_rvae)
        self._h(self.log_rvae, "  passRVAE uses SINGLE-TOKEN embedding:", RVAE_COL)
        self._dim(self.log_rvae, "  Only the current character is embedded.")
        self._dim(self.log_rvae, "  ⚠ No awareness of surrounding characters.")
        self._p(self.log_rvae)
        for i, (ch, t) in enumerate(zip(pwd, toks)):
            self._w(self.log_rvae,
                    f"  pos {i:02d}  embed( '{ch}' )  →  vector[{self.rvae.hidden_dim}]")
        self._p(self.log_rvae)
        self._dim(self.log_rvae, "Embedding dimension  =  hidden_dim  =  8  (demo)")
        self._dim(self.log_rvae, "Real model           =  hidden_dim  =  256")

        self._h(self.log_birvae, "━━  CONTEXTUAL EMBEDDING  [passBiRVAE]  ━━", BIRVAE_COL)
        self._gref(self.log_birvae, "Embedding", "Token")
        self._dim(self.log_birvae, "DEFINITION: passBiRVAE concatenates THREE embeddings")
        self._dim(self.log_birvae, "— prev, current, next — forming a 3-token context window.")
        self._p(self.log_birvae)
        self._h(self.log_birvae, "  Context window per position (prev | curr | next):", BIRVAE_COL)
        self._p(self.log_birvae)
        for i, emb in enumerate(d['b_embeds']):
            pc = pwd[i - 1] if i > 0 else "PAD"
            cc = pwd[i]
            nc = pwd[i + 1] if i < len(pwd) - 1 else "PAD"
            self._w(self.log_birvae,
                    f"  pos {i:02d}  ['{pc}' | '{cc}' | '{nc}']  →  "
                    f"vector[{self.birvae.hidden_dim * 3}]")
        self._p(self.log_birvae)
        self._ok(self.log_birvae, "  Embedding dim = 3 × hidden_dim = 24  (demo)")
        self._ok(self.log_birvae, "  Captures local character relationships ✓")
        self._banner(
            "passBiRVAE embeds 3× more information per position by looking at the previous and next character too.")

    def _step3(self):
        d, pwd = self.step_data, self.step_data['password']
        n      = len(pwd)

        self._h(self.log_rvae, "━━  UNIDIRECTIONAL GRU  [passRVAE]  ━━", RVAE_COL)
        self._gref(self.log_rvae, "GRU", "Hidden State")
        self._dim(self.log_rvae, "DEFINITION: GRU (Gated Recurrent Unit) maintains a")
        self._dim(self.log_rvae, "hidden state h that summarises the sequence so far.")
        self._p(self.log_rvae)
        self._h(self.log_rvae, "  Forward Pass only  →  (left to right)", RVAE_COL)
        self._p(self.log_rvae)
        for i in range(n):
            prev = f"h[{i-1}]" if i > 0 else "h[init=0]"
            self._w(self.log_rvae, f"  h[{i}] = GRU( embed[{i}]='{pwd[i]}',  {prev} )")
        self._p(self.log_rvae)
        h_r = d['r_hidden']
        self._h(self.log_rvae, f"  Final hidden state  h[{n-1}]:", RVAE_COL)
        self._ok(self.log_rvae, f"  [{', '.join(f'{x:.4f}' for x in h_r)}]")
        self._p(self.log_rvae)
        self._dim(self.log_rvae, "⚠ Each position only knows what came BEFORE it.")
        self._dim(self.log_rvae, "   Future characters are invisible to the encoder.")

        self._h(self.log_birvae, "━━  BIDIRECTIONAL GRU  [passBiRVAE]  ━━", BIRVAE_COL)
        self._gref(self.log_birvae, "Bidirectional", "GRU", "Hidden State")
        self._dim(self.log_birvae, "DEFINITION: Runs TWO GRU passes — forward and backward —")
        self._dim(self.log_birvae, "then sums (or concatenates) them at each position.")
        self._p(self.log_birvae)
        self._h(self.log_birvae, "  Forward Pass  →", BIRVAE_COL)
        for i in range(n):
            self._w(self.log_birvae, f"  h_fwd[{i}] = GRU_fwd( embed[{i}]='{pwd[i]}' )")
        self._p(self.log_birvae)
        self._h(self.log_birvae, "  Backward Pass  ←", BIRVAE_COL)
        for i in range(n - 1, -1, -1):
            self._w(self.log_birvae, f"  h_bwd[{i}] = GRU_bwd( embed[{i}]='{pwd[i]}' )")
        self._p(self.log_birvae)
        self._h(self.log_birvae, "  Combined:  h[i] = h_fwd[i] + h_bwd[i]", BIRVAE_COL)
        h_b = d['b_hidden']
        self._ok(self.log_birvae, f"  [{', '.join(f'{x:.4f}' for x in h_b)}]")
        self._p(self.log_birvae)
        self._ok(self.log_birvae, "✓ Every position sees BOTH past and future context.")
        self._banner(
            "passBiRVAE encodes full context: each position knows all characters before AND after it.")

    def _step4(self):
        d = self.step_data
        for box, mu, lv, z, tag, col in [
            (self.log_rvae,   d['r_mu'], d['r_lv'], d['r_z'], "passRVAE",   RVAE_COL),
            (self.log_birvae, d['b_mu'], d['b_lv'], d['b_z'], "passBiRVAE", BIRVAE_COL),
        ]:
            sigma = np.exp(0.5 * lv)
            self._h(box, f"━━  VAE LATENT SPACE  [{tag}]  ━━", col)
            self._gref(box, "VAE", "Latent Space", "Reparameterization",
                       "μ (mu)", "σ (sigma)", "ε (epsilon)")
            self._dim(box, "DEFINITION: The VAE encoder maps the hidden state to a")
            self._dim(box, "probability distribution N(μ, σ²) in latent space.")
            self._dim(box, "We then SAMPLE a point z from this distribution.")
            self._p(box)
            self._h(box, "  Step A — Compute Mean  μ:", col)
            self._dim(box, "  μ = Linear( hidden_state )")
            self._dim(box, "  Represents the 'center' of the latent distribution.")
            self._ok(box, f"  μ = [{', '.join(f'{x:.4f}' for x in mu)}]")
            self._p(box)
            self._h(box, "  Step B — Compute Log-Variance  log(ω²):", col)
            self._dim(box, "  log_var = Linear( hidden_state )")
            self._dim(box, "  Controls how wide/uncertain the distribution is.")
            self._ok(box, f"  log(ω²) = [{', '.join(f'{x:.4f}' for x in lv)}]")
            self._p(box)
            self._h(box, "  Step C — Compute Std-Dev  σ:", col)
            self._dim(box, "  σ = exp( 0.5 × log(ω²) )")
            self._ok(box, f"  σ = [{', '.join(f'{x:.4f}' for x in sigma)}]")
            self._p(box)
            self._h(box, "  Step D — Reparameterization Trick:", col)
            self._dim(box, "  Sample ε ~ N(0, I)  (random noise)")
            self._dim(box, "  Then:  z = μ + σ ⊙ ε")
            self._dim(box, "  This keeps the operation differentiable for training.")
            self._ok(box, f"  z = [{', '.join(f'{x:.4f}' for x in z)}]")
            self._p(box)
            self._dim(box, "z is the compressed 'fingerprint' of the password.")
        self._banner(
            "Same VAE structure in both — but passBiRVAE's richer hidden state creates a more expressive latent space.")

    def _step5(self):
        d, pwd = self.step_data, self.step_data['password']
        for box, decoded, tag, col in [
            (self.log_rvae,   d['r_decoded'], "passRVAE",   RVAE_COL),
            (self.log_birvae, d['b_decoded'], "passBiRVAE", BIRVAE_COL),
        ]:
            self._h(box, f"━━  DECODING  [{tag}]  ━━", col)
            self._gref(box, "Top-K Sampling", "Latent Space")
            self._dim(box, "DEFINITION: The GRU decoder takes z and generates")
            self._dim(box, "characters one-by-one using Top-K sampling.")
            self._dim(box, "At each step it picks from the K most likely next chars.")
            self._p(box)
            self._h(box, "  Decoding sequence:", col)
            for i, ch in enumerate(decoded):
                match = '✓' if ch == pwd[i] else '✗'
                self._w(box, f"  step {i+1:02d}  →  '{ch}'  (idx {ord(ch)-33})  {match}")
            self._p(box)
            matches  = sum(1 for a, b in zip(pwd, decoded) if a == b)
            accuracy = matches / len(pwd) * 100
            self._h(box, "  Summary:", col)
            self._dim(box, f"  Original      : '{pwd}'")
            self._w(box,   f"  Reconstructed : '{decoded}'")
            self._ok(box,  f"  Char matches  : {matches}/{len(pwd)}  ({accuracy:.1f}%)")
            self._p(box)
            self._dim(box, "NOTE: demo uses random weights — real model achieves")
            self._dim(box, "much higher accuracy after training on password datasets.")
        self._banner(
            "In a trained model, passBiRVAE reconstructs passwords more accurately due to its richer encoding.")

    def _step6(self):
        d = self.step_data
        for box, recon, kl, total, tag, col in [
            (self.log_rvae,   d['r_recon'], d['r_kl'], d['r_total'], "passRVAE",   RVAE_COL),
            (self.log_birvae, d['b_recon'], d['b_kl'], d['b_total'], "passBiRVAE", BIRVAE_COL),
        ]:
            self._h(box, f"━━  LOSS COMPUTATION  [{tag}]  ━━", col)
            self._gref(box, "Reconstruction Loss", "KL Divergence", "VAE")
            self._dim(box, "Loss = how wrong the model is. Lower loss = better model.")
            self._dim(box, "Two components are combined during training:")
            self._p(box)
            self._h(box, "  1. Reconstruction Loss  L_recon:", col)
            self._dim(box, "     DEFINITION: Measures how different the reconstructed")
            self._dim(box, "     password is from the original.")
            self._dim(box, "     Formula: cross-entropy sum over all character positions")
            self._w(box,   f"     Char mismatches  : {int(recon)}")
            self._ok(box,  f"     L_recon          = {recon:.4f}")
            self._p(box)
            self._h(box, "  2. KL Divergence  L_KL:", col)
            self._dim(box, "     DEFINITION: Regularises the latent space toward N(0,I).")
            self._dim(box, "     Prevents the model from 'cheating' by ignoring μ and σ.")
            self._dim(box, "     Formula: −0.5 × Σ(1 + log_ω² − μ² − exp(log_ω²))")
            self._ok(box,  f"     L_KL             = {kl:.4f}")
            self._p(box)
            self._h(box, "  Total Loss:", col)
            self._dim(box, "  L_total = L_recon + L_KL")
            self._ok(box,  f"  L_total = {recon:.4f} + {kl:.4f}  =  {total:.4f}")

        self._p(self.log_birvae)
        self._h(self.log_birvae, "  ─── Overall Architecture Comparison ───", BIRVAE_COL)
        rows = [
            ("Embedding",     "Single token",   "3-token context"),
            ("GRU direction", "Forward →",      "Bidirectional ↔"),
            ("Context scope", "Past only",      "Past + Future"),
            ("Hidden dim",    "256",            "256 (×2 effective)"),
            ("Latent dim",    "128",            "128"),
            ("GRU layers",    "3 stacked",      "3 stacked × 2 dir"),
            ("GRU cells",     "13",             "13 × 2 = 26 total"),
        ]
        self._w(self.log_birvae,
                f"  {'Feature':<18} {'passRVAE':<20} {'passBiRVAE'}", TEXT_DIM)
        self._w(self.log_birvae, "  " + "─" * 54, TEXT_DIM)
        for f, r, bi in rows:
            self._w(self.log_birvae, f"  {f:<18} {r:<20} {bi}")
        self._banner(
            "passBiRVAE has richer encoding → lower expected training loss → better password generation.")

    def _step7(self):
        d, pwd = self.step_data, self.step_data['password']
        E      = self.log_entropy

        self._h(E, "━━  ENTROPY ANALYSIS  ━━", ENTROPY_COL)
        self._gref(E, "Entropy", "Shannon Entropy")
        self._p(E)

        has_l = any(c.islower() for c in pwd)
        has_u = any(c.isupper() for c in pwd)
        has_d = any(c.isdigit() for c in pwd)
        has_s = any(not c.isalnum() for c in pwd)

        self._h(E, "  Character Set Analysis:", ENTROPY_COL)
        self._w(E, f"  Password         : '{pwd}'")
        self._w(E, f"  Length           : {len(pwd)} characters")
        self._p(E)
        for flag, label, size in [
            (has_l, "Lowercase  a-z", 26),
            (has_u, "Uppercase  A-Z", 26),
            (has_d, "Digits     0-9", 10),
            (has_s, "Symbols    !@#…", 33),
        ]:
            mark = "✓" if flag else "✗"
            col  = ACCENT_GRN if flag else TEXT_DIM
            self._w(E, f"  {mark} {label:<18} (+{size if flag else 0})", col)
        self._p(E)
        cs = d['charset']
        self._ok(E, f"  Total charset size  N = {cs}")
        self._p(E)

        bits = d['entropy_bits']
        self._h(E, "  Password Entropy  H:", ENTROPY_COL)
        self._dim(E, "  DEFINITION: H = length × log₂(charset_size)")
        self._dim(E, "  Measures how many bits an attacker must guess.")
        self._dim(E, f"  H = {len(pwd)} × log₂({cs})")
        self._dim(E, f"    = {len(pwd)} × {math.log2(cs):.4f}")
        self._ok(E,  f"    = {bits:.2f} bits")
        self._p(E)

        label, scol = d['strength'], d['strength_col']
        bar = entropy_bar(bits)
        self._h(E, "  Strength Gauge:", ENTROPY_COL)
        self._w(E, f"  [{bar}]", scol)
        self._w(E, f"  {bits:.1f} / 128 bits  →  {label}", scol)
        self._p(E)

        self._h(E, "  Entropy Thresholds:", ENTROPY_COL)
        thresholds = [
            (28,  "Very Weak",   "#FF4444"),
            (36,  "Weak",        "#FF7744"),
            (60,  "Moderate",    ACCENT_YLW),
            (128, "Strong",      ACCENT_GRN),
            (999, "Very Strong", "#00E5FF"),
        ]
        for thr, tlabel, tcol in thresholds:
            here = (
                (tlabel == "Very Weak"   and bits < 28) or
                (tlabel == "Weak"        and 28 <= bits < 36) or
                (tlabel == "Moderate"    and 36 <= bits < 60) or
                (tlabel == "Strong"      and 60 <= bits < 128) or
                (tlabel == "Very Strong" and bits >= 128)
            )
            marker = " ← YOU ARE HERE" if here else ""
            self._w(E, f"  {'<'}{thr:>3} bits  →  {tlabel}{marker}", tcol)
        self._p(E)

        sh = d['shannon_h']
        unique = len(set(pwd))
        self._h(E, "  Shannon Entropy  (per-character):", ENTROPY_COL)
        self._dim(E, "  DEFINITION: H_shannon = −Σ p(c) × log₂(p(c))")
        self._dim(E, "  Measures actual character distribution diversity.")
        self._dim(E, "  Max = log₂(unique_chars)")
        self._ok(E,  f"  Unique chars     = {unique}")
        self._ok(E,  f"  Shannon H        = {sh:.4f} bits/char")
        self._ok(E,  f"  Max possible     = {math.log2(unique):.4f} bits/char")
        self._p(E)
        self._dim(E, "Higher Shannon H → characters are more evenly distributed → harder to guess.")
        self._p(E)

        self._h(E, "  Relevance to passRVAE / passBiRVAE:", ENTROPY_COL)
        self._dim(E, "  Both algorithms learn to generate passwords that MATCH")
        self._dim(E, "  the entropy distribution of the training set.")
        self._dim(E, "  passBiRVAE, with richer encoding, better preserves the")
        self._dim(E, "  character distribution — producing higher-entropy variants.")

    def _step8(self):
        d, pwd = self.step_data, self.step_data['password']
        E      = self.log_entropy

        self._h(E, "━━  ENCRYPT / DECRYPT  (Latent Vector)  ━━", ACCENT_PRP)
        self._gref(E, "Encrypt", "Decrypt", "Latent Space")
        self._dim(E, "CONCEPT: After encoding a password to latent vector z,")
        self._dim(E, "we can encrypt z for secure storage or transmission.")
        self._dim(E, "This demo uses XOR encryption with a SHA-256 derived key.")
        self._p(E)
        self._h(E, "  Key Derivation:", ACCENT_PRP)
        self._dim(E, "  key = SHA-256( password )  →  256-bit digest")
        key_hex = hashlib.sha256(pwd.encode()).hexdigest()
        self._ok(E, f"  SHA-256 key  = {key_hex[:32]}…")
        self._p(E)

        for tag, z, enc_b64, z_dec, col in [
            ("passRVAE",   d['r_z'], d['r_enc_b64'], d['r_z_dec'], RVAE_COL),
            ("passBiRVAE", d['b_z'], d['b_enc_b64'], d['b_z_dec'], BIRVAE_COL),
        ]:
            self._h(E, f"  ── {tag} ──", col)
            self._p(E)
            self._h(E, f"  [{tag}] Original latent z:", col)
            self._ok(E, f"  {[round(x, 4) for x in z.tolist()]}")
            self._p(E)
            self._h(E, f"  [{tag}] ENCRYPTION:", col)
            self._dim(E, "  Process: z_bytes = z.astype(float32).tobytes()")
            self._dim(E, "           ciphertext = XOR( z_bytes, key )")
            self._dim(E, "           b64 = base64_encode( ciphertext )")
            self._w(E,   f"  Encrypted (base64) = {enc_b64[:48]}…")
            self._p(E)
            self._h(E, f"  [{tag}] DECRYPTION:", col)
            self._dim(E, "  Process: cipher = base64_decode( b64 )")
            self._dim(E, "           z_bytes = XOR( cipher, key )  ← XOR is its own inverse")
            self._dim(E, "           z_rec = frombuffer( z_bytes, float32 )")
            self._ok(E,  f"  Recovered z = {[round(x, 4) for x in z_dec.tolist()]}")
            self._p(E)
            match = np.allclose(z, z_dec, atol=1e-5)
            if match:
                self._ok(E, f"  ✓ Decrypted z matches original z exactly!")
            else:
                self._w(E, f"  ✗ Mismatch detected.", "#FF4444")
            self._p(E)

        self._h(E, "  Security Note:", ACCENT_PRP)
        self._dim(E, "  XOR is a simplified demonstration — real systems use AES-256-GCM.")
        self._dim(E, "  The key is derived from the master password using SHA-256,")
        self._dim(E, "  so only someone with the correct password can decrypt z.")
        self._dim(E, "  passBiRVAE produces more structured z vectors, making its")
        self._dim(E, "  latent space more efficient to encrypt and store.")

    # ══════════════════════════════════════════════════════════════════════════
    # UI Helpers
    # ══════════════════════════════════════════════════════════════════════════

    def _reset_visuals(self):
        self.log_rvae.clear()
        self.log_birvae.clear()
        self.log_entropy.clear()
        self.diff_banner.hide()
        self.step_title.setText("Select a step from the sidebar  →")
        self.step_title.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px;")
        self.step_desc_lbl.setText("")
        self.progress.setValue(0)
        for btn in self.step_buttons:
            btn.reset()
        self._update_nav()

    def _update_nav(self):
        self.btn_prev.setEnabled(self.current_step > 1)
        self.btn_next.setEnabled(
            bool(self.step_data) and self.current_step < len(STEP_DEFS))

    def _status(self, msg: str, color: str = TEXT_DIM):
        self.status_lbl.setText(msg)
        self.status_lbl.setStyleSheet(f"color:{color}; font-size:11px;")

"""
constants.py — Color palette, global stylesheet, glossary definitions, and step metadata.
"""

# ── Color Palette ──────────────────────────────────────────────────────────────
DARK_BG    = "#0D1117"
PANEL_BG   = "#161B22"
PANEL_BG2  = "#1C2128"
BORDER_COL = "#30363D"
RVAE_COL   = "#F78166"
BIRVAE_COL = "#79C0FF"
TEXT_MAIN  = "#E6EDF3"
TEXT_DIM   = "#8B949E"
ACCENT_GRN = "#56D364"
ACCENT_YLW = "#E3B341"
ACCENT_PRP = "#D2A8FF"
ENTROPY_COL = "#FF9800"

# ── Global Qt Stylesheet ───────────────────────────────────────────────────────
GLOBAL_STYLE = f"""
QMainWindow, QWidget {{
    background-color: {DARK_BG};
    color: {TEXT_MAIN};
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
}}
QToolTip {{
    background-color: #2D333B;
    color: {TEXT_MAIN};
    border: 1px solid {BIRVAE_COL};
    border-radius: 4px;
    padding: 6px;
    font-size: 11px;
}}
QScrollBar:vertical {{
    background: {PANEL_BG};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER_COL};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QTabWidget::pane {{
    border: 1px solid {BORDER_COL};
    border-radius: 6px;
    background: {PANEL_BG};
}}
QTabBar::tab {{
    background: {PANEL_BG2};
    color: {TEXT_DIM};
    border: 1px solid {BORDER_COL};
    border-bottom: none;
    padding: 6px 16px;
    border-radius: 4px 4px 0 0;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background: {PANEL_BG};
    color: {BIRVAE_COL};
    border-color: {BIRVAE_COL};
    font-weight: bold;
}}
"""

# ── Glossary ───────────────────────────────────────────────────────────────────
GLOSSARY = {
    "Tokenization": (
        "Tokenization",
        "Converts each raw character into a numeric index.\n"
        "Example: 'A' → 32, 'z' → 89.\n"
        "This lets the neural network work with numbers instead of letters."
    ),
    "Token": (
        "Token",
        "A single numeric ID representing one character.\n"
        "The vocabulary spans ASCII 33–126 (95 printable characters)."
    ),
    "Embedding": (
        "Embedding",
        "Maps each token ID to a dense vector of real numbers.\n"
        "Captures learned relationships between characters.\n"
        "passRVAE  : single-token embedding (no context).\n"
        "passBiRVAE: concat of prev + current + next embeddings."
    ),
    "GRU": (
        "GRU (Gated Recurrent Unit)",
        "A recurrent neural network cell that maintains a 'hidden state'\n"
        "as it reads a sequence step-by-step.\n"
        "Uses 'reset' and 'update' gates to decide what to remember or forget.\n"
        "Lighter than LSTM while similarly effective."
    ),
    "Bidirectional": (
        "Bidirectional GRU",
        "Runs two GRU passes: one left→right and one right→left.\n"
        "The outputs are combined, so every position sees FULL sequence context.\n"
        "passBiRVAE uses this; passRVAE only has the forward pass."
    ),
    "Hidden State": (
        "Hidden State  h",
        "The GRU's internal memory vector after processing all characters.\n"
        "It summarises the entire password into a fixed-size vector.\n"
        "This vector is then fed to the VAE encoder."
    ),
    "VAE": (
        "VAE (Variational Autoencoder)",
        "A generative model that encodes input into a probability distribution\n"
        "rather than a single point, then samples from it to decode.\n"
        "This allows generation of new, plausible passwords."
    ),
    "Latent Space": (
        "Latent Space  z",
        "A compressed, continuous representation of the password.\n"
        "Each dimension captures abstract password features.\n"
        "Sampling different z values generates different passwords."
    ),
    "μ (mu)": (
        "Mean Vector  μ",
        "The centre of the latent distribution for this password.\n"
        "Learned by the encoder network from the hidden state."
    ),
    "σ (sigma)": (
        "Std-Dev Vector  σ",
        "Controls how spread out the latent distribution is.\n"
        "Computed as σ = exp(0.5 × log_var).\n"
        "Higher σ → more randomness in generated passwords."
    ),
    "ε (epsilon)": (
        "Random Noise  ε",
        "A random sample from a standard normal distribution N(0,1).\n"
        "Used in the reparameterization trick so gradients can flow."
    ),
    "Reparameterization": (
        "Reparameterization Trick",
        "Instead of sampling z ~ N(μ, σ²) directly (not differentiable),\n"
        "we write  z = μ + σ ⊙ ε  where ε ~ N(0,I).\n"
        "This makes z differentiable with respect to μ and σ."
    ),
    "KL Divergence": (
        "KL Divergence  L_KL",
        "Measures how much the latent distribution q(z|x) deviates\n"
        "from the standard normal prior p(z) = N(0,I).\n"
        "Formula: -0.5 × Σ(1 + log_ω² − μ² − exp(log_ω²))\n"
        "Acts as a regulariser to keep the latent space well-structured."
    ),
    "Reconstruction Loss": (
        "Reconstruction Loss  L_recon",
        "Measures how well the decoder reproduces the original password.\n"
        "Lower = decoder is more accurate.\n"
        "Computed as cross-entropy between original and reconstructed chars."
    ),
    "Top-K Sampling": (
        "Top-K Sampling",
        "Instead of always picking the most-likely next character,\n"
        "we randomly sample from the K most probable candidates.\n"
        "Introduces diversity while staying plausible."
    ),
    "Entropy": (
        "Password Entropy",
        "Measures password unpredictability in bits.\n"
        "Formula: H = log2(charset_size^length) = length × log2(charset_size)\n"
        "Higher entropy → harder to brute-force.\n"
        "< 28 bits  : Very Weak\n"
        "28–35 bits : Weak\n"
        "36–59 bits : Moderate\n"
        "60–127 bits: Strong\n"
        "≥ 128 bits : Very Strong"
    ),
    "Shannon Entropy": (
        "Shannon Entropy",
        "Information-theoretic measure of randomness in a string.\n"
        "H = −Σ p(c) × log2(p(c))  for each unique character c.\n"
        "Measures actual character distribution, not just length."
    ),
    "Encrypt": (
        "Encryption (AES-256 via Fernet/XOR demo)",
        "Transforms plaintext into ciphertext using a secret key.\n"
        "In this demo we use XOR-based encryption with a SHA-256 derived key.\n"
        "Real passRVAE/BiRVAE models can encrypt latent vectors before storage."
    ),
    "Decrypt": (
        "Decryption",
        "Reverses encryption using the same key to recover original plaintext.\n"
        "Requires the exact key — without it the ciphertext is unreadable."
    ),
}

# ── Step Definitions ───────────────────────────────────────────────────────────
STEP_DEFS = [
    (1, "Tokenization",        "Convert each character to a numeric token index"),
    (2, "Embedding",           "Build character embedding vectors (context vs. single)"),
    (3, "GRU Encoding",        "Encode sequence with GRU (uni- vs. bidirectional)"),
    (4, "Latent Space (VAE)",  "Map hidden state to μ, σ², sample latent vector z"),
    (5, "Decoding",            "Decode latent z back to password characters (Top-K)"),
    (6, "Loss Computation",    "Reconstruction loss + KL divergence regularisation"),
    (7, "Entropy Analysis",    "Measure password strength and randomness in bits"),
    (8, "Encrypt / Decrypt",   "Demonstrate latent-vector encryption and recovery"),
]

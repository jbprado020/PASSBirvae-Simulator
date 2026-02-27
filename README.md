# passRVAE vs passBiRVAE — Educational Comparison

Collaborated with: Brylle Garcia (brylle18)

An interactive PyQt6 application demonstrating and comparing two password-based Variational Autoencoder (VAE) architectures:
- **passRVAE**: Unidirectional GRU encoding
- **passBiRVAE**: Bidirectional GRU encoding

This tool provides a step-by-step breakdown of tokenization, embedding, GRU encoding, VAE latent-space sampling, decoding, loss computation, entropy analysis, and encryption of latent vectors.

## Features

✨ **Interactive Step-by-Step Comparison**
- 8 detailed steps from password input to encrypted latent space
- Side-by-side visualization of UniRNN vs Bi-GRU approaches
- Real-time entropy and strength analysis
- XOR-based encryption/decryption demo with SHA-256 key derivation

🎨 **Dark-Themed UI**
- Clean, modern PyQt6 interface
- Color-coded algorithm differences
- Glossary tooltips for all technical terms
- Progress tracking with visual state indicators

📊 **Entropy & Security Analysis**
- Shannon entropy calculation
- Character-set strength estimation
- Visual entropy bars (Very Weak → Very Strong)
- NIST password strength categorization

🔐 **Encryption Demonstration**
- XOR encryption of latent vectors
- Base64 encoding for storage/transmission
- Key derivation from passwords

## Requirements

- **Python 3.8+**
- **PyQt6**
- **NumPy**

## Installation

1. Clone or download this repository:
   ```bash
   cd "PassBIRVAE (DEMO)"
   ```

2. Install dependencies:
   ```bash
   pip install PyQt6 numpy
   ```

## Running the Application

```bash
python main.py
```

The application will launch with a password input field. Enter any password and click **"▶ Start Comparison"** to walk through all 8 steps.

## Project Structure

```
PassBIRVAE (DEMO)/
├── main.py              # Application entry point
├── main_window.py       # Main UI layout and step rendering
├── simulators.py        # PassRVAESimulator & PassBiRVAESimulator classes
├── constants.py         # Colors, styles, glossary, step definitions
├── utils.py             # Entropy analysis & XOR encryption helpers
├── widgets.py           # Custom PyQt6 widgets (GlossaryLabel, StepButton, etc.)
└── README.md            # This file
```

## The 8 Steps

### Step 1: Tokenization
Converts each character in the password to a numeric index (0–94) representing ASCII characters 33–126.

**Key Difference:**
- Both algorithms tokenize identically

### Step 2: Embedding
Maps token indices to dense embedding vectors.

**Key Difference:**
- **passRVAE**: Single-token embedding (no context awareness)
- **passBiRVAE**: Three-token context embedding (`prev | current | next`)

### Step 3: GRU Encoding
Encodes the sequence of embeddings into a fixed-size hidden state using a Gated Recurrent Unit (GRU).

**Key Difference:**
- **passRVAE**: Unidirectional (left-to-right only)
- **passBiRVAE**: Bidirectional (forward + backward passes combined)

### Step 4: Latent Space (VAE)
Maps the hidden state to a latent distribution via:
- **μ (mean)**: Centre of the latent distribution
- **log_var (log-variance)**: Controls spread
- **z (sampled latent)**: Reparameterization trick for differentiability

Formula: `z = μ + σ ⊙ ε`, where `σ = exp(0.5 × log_var)` and `ε ~ N(0,1)`

### Step 5: Decoding
Decodes the latent vector back into a password string using a GRU decoder with Top-K sampling.

### Step 6: Loss Computation
Calculates:
- **Reconstruction Loss**: Hamming distance between original and decoded password
- **KL Divergence**: Regularization penalty for latent distribution deviation

Formula: `L_KL = -0.5 × Σ(1 + log_var − μ² − exp(log_var))`

### Step 7: Entropy Analysis
Analyzes password strength:
- **Entropy (bits)**: `length × log₂(charset_size)`
- **Shannon Entropy**: Character frequency-based randomness measure
- **Charset Size**: Effective character categories (lowercase, uppercase, digits, symbols)

**Strength Levels:**
- Very Weak: < 28 bits
- Weak: 28–35 bits
- Moderate: 36–59 bits
- Strong: 60–127 bits
- Very Strong: ≥ 128 bits

### Step 8: Encrypt / Decrypt
Demonstrates XOR encryption of latent vectors:
- Derive a key via SHA-256 from the password
- XOR the latent bytes with the derived key
- Encode result as Base64 for display
- Decrypt by XORing ciphertext with the same key

## Algorithm Comparison

| Feature | passRVAE | passBiRVAE |
|---------|----------|-----------|
| **Encoding** | Unidirectional GRU | Bidirectional GRU |
| **Context** | Single token per step | 3-token window (prev, curr, next) |
| **Information Flow** | Left-to-right only | Full sequence visibility |
| **Typical Use** | Generate new passwords forward | Understand full password context |
| **Computational Cost** | Lower | Higher (2× GRU passes) |
| **Performance** | Baseline | More accurate encoding |

## Code Example

```python
from simulators import PassRVAESimulator, PassBiRVAESimulator

# Create simulator instances
rvae = PassRVAESimulator(vocab_size=95, hidden_dim=8, latent_dim=4)
birvae = PassBiRVAESimulator(vocab_size=95, hidden_dim=8, latent_dim=4)

# Process a password (passRVAE)
pwd = "MyP@ssw0rd!"
tokens = rvae.tokenize(pwd)
embeddings = rvae.simple_embedding(tokens)
hidden = rvae.unidirectional_encoding(embeddings)
z, mu, log_var = rvae.vae_latent_space(hidden)
reconstructed = rvae.decode(z, len(pwd))
recon_loss, kl_loss, total_loss = rvae.compute_loss(pwd, reconstructed, mu, log_var)

# Encrypt the latent vector
from utils import encrypt_latent
ciphertext, base64_str = encrypt_latent(z, pwd)
```

## Glossary

The application includes an interactive glossary with 20+ terms:
- **Tokenization, Token**: Character-to-index conversion
- **Embedding**: Dense vector representation
- **GRU, Bidirectional**: Recurrent neural network concepts
- **VAE, Latent Space**: Generative model principles
- **μ (mu), σ (sigma), ε (epsilon)**: VAE parameters
- **Reparameterization Trick**: Differentiable sampling
- **KL Divergence, Reconstruction Loss**: VAE objective components
- **Entropy, Shannon Entropy**: Password strength measures
- **Encryption, Decryption**: XOR-based security demo

Hover over the **❓** icons in any step to view full definitions.

## Color Scheme

| Role | Hex | Name |
|------|-----|------|
| Background | `#0D1117` | Dark BG |
| Panels | `#161B22` | Panel BG |
| Borders | `#30363D` | Border |
| Text (Main) | `#E6EDF3` | White |
| Text (Dim) | `#8B949E` | Gray |
| passRVAE | `#F78166` | Orange |
| passBiRVAE | `#79C0FF` | Blue |
| Success | `#56D364` | Green |
| Warning | `#E3B341` | Yellow |
| Special | `#D2A8FF` | Purple |

## Notes

- This is a **demo/educational implementation** with simplified neural network weights.
- The simulators use random weights for demonstration purposes; they do not train on real data.
- All loss computations and latent-space operations are simplified demonstrations of the theoretical algorithms.
- For production use, integrate with a real PyTorch/TensorFlow-trained model.

## License

This educational demonstration is provided as-is for learning purposes.

## Citation

If you use this comparison tool in research or teaching, please cite the original passRVAE and passBiRVAE papers.

---

**Questions?** Check the built-in glossary (❓ icons) or review the docstrings in each module.


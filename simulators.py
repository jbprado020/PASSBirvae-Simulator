"""
simulators.py — PassRVAESimulator and PassBiRVAESimulator model classes.

Each class provides a simplified (demo-weight) implementation of the
tokenization, embedding, GRU encoding, VAE latent-space sampling,
decoding, and loss-computation steps described in the paper.
"""

import random
import numpy as np


class PassRVAESimulator:
    """Unidirectional GRU + VAE password simulator (passRVAE)."""

    def __init__(self, vocab_size=95, hidden_dim=8, latent_dim=4):
        self.vocab_size = vocab_size
        self.hidden_dim = hidden_dim
        self.latent_dim = latent_dim
        self.chars       = [chr(i) for i in range(33, 128)]
        self.char_to_idx = {c: i for i, c in enumerate(self.chars)}
        self.idx_to_char = {i: c for i, c in enumerate(self.chars)}

    # ── Pipeline steps ────────────────────────────────────────────────────────

    def tokenize(self, password):
        """Convert each character to its vocabulary index."""
        return [self.char_to_idx.get(c, 0) for c in password]

    def simple_embedding(self, tokens):
        """Single-token embedding — no context awareness."""
        return [{'current': t} for t in tokens]

    def unidirectional_encoding(self, embeddings):
        """Forward-only GRU pass; returns the final hidden state."""
        h = np.zeros(self.hidden_dim)
        for _ in embeddings:
            h = np.random.randn(self.hidden_dim) * 0.1 + h * 0.9
        return h

    def vae_latent_space(self, hidden_state):
        """Encode hidden state into (z, mu, log_var) via reparameterization."""
        mu      = np.random.randn(self.latent_dim)
        log_var = np.random.randn(self.latent_dim) * 0.5
        epsilon = np.random.randn(self.latent_dim)
        sigma   = np.exp(0.5 * log_var)
        z       = mu + sigma * epsilon
        return z, mu, log_var

    def decode(self, latent_vector, original_length):
        """Decode latent vector z into a password string (demo weights)."""
        h_dec   = np.random.randn(self.hidden_dim) * 0.1
        decoded = []
        for _ in range(original_length):
            h_dec = np.random.randn(self.hidden_dim) * 0.1 + h_dec * 0.9
            idx   = random.randint(0, min(20, self.vocab_size - 1))
            decoded.append(self.idx_to_char.get(idx, '?'))
        return ''.join(decoded)

    def compute_loss(self, original, reconstructed, mu, log_var):
        """Return (recon_loss, kl_loss, total_loss)."""
        recon = sum(1 for a, b in zip(original, reconstructed) if a != b)
        kl    = -0.5 * np.sum(1 + log_var - mu**2 - np.exp(log_var))
        return recon, kl, recon + kl


class PassBiRVAESimulator:
    """Bidirectional GRU + VAE password simulator (passBiRVAE)."""

    def __init__(self, vocab_size=95, hidden_dim=8, latent_dim=4):
        self.vocab_size = vocab_size
        self.hidden_dim = hidden_dim
        self.latent_dim = latent_dim
        self.chars       = [chr(i) for i in range(33, 128)]
        self.char_to_idx = {c: i for i, c in enumerate(self.chars)}
        self.idx_to_char = {i: c for i, c in enumerate(self.chars)}

    # ── Pipeline steps ────────────────────────────────────────────────────────

    def tokenize(self, password):
        """Convert each character to its vocabulary index."""
        return [self.char_to_idx.get(c, 0) for c in password]

    def contextual_embedding(self, tokens):
        """Three-token context embedding: prev | current | next."""
        embs = []
        for i, t in enumerate(tokens):
            prev = tokens[i - 1] if i > 0 else 0
            nxt  = tokens[i + 1] if i < len(tokens) - 1 else 0
            embs.append({'prev': prev, 'current': t, 'next': nxt})
        return embs

    def bidirectional_encoding(self, embeddings):
        """Forward + backward GRU passes; returns element-wise sum of final states."""
        h_fwd = np.zeros(self.hidden_dim)
        fwd   = []
        for _ in embeddings:
            h_fwd = np.random.randn(self.hidden_dim) * 0.1 + h_fwd * 0.9
            fwd.append(h_fwd.copy())

        h_bwd = np.zeros(self.hidden_dim)
        bwd   = []
        for _ in range(len(embeddings) - 1, -1, -1):
            h_bwd = np.random.randn(self.hidden_dim) * 0.1 + h_bwd * 0.9
            bwd.insert(0, h_bwd.copy())

        combined = [f + b for f, b in zip(fwd, bwd)]
        return combined[-1]

    def vae_latent_space(self, hidden_state):
        """Encode hidden state into (z, mu, log_var) via reparameterization."""
        mu      = np.random.randn(self.latent_dim)
        log_var = np.random.randn(self.latent_dim) * 0.5
        epsilon = np.random.randn(self.latent_dim)
        sigma   = np.exp(0.5 * log_var)
        z       = mu + sigma * epsilon
        return z, mu, log_var

    def decode(self, latent_vector, original_length):
        """Decode latent vector z into a password string (demo weights)."""
        h_dec   = np.random.randn(self.hidden_dim) * 0.1
        decoded = []
        for _ in range(original_length):
            h_dec = np.random.randn(self.hidden_dim) * 0.1 + h_dec * 0.9
            idx   = random.randint(0, min(20, self.vocab_size - 1))
            decoded.append(self.idx_to_char.get(idx, '?'))
        return ''.join(decoded)

    def compute_loss(self, original, reconstructed, mu, log_var):
        """Return (recon_loss, kl_loss, total_loss)."""
        recon = sum(1 for a, b in zip(original, reconstructed) if a != b)
        kl    = -0.5 * np.sum(1 + log_var - mu**2 - np.exp(log_var))
        return recon, kl, recon + kl

"""
Base classes for tokenizers
"""

from typing import Optional, Union, List, Dict
import unicodedata

class Tokenizer:
    """Base class for tokenizers"""
    
    def __init__(self):
        self.merges = {}
        self.pattern = ""
        self.special_tokens = {}
        self.vocab = self._build_vocab()
    
    def train(self, text, vocab_size, verbose=False):
        raise NotImplementedError
    
    def encode(self, text):
        raise NotImplementedError
    
    def decode(self, ids):
        raise NotImplementedError
    
    def _build_vocab(self):
        vocab = {}
        for idx, byte in enumerate(range(256)):
            vocab[chr(byte)] = idx
        for (p0, p1), idx in self.merges.items():
            vocab[p0 + p1] = idx
        for special, idx in self.special_tokens.items():
            vocab[special] = idx
        return vocab
    
    def save(self, file_prefix):
        model_file = file_prefix + ".model"
        with open(model_file, 'w') as f:
            f.write(f"{self.pattern}\n")
            f.write(f"{len(self.special_tokens)}\n")
            for special, idx in self.special_tokens.items():
                f.write(f"{special} {idx}\n")
            for (p0, p1), idx in self.merges.items():
                f.write(f"{p0} {p1} {idx}\n")
    
    def load(self, model_file):
        with open(model_file, 'r') as f:
            self.pattern = f.readline().strip()
            num_special = int(f.readline().strip())
            for _ in range(num_special):
                special, idx = f.readline().strip().split()
                self.special_tokens[special] = int(idx)
            self.merges = {}
            for line in f:
                p0, p1, idx = line.strip().split()
                self.merges[(p0, p1)] = int(idx)
        self.vocab = self._build_vocab()
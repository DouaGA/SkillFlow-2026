"""
Regex-based tokenizer
"""

import regex as re
from .base import Tokenizer

class RegexTokenizer(Tokenizer):
    """Regex-based tokenizer"""
    
    def __init__(self, pattern=None):
        super().__init__()
        self.pattern = pattern or r"""'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""
    
    def train(self, text, vocab_size, verbose=False):
        assert vocab_size >= 256
        num_merges = vocab_size - 256
        
        text_chunks = re.findall(self.pattern, text)
        ids = [list(chunk.encode("utf-8")) for chunk in text_chunks]
        
        merges = {}
        vocab = {idx: bytes([idx]) for idx in range(256)}
        
        for i in range(num_merges):
            stats = {}
            for chunk_ids in ids:
                for pair in zip(chunk_ids, chunk_ids[1:]):
                    stats[pair] = stats.get(pair, 0) + 1
            
            if not stats:
                break
                
            pair = max(stats, key=stats.get)
            idx = 256 + i
            ids = self._merge(ids, pair, idx)
            merges[pair] = idx
            vocab[idx] = vocab[pair[0]] + vocab[pair[1]]
            
            if verbose:
                print(f"merge {i+1}/{num_merges}: {pair} -> {idx} ({vocab[idx]})")
        
        self.merges = merges
        self.vocab = vocab
    
    def _merge(self, ids, pair, idx):
        new_ids = []
        for chunk_ids in ids:
            new_chunk = []
            i = 0
            while i < len(chunk_ids):
                if i < len(chunk_ids) - 1 and (chunk_ids[i], chunk_ids[i+1]) == pair:
                    new_chunk.append(idx)
                    i += 2
                else:
                    new_chunk.append(chunk_ids[i])
                    i += 1
            new_ids.append(new_chunk)
        return new_ids
    
    def encode(self, text, allowed_special="none"):
        if allowed_special == "all":
            special = self.special_tokens
        elif allowed_special == "none":
            special = {}
        else:
            special = allowed_special
            
        text_chunks = re.findall(self.pattern, text)
        ids = []
        for chunk in text_chunks:
            if chunk in special:
                ids.append(special[chunk])
            else:
                chunk_bytes = chunk.encode("utf-8")
                chunk_ids = list(chunk_bytes)
                while len(chunk_ids) >= 2:
                    stats = {}
                    for pair in zip(chunk_ids, chunk_ids[1:]):
                        stats[pair] = stats.get(pair, 0) + 1
                    if not stats:
                        break
                    pair = min(stats, key=lambda p: self.merges.get(p, float('inf')))
                    if pair not in self.merges:
                        break
                    idx = self.merges[pair]
                    chunk_ids = self._merge([chunk_ids], pair, idx)[0]
                ids.extend(chunk_ids)
        return ids
    
    def decode(self, ids):
        text_bytes = []
        for idx in ids:
            if idx in self.vocab:
                text_bytes.append(self.vocab[idx])
            elif idx in self.special_tokens.values():
                for token, token_id in self.special_tokens.items():
                    if token_id == idx:
                        text_bytes.append(token.encode("utf-8"))
                        break
            else:
                text_bytes.append(f"[UNK{idx}]".encode("utf-8"))
        return b"".join(text_bytes).decode("utf-8", errors="replace")
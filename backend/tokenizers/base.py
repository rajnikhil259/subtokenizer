"""
Base Tokenizer Class
Abstract base class for all tokenizers with common interface
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Optional
import time
import pickle


class BaseTokenizer(ABC):
    """
    Abstract base class for all tokenizers.
    
    Every tokenizer must implement:
    - fit(): Learn vocabulary from text
    - encode(): Convert text to token IDs
    - decode(): Convert token IDs back to text
    """
    
    def __init__(self, vocab_size: int = 256, special_tokens: Optional[List[str]] = None):
        """
        Initialize tokenizer.
        
        Args:
            vocab_size: Target vocabulary size
            special_tokens: List of special tokens (e.g., [UNK], [PAD], [CLS])
        """
        self.vocab_size = vocab_size
        self.special_tokens = special_tokens or []
        self.vocab = {}  # token -> id
        self.id2token = {}  # id -> token
        self.is_fitted = False
        
    @abstractmethod
    def fit(self, text: str) -> None:
        """Learn tokenizer from text."""
        pass
    
    @abstractmethod
    def encode(self, text: str) -> List[int]:
        """Encode text to token IDs."""
        pass
    
    @abstractmethod
    def decode(self, ids: List[int]) -> str:
        """Decode token IDs to text."""
        pass
    
    def encode_with_tokens(self, text: str) -> Tuple[List[int], List[str]]:
        """Encode text and return both IDs and token strings."""
        ids = self.encode(text)
        tokens = [self.id2token.get(id, '[UNK]') for id in ids]
        return ids, tokens
    
    def save(self, filepath: str) -> None:
        """Save tokenizer to disk."""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'vocab': self.vocab,
                'id2token': self.id2token,
                'vocab_size': self.vocab_size,
                'special_tokens': self.special_tokens
            }, f)
    
    def load(self, filepath: str) -> None:
        """Load tokenizer from disk."""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.vocab = data['vocab']
            self.id2token = data['id2token']
            self.vocab_size = data['vocab_size']
            self.special_tokens = data['special_tokens']
            self.is_fitted = True
    
    def get_vocab(self) -> Dict[str, int]:
        """Return vocabulary."""
        return self.vocab.copy()
    
    def get_vocab_size(self) -> int:
        """Return actual vocabulary size."""
        return len(self.vocab)
    
    def benchmark_tokenization(self, text: str, iterations: int = 1000) -> Dict:
        """
        Benchmark tokenization speed and memory.
        
        Returns:
            Dict with metrics: {
                'avg_latency_ms': float,
                'throughput_tokens_per_sec': float,
                'avg_tokens_per_word': float,
                'compression_ratio': float
            }
        """
        if not self.is_fitted:
            raise ValueError("Tokenizer must be fitted first")
        
        # Warm-up
        for _ in range(10):
            self.encode(text)
        
        # Benchmark encoding speed
        start = time.time()
        for _ in range(iterations):
            tokens = self.encode(text)
        elapsed = time.time() - start
        
        tokens = self.encode(text)
        words = text.split()
        
        return {
            'avg_latency_ms': (elapsed / iterations) * 1000,
            'throughput_tokens_per_sec': len(tokens) * iterations / elapsed,
            'avg_tokens_per_word': len(tokens) / max(len(words), 1),
            'compression_ratio': len(text.encode('utf-8')) / (len(tokens) * 2),  # ~2 bytes per token ID
        }

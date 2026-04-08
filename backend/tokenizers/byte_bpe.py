"""
Byte-Level BPE Tokenizer
Operates on UTF-8 bytes instead of characters
More robust to noise and unicode-agnostic
"""

from collections import Counter, defaultdict
from typing import List, Dict, Tuple, Optional
from .base import BaseTokenizer


class ByteLevelBPETokenizer(BaseTokenizer):
    """
    Byte-Level Byte Pair Encoding Tokenizer
    
    Works with UTF-8 bytes instead of characters.
    More robust to noise and handles any Unicode seamlessly.
    
    Example:
        >>> tokenizer = ByteLevelBPETokenizer(vocab_size=1000)
        >>> tokenizer.fit("Hello world! Café ❤️")
        >>> tokens = tokenizer.encode("hello")
    """
    
    def __init__(self, vocab_size: int = 1000, special_tokens: Optional[List[str]] = None):
        super().__init__(vocab_size, special_tokens)
        self.merges = []
        self.merge_rank = {}
        self.byte_encoder = self._build_byte_encoder()
    
    def _build_byte_encoder(self) -> Dict[int, str]:
        """Build byte -> token mapping."""
        encoder = {}
        for i in range(256):
            encoder[i] = chr(i)
        return encoder
    
    def _encode_to_bytes(self, text: str) -> List[str]:
        """
        Convert text to byte representations.
        
        Example:
            "café" → ['c', 'a', 'f', 'é']  (but as byte representations)
        """
        bytes_list = text.encode('utf-8')
        return [self.byte_encoder[b] for b in bytes_list]
    
    def fit(self, text: str) -> None:
        """
        Train byte-level BPE tokenizer.
        
        Args:
            text: Training corpus
        """
        # Convert text to bytes
        bytes_data = text.encode('utf-8')
        
        # Initialize with individual bytes
        # Represent each byte as a character
        word_tokens = []
        for byte_val in bytes_data:
            word_tokens.append(self.byte_encoder[byte_val])
        
        # Count initial byte frequencies
        word_freqs = Counter([tuple(word_tokens)])
        
        # Iteratively merge most frequent pairs
        num_merges = self.vocab_size - 256  # We start with 256 byte tokens
        
        for i in range(num_merges):
            # Count all adjacent pairs
            pair_freqs = self._count_pairs(word_tokens)
            
            if not pair_freqs:
                print(f"No more pairs to merge at iteration {i}")
                break
            
            # Find most frequent pair
            most_frequent_pair = max(pair_freqs, key=pair_freqs.get)
            
            # Merge in word tokenization
            word_tokens = self._merge_pair_in_sequence(word_tokens, most_frequent_pair)
            
            # Record merge
            self.merges.append(most_frequent_pair)
            self.merge_rank[most_frequent_pair] = i
            
            if (i + 1) % 1000 == 0:
                print(f"  Merge {i + 1}/{num_merges}")
        
        # Build vocabulary
        self._build_vocab_from_tokens(word_tokens)
        self.is_fitted = True
        print(f"✓ Byte-level BPE training complete. Vocab size: {len(self.vocab)}")
    
    def _count_pairs(self, word_tokens: str) -> Dict[Tuple[str, str], int]:
        """Count frequency of adjacent byte pairs in token sequence."""
        pair_freqs = Counter()
        for i in range(len(word_tokens) - 1):
            pair = (word_tokens[i], word_tokens[i + 1])
            pair_freqs[pair] += 1
        return pair_freqs
    
    def _merge_pair_in_sequence(self, tokens: str, pair: Tuple[str, str]) -> str:
        """Merge a specific pair throughout the token sequence."""
        new_tokens = []
        merged_str = ''.join(pair)
        
        i = 0
        while i < len(tokens):
            if i < len(tokens) - 1 and (tokens[i], tokens[i + 1]) == pair:
                new_tokens.append(merged_str)
                i += 2
            else:
                new_tokens.append(tokens[i])
                i += 1
        
        return new_tokens
    
    def _build_vocab_from_tokens(self, tokens: List[str]) -> None:
        """Build vocabulary from final token set."""
        vocab = set(tokens)
        
        token_id = 0
        for i in range(256):
            token = self.byte_encoder[i]
            self.vocab[token] = token_id
            self.id2token[token_id] = token
            token_id += 1
        
        for token in sorted(vocab):
            if token not in self.vocab:
                self.vocab[token] = token_id
                self.id2token[token_id] = token
                token_id += 1
    
    def encode(self, text: str) -> List[int]:
        """
        Encode text to token IDs.
        
        Args:
            text: Input text (any Unicode)
            
        Returns:
            List of token IDs
        """
        if not self.is_fitted:
            raise ValueError("Tokenizer must be fitted first")
        
        # Encode text to UTF-8 bytes
        bytes_list = list(text.encode('utf-8'))
        tokens = [self.byte_encoder[b] for b in bytes_list]
        
        # Apply learned merges
        for pair in self.merges:
            new_tokens = []
            i = 0
            while i < len(tokens):
                if i < len(tokens) - 1 and (tokens[i], tokens[i + 1]) == pair:
                    new_tokens.append(''.join(pair))
                    i += 2
                else:
                    new_tokens.append(tokens[i])
                    i += 1
            tokens = new_tokens
        
        # Convert to IDs
        token_ids = []
        for token in tokens:
            if token in self.vocab:
                token_ids.append(self.vocab[token])
            else:
                # Fallback to individual bytes (should rarely happen)
                for byte_char in token:
                    token_ids.append(self.vocab.get(byte_char, 0))
        
        return token_ids
    
    def decode(self, ids: List[int]) -> str:
        """
        Decode token IDs back to text.
        
        Args:
            ids: List of token IDs
            
        Returns:
            Decoded text
        """
        tokens = [self.id2token.get(id, '') for id in ids]
        combined = ''.join(tokens)
        
        # Decode from byte representation
        try:
            bytes_list = combined.encode('latin1')  # Treat as latin1 bytes
            return bytes_list.decode('utf-8')
        except:
            return combined
    
    def get_byte_distribution(self) -> Dict[int, int]:
        """Get distribution of bytes in vocabulary."""
        distribution = defaultdict(int)
        for token in self.vocab.keys():
            for char in token:
                byte_val = ord(char)
                distribution[byte_val] += 1
        return dict(distribution)

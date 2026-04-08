"""
Byte Pair Encoding (BPE) Tokenizer
Implements the BPE algorithm from scratch
"""

from collections import Counter, defaultdict
from typing import List, Dict, Tuple, Optional, Set
import regex as re
from .base import BaseTokenizer


class BPETokenizer(BaseTokenizer):
    """
    Byte Pair Encoding Tokenizer
    
    Algorithm:
    1. Start with character-level tokens
    2. Iteratively merge the most frequent pair
    3. Repeat until vocab size is reached
    
    Example:
        >>> tokenizer = BPETokenizer(vocab_size=1000)
        >>> tokenizer.fit("Hello world! This is great.")
        >>> tokens = tokenizer.encode("hello")
        >>> text = tokenizer.decode(tokens)
    """
    
    def __init__(self, vocab_size: int = 1000, special_tokens: Optional[List[str]] = None):
        super().__init__(vocab_size, special_tokens)
        self.merges = []  # List of (token1, token2) tuples in merge order
        self.merge_rank = {}  # Maps (token1, token2) to merge iteration
        
    def fit(self, text: str) -> None:
        """
        Train BPE tokenizer on text.
        
        Args:
            text: Input text corpus
        """
        # Step 1: Initialize with characters + special tokens
        # Add word boundary marker
        vocab = set()
        for char in text:
            vocab.add(char)
        
        # Convert text to initial tokens (characters)
        # Add </w> to mark word boundaries
        words = text.split()
        word_tokens = []
        for word in words:
            word_tokens.append(tuple(word + '</w>'))  # (c1, c2, c3, </w>)
        
        # Count word frequencies
        word_freqs = Counter(word_tokens)
        
        # Step 2: Iteratively merge most frequent pairs
        num_merges = self.vocab_size - len(vocab)  # How many merges to do
        
        for i in range(num_merges):
            # Count all adjacent pairs in current word tokenization
            pair_freqs = self._count_pairs(word_freqs)
            
            if not pair_freqs:
                print(f"No more pairs to merge at iteration {i}")
                break
            
            # Find most frequent pair
            most_frequent_pair = max(pair_freqs, key=pair_freqs.get)
            
            # Merge: Update word tokenization
            word_tokens = self._merge_pair(word_tokens, word_freqs, most_frequent_pair)
            
            # Record merge
            self.merges.append(most_frequent_pair)
            self.merge_rank[most_frequent_pair] = i
            
            if (i + 1) % 1000 == 0:
                print(f"  Merge {i + 1}/{num_merges}: {most_frequent_pair}")
        
        # Step 3: Build final vocabulary
        self._build_vocab(word_tokens)
        self.is_fitted = True
        print(f"✓ BPE training complete. Vocab size: {len(self.vocab)}")
    
    def _count_pairs(self, word_freqs: Dict) -> Dict[Tuple[str, str], int]:
        """
        Count frequency of all adjacent token pairs.
        
        Example:
            word_freqs = {('h','e','l','l','o','</w>'): 5}
            → counts ('h','e'): 5, ('e','l'): 5, etc.
        """
        pair_freqs = Counter()
        for word, freq in word_freqs.items():
            for i in range(len(word) - 1):
                pair = (word[i], word[i + 1])
                pair_freqs[pair] += freq
        return pair_freqs
    
    def _merge_pair(self, 
                    word_tokens: List[Tuple], 
                    word_freqs: Dict,
                    pair: Tuple[str, str]) -> List[Tuple]:
        """
        Merge a pair in all word tokenizations.
        
        Example:
            Merge ('a', 'b') in ('a','b','c','d')
            → ('ab', 'c', 'd')
        """
        new_word_freqs = {}
        merged_pair_str = ''.join(pair)
        
        for word, freq in word_freqs.items():
            # Replace all occurrences of pair in word
            new_word = []
            i = 0
            while i < len(word):
                if i < len(word) - 1 and (word[i], word[i + 1]) == pair:
                    new_word.append(merged_pair_str)
                    i += 2
                else:
                    new_word.append(word[i])
                    i += 1
            
            new_word = tuple(new_word)
            new_word_freqs[new_word] = freq
        
        return new_word_freqs
    
    def _build_vocab(self, word_tokens: List[Tuple]) -> None:
        """Build vocabulary from final word tokenizations."""
        vocab = set()
        
        # Add special tokens
        for i, token in enumerate(self.special_tokens):
            self.vocab[token] = i
            self.id2token[i] = token
        
        # Add learned tokens
        token_id = len(self.special_tokens)
        for word in word_tokens:
            for token in word:
                if token not in self.vocab:
                    self.vocab[token] = token_id
                    self.id2token[token_id] = token
                    token_id += 1
    
    def encode(self, text: str) -> List[int]:
        """
        Encode text to token IDs.
        
        Args:
            text: Input text
            
        Returns:
            List of token IDs
            
        Example:
            >>> tokenizer.encode("hello world")
            [45, 23, 67, ...]
        """
        if not self.is_fitted:
            raise ValueError("Tokenizer must be fitted first")
        
        # Split into words and add boundary marker
        words = text.split()
        tokens = []
        
        for word in words:
            word_tokens = list(word + '</w>')
            
            # Apply learned merges in order
            for pair in self.merges:
                new_tokens = []
                i = 0
                while i < len(word_tokens):
                    if i < len(word_tokens) - 1 and \
                       (word_tokens[i], word_tokens[i + 1]) == pair:
                        new_tokens.append(''.join(pair))
                        i += 2
                    else:
                        new_tokens.append(word_tokens[i])
                        i += 1
                word_tokens = new_tokens
            
            # Convert to IDs
            for token in word_tokens:
                token_id = self.vocab.get(token, self.vocab.get('[UNK]', 0))
                tokens.append(token_id)
        
        return tokens
    
    def decode(self, ids: List[int]) -> str:
        """
        Decode token IDs back to text.
        
        Args:
            ids: List of token IDs
            
        Returns:
            Decoded text
        """
        tokens = [self.id2token.get(id, '[UNK]') for id in ids]
        
        # Remove word boundary markers and join
        text = ''.join(tokens)
        text = text.replace('</w>', ' ').strip()
        
        return text
    
    def analyze_merges(self, top_k: int = 20) -> List[Dict]:
        """
        Analyze top merges - useful for understanding what BPE learned.
        
        Returns:
            List of top merges with their rank and tokens
        """
        results = []
        for i, pair in enumerate(self.merges[:top_k]):
            results.append({
                'rank': i,
                'pair': pair,
                'merged_token': ''.join(pair)
            })
        return results

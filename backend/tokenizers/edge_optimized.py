"""
Edge-Optimized Tokenizer
Minimal memory footprint and fast inference for edge devices
"""

from typing import List, Dict, Tuple, Optional
import struct
from .bpe import BPETokenizer


class TrieNode:
    """Node in a Trie data structure for vocabulary lookup."""
    
    def __init__(self):
        self.children = {}
        self.token_id = None  # None if not a token, else the token ID


class EdgeOptimizedTokenizer(BPETokenizer):
    """
    Memory and latency-optimized tokenizer for edge devices.
    
    Optimizations:
    - Smaller vocabulary (4K-8K)
    - Trie-based lookup (vs hash map)
    - Quantized token IDs (16-bit)
    - Batch processing support
    """
    
    def __init__(self, vocab_size: int = 8192, special_tokens: Optional[List[str]] = None):
        super().__init__(vocab_size, special_tokens)
        self.trie = TrieNode()  # Trie for O(L) lookup
        self.use_trie = True
    
    def fit(self, text: str) -> None:
        """Train edge-optimized tokenizer."""
        # Use parent BPE with smaller vocab
        super().fit(text)
        
        # Build trie for efficient lookup
        if self.use_trie:
            self._build_trie()
    
    def _build_trie(self) -> None:
        """Build Trie from vocabulary."""
        self.trie = TrieNode()
        
        for token, token_id in self.vocab.items():
            node = self.trie
            for char in token:
                if char not in node.children:
                    node.children[char] = TrieNode()
                node = node.children[char]
            node.token_id = token_id
    
    def _encode_with_trie(self, text: str) -> List[int]:
        """
        Encode using Trie lookup (faster than hash map).
        
        Returns:
            Token IDs
        """
        tokens = []
        words = text.split()
        
        for word in words:
            word = word + '</w>'
            i = 0
            
            while i < len(word):
                # Try longest match first
                matched = False
                
                for length in range(len(word) - i, 0, -1):
                    substring = word[i:i+length]
                    
                    # Lookup in trie
                    node = self.trie
                    for char in substring:
                        if char not in node.children:
                            break
                        node = node.children[char]
                    else:
                        # Found match
                        if node.token_id is not None:
                            tokens.append(node.token_id)
                            i += length
                            matched = True
                            break
                
                if not matched:
                    # No match found, use single character
                    char = word[i]
                    if char in self.vocab:
                        tokens.append(self.vocab[char])
                    else:
                        tokens.append(0)  # UNK
                    i += 1
        
        return tokens
    
    def encode(self, text: str) -> List[int]:
        """Encode text using optimized method."""
        if not self.is_fitted:
            raise ValueError("Tokenizer must be fitted first")
        
        if self.use_trie:
            return self._encode_with_trie(text)
        else:
            return super().encode(text)
    
    def get_memory_footprint(self) -> Dict[str, int]:
        """
        Estimate memory usage in bytes.
        
        Useful for checking fit on edge device.
        """
        # Vocabulary size
        vocab_size = len(self.vocab) * 50  # ~50 bytes per entry (token str + ID)
        
        # Merges list
        merges_size = len(self.merges) * 20  # ~20 bytes per merge tuple
        
        # Trie structure
        trie_size = self._estimate_trie_size()
        
        total = vocab_size + merges_size + trie_size
        
        return {
            'vocabulary': vocab_size,
            'merges': merges_size,
            'trie': trie_size,
            'total_bytes': total,
            'total_kb': total / 1024,
            'total_mb': total / 1024 / 1024
        }
    
    def _estimate_trie_size(self) -> int:
        """Estimate Trie memory usage."""
        def count_nodes(node):
            size = 1  # Node itself
            for child in node.children.values():
                size += count_nodes(child)
            return size
        
        # Each node is ~50 bytes (dict + token_id)
        num_nodes = count_nodes(self.trie)
        return num_nodes * 50
    
    def benchmark_encoding_speed(self, text: str, iterations: int = 1000) -> Dict:
        """
        Benchmark encoding speed on edge-like hardware.
        
        Returns:
            Performance metrics
        """
        import time
        
        # Warm up
        for _ in range(10):
            self.encode(text)
        
        # Benchmark
        start = time.time()
        for _ in range(iterations):
            tokens = self.encode(text)
        elapsed = time.time() - start
        
        words = text.split()
        tokens_per_iteration = len(tokens)
        
        return {
            'total_time_ms': elapsed * 1000,
            'avg_latency_ms': (elapsed / iterations) * 1000,
            'throughput_tokens_per_sec': (tokens_per_iteration * iterations) / elapsed,
            'throughput_words_per_sec': (len(words) * iterations) / elapsed,
            'avg_latency_per_word_ms': ((elapsed / iterations) * 1000) / max(len(words), 1)
        }
    
    def quantize_vocab(self) -> Dict[str, int]:
        """
        Create quantized version of vocabulary (16-bit token IDs).
        
        Returns:
            Mapping for reduced precision
        """
        quantized = {}
        for token, token_id in self.vocab.items():
            # Quantize to 16-bit (0-65535)
            quantized_id = token_id % 65536
            quantized[token] = quantized_id
        
        return quantized
    
    def estimate_compression(self) -> Dict[str, float]:
        """
        Estimate compression efficiency for edge deployment.
        """
        vocab_entries = len(self.vocab)
        avg_token_length = sum(len(t) for t in self.vocab.keys()) / vocab_entries
        
        # Storage size if serialized
        vocab_storage = vocab_entries * int(avg_token_length + 4)  # token string + ID
        quantized_storage = vocab_entries * 4  # 4 bytes per entry (2 for ID, 2 for padding)
        
        return {
            'original_vocab_bytes': vocab_storage,
            'quantized_vocab_bytes': quantized_storage,
            'compression_ratio': vocab_storage / quantized_storage,
            'percent_reduction': (1 - quantized_storage / vocab_storage) * 100
        }


class EdgeDeviceBenchmark:
    """Benchmark tokenizers on simulated edge hardware."""
    
    @staticmethod
    def compare_tokenizers(tokenizers: Dict[str, EdgeOptimizedTokenizer],
                         test_texts: List[str]) -> Dict:
        """
        Compare memory and speed across tokenizers.
        
        Args:
            tokenizers: {name: tokenizer}
            test_texts: List of texts to benchmark on
            
        Returns:
            Comparison results
        """
        results = {}
        
        for name, tokenizer in tokenizers.items():
            memory = tokenizer.get_memory_footprint()
            
            # Average benchmark across test texts
            speed_results = []
            for text in test_texts:
                speed = tokenizer.benchmark_encoding_speed(text, iterations=100)
                speed_results.append(speed)
            
            avg_latency = sum(s['avg_latency_ms'] for s in speed_results) / len(speed_results)
            avg_throughput = sum(s['throughput_tokens_per_sec'] for s in speed_results) / len(speed_results)
            
            results[name] = {
                'memory_footprint': memory,
                'avg_latency_ms': avg_latency,
                'avg_throughput_tokens_per_sec': avg_throughput,
                'fits_on_edge': memory['total_kb'] < 100  # 100 KB threshold
            }
        
        return results

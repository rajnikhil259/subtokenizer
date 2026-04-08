"""
Tokenizer Evaluation Metrics
Evaluates compression, efficiency, robustness, and fairness
"""

from typing import List, Dict, Tuple, Optional
from collections import Counter
import time


class EfficiencyMetrics:
    """
    Compute efficiency metrics for tokenizers.
    
    Metrics:
    - Compression Ratio: Original bytes / Tokenized bytes
    - Avg Tokens per Word: How many tokens per word
    - OOV Rate: Percentage of unknown tokens
    - Tokenization Speed: Tokens per second
    - Memory Usage: Vocabulary footprint
    """
    
    @staticmethod
    def compression_ratio(text: str, tokens: List[int]) -> float:
        """
        Compression ratio = Original bytes / Token bytes
        
        Higher is better (more compression)
        
        Args:
            text: Original text
            tokens: Encoded tokens
            
        Returns:
            float: Compression ratio
            
        Example:
            >>> text = "hello world"
            >>> tokens = [1, 2, 3, 4, 5]
            >>> ratio = compression_ratio(text, tokens)
            >>> # ~11 bytes / 10 bytes = 1.1x compression
        """
        original_bytes = len(text.encode('utf-8'))
        token_bytes = len(tokens) * 2  # Assume 2 bytes per token ID
        
        if token_bytes == 0:
            return 1.0
        
        return original_bytes / token_bytes
    
    @staticmethod
    def avg_tokens_per_word(text: str, tokens: List[int]) -> float:
        """
        Average number of tokens per word.
        
        Lower is better (fewer, larger tokens)
        
        Args:
            text: Original text
            tokens: Encoded tokens
            
        Returns:
            float: Avg tokens per word
            
        Example:
            >>> text = "hello world"  # 2 words
            >>> tokens = [1, 2, 3, 4, 5]  # 5 tokens
            >>> ratio = avg_tokens_per_word(text, tokens)
            >>> # 5 / 2 = 2.5 tokens/word
        """
        words = len(text.split())
        num_tokens = len(tokens)
        
        if words == 0:
            return 0.0
        
        return num_tokens / words
    
    @staticmethod
    def oov_rate(tokens: List[int], unk_token_id: int = 0) -> float:
        """
        Out-of-Vocabulary (OOV) rate.
        
        Percentage of tokens that are UNK.
        
        Lower is better (0% is ideal)
        
        Args:
            tokens: List of token IDs
            unk_token_id: ID of unknown token (usually 0)
            
        Returns:
            float: OOV rate (0 to 1)
            
        Example:
            >>> tokens = [1, 2, 0, 3, 0]  # Two UNK tokens
            >>> oov = oov_rate(tokens)
            >>> # 2 / 5 = 0.4 (40% OOV)
        """
        if len(tokens) == 0:
            return 0.0
        
        unk_count = sum(1 for t in tokens if t == unk_token_id)
        return unk_count / len(tokens)
    
    @staticmethod
    def vocabulary_coverage(text: str, vocab: Dict[str, int]) -> float:
        """
        Percentage of unique characters in text that are in vocabulary.
        
        Higher is better (should be ~100% for character-level)
        
        Args:
            text: Original text
            vocab: Vocabulary dictionary
            
        Returns:
            float: Coverage (0 to 1)
        """
        unique_chars = set(text)
        covered = sum(1 for char in unique_chars if char in vocab)
        
        if len(unique_chars) == 0:
            return 1.0
        
        return covered / len(unique_chars)


class RobustnessMetrics:
    """
    Evaluate tokenizer robustness to noise and perturbations.
    
    Metrics:
    - Token drift: How much tokenization changes under noise
    - Stability: Consistency despite noise
    - Segmentation variance: Variance in token boundaries
    """
    
    @staticmethod
    def token_drift(tokens_clean: List[int], tokens_noisy: List[int]) -> float:
        """
        Measure how much tokenization changes due to noise.
        
        Token Drift = Levenshtein distance / length
        
        Lower is better (more robust)
        
        Args:
            tokens_clean: Clean text tokenization
            tokens_noisy: Tokenization of noisy text
            
        Returns:
            float: Normalized distance (0 to 1)
        """
        # Levenshtein distance
        dp = [[0] * (len(tokens_noisy) + 1) for _ in range(len(tokens_clean) + 1)]
        
        for i in range(len(tokens_clean) + 1):
            dp[i][0] = i
        for j in range(len(tokens_noisy) + 1):
            dp[0][j] = j
        
        for i in range(1, len(tokens_clean) + 1):
            for j in range(1, len(tokens_noisy) + 1):
                cost = 0 if tokens_clean[i-1] == tokens_noisy[j-1] else 1
                dp[i][j] = min(
                    dp[i-1][j] + 1,      # deletion
                    dp[i][j-1] + 1,      # insertion
                    dp[i-1][j-1] + cost  # substitution
                )
        
        max_len = max(len(tokens_clean), len(tokens_noisy))
        if max_len == 0:
            return 0.0
        
        return dp[len(tokens_clean)][len(tokens_noisy)] / max_len
    
    @staticmethod
    def tokenization_stability(original_text: str, 
                              clean_tokens: List[int],
                              noisy_tokens: List[int]) -> Dict[str, float]:
        """
        Comprehensive robustness analysis.
        
        Returns:
            Dict with stability metrics
        """
        drift = RobustnessMetrics.token_drift(clean_tokens, noisy_tokens)
        
        return {
            'token_drift': drift,
            'stability_score': 1 - drift,  # Higher is better
            'tokens_clean': len(clean_tokens),
            'tokens_noisy': len(noisy_tokens),
            'token_count_change': abs(len(noisy_tokens) - len(clean_tokens)) / max(len(clean_tokens), 1)
        }


class FairnessMetrics:
    """
    Evaluate fairness and bias across demographics.
    
    Metrics:
    - OOV disparity: Difference in OOV rates across groups
    - Tokenization disparity: Difference in avg tokens per word
    - Representation bias: Unequal treatment of groups
    """
    
    @staticmethod
    def oov_disparity(group_tokens: Dict[str, List[int]],
                     unk_token_id: int = 0) -> Dict[str, float]:
        """
        Compute OOV rate per demographic group.
        
        Higher disparity = less fair
        
        Args:
            group_tokens: {group_name: [token_ids]}
            unk_token_id: Unknown token ID
            
        Returns:
            Dict: {group: oov_rate}
        """
        results = {}
        for group, tokens in group_tokens.items():
            oov_count = sum(1 for t in tokens if t == unk_token_id)
            results[group] = oov_count / len(tokens) if tokens else 0.0
        
        return results
    
    @staticmethod
    def oov_disparity_ratio(oov_rates: Dict[str, float]) -> float:
        """
        Measure disparity between groups.
        
        Disparity Ratio = max(OOV) / min(OOV)
        
        1.0 = Perfect equality, >1.0 = Disparity exists
        
        Args:
            oov_rates: {group: oov_rate}
            
        Returns:
            float: Disparity ratio
        """
        rates = list(oov_rates.values())
        if not rates or min(rates) == 0:
            return 1.0
        
        return max(rates) / min(rates)
    
    @staticmethod
    def tokenization_parity(group_tokens: Dict[str, List[int]],
                           group_words: Dict[str, List[str]]) -> Dict[str, float]:
        """
        Measure parity in avg tokens per word across groups.
        
        Args:
            group_tokens: {group: [token_ids]}
            group_words: {group: [words]}
            
        Returns:
            Dict: {group: avg_tokens_per_word}
        """
        results = {}
        for group in group_tokens:
            tokens = group_tokens[group]
            words = group_words[group]
            
            if words:
                results[group] = len(tokens) / len(words)
            else:
                results[group] = 0.0
        
        return results


class DetailedAnalysis:
    """
    Detailed analysis of tokenization patterns.
    """
    
    @staticmethod
    def analyze_vocab_distribution(vocab: Dict[str, int]) -> Dict:
        """
        Analyze vocabulary composition.
        
        Returns statistics on character composition, token lengths, etc.
        """
        token_lengths = Counter(len(token) for token in vocab.keys())
        
        return {
            'vocab_size': len(vocab),
            'avg_token_length': sum(len(t) * c for t, c in zip(vocab.keys(), token_lengths.values())) / len(vocab) if vocab else 0,
            'token_length_distribution': dict(token_lengths),
            'max_token_length': max(len(t) for t in vocab.keys()) if vocab else 0,
            'min_token_length': min(len(t) for t in vocab.keys()) if vocab else 0,
        }
    
    @staticmethod
    def analyze_token_frequency(text: str, tokens: List[int], id2token: Dict) -> Dict:
        """
        Analyze which tokens appear most frequently.
        """
        token_freqs = Counter(tokens)
        
        # Get top tokens
        top_tokens = []
        for token_id, count in token_freqs.most_common(10):
            token_str = id2token.get(token_id, '[UNK]')
            top_tokens.append({
                'token': token_str,
                'id': token_id,
                'frequency': count,
                'percentage': count / len(tokens) * 100
            })
        
        return {
            'total_tokens': len(tokens),
            'unique_tokens': len(token_freqs),
            'top_tokens': top_tokens,
            'diversity': len(token_freqs) / len(tokens)  # Higher = more diverse
        }

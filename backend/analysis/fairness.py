"""
Fairness and Bias Analysis Module
Evaluate tokenization fairness across different languages and groups
"""

from typing import Dict, List, Tuple
from backend.metrics.efficiency import FairnessMetrics
from collections import defaultdict


class FairnessAnalyzer:
    """Comprehensive fairness analysis for tokenizers."""
    
    @staticmethod
    def evaluate_multilingual_fairness(tokenizer,
                                      group_texts: Dict[str, str]) -> Dict:
        """
        Evaluate tokenization fairness across language groups.
        
        Args:
            tokenizer: Trained tokenizer
            group_texts: {group_name: text}
            
        Returns:
            Fairness metrics and analysis
        """
        group_tokens = {}
        group_words = {}
        
        # Tokenize each group
        for group, text in group_texts.items():
            tokens = tokenizer.encode(text)
            words = text.split()
            
            group_tokens[group] = tokens
            group_words[group] = words
        
        # Compute OOV rates per group
        oov_rates = FairnessMetrics.oov_rate(group_tokens)
        
        # Compute tokenization parity
        token_parity = FairnessMetrics.tokenization_parity(group_tokens, group_words)
        
        # Compute disparity ratios
        oov_disparity = FairnessMetrics.oov_disparity_ratio(oov_rates)
        
        # Compute parity disparity
        parity_disparity = max(token_parity.values()) / min(token_parity.values()) \
            if min(token_parity.values()) > 0 else float('inf')
        
        # Compute fairness score (0 to 1, 1 is best)
        fairness_score = FairnessAnalyzer._compute_fairness_score(
            oov_disparity, parity_disparity
        )
        
        return {
            'oov_rates': oov_rates,
            'token_parity': token_parity,
            'oov_disparity_ratio': oov_disparity,
            'parity_disparity_ratio': parity_disparity,
            'fairness_score': fairness_score,
            'group_statistics': FairnessAnalyzer._compute_group_stats(
                group_texts, group_tokens
            )
        }
    
    @staticmethod
    def _compute_fairness_score(oov_disparity: float,
                               parity_disparity: float) -> float:
        """
        Compute overall fairness score.
        
        Formula:
        fairness = 1 / (1 + (oov_disp - 1) + (parity_disp - 1))
        
        Returns value between 0 and 1, where 1 is perfectly fair.
        """
        # Normalize disparities to represent deviation from perfect fairness (1.0)
        oov_deviation = max(0, oov_disparity - 1)
        parity_deviation = max(0, parity_disparity - 1)
        
        # Total deviation
        total_deviation = oov_deviation + parity_deviation
        
        # Convert to fairness score
        fairness = 1 / (1 + total_deviation)
        
        return fairness
    
    @staticmethod
    def _compute_group_stats(group_texts: Dict[str, str],
                            group_tokens: Dict[str, List[int]]) -> Dict:
        """Compute statistics for each group."""
        stats = {}
        
        for group in group_texts:
            text = group_texts[group]
            tokens = group_tokens[group]
            
            stats[group] = {
                'num_chars': len(text),
                'num_words': len(text.split()),
                'num_tokens': len(tokens),
                'avg_token_length_chars': sum(len(word) for word in text.split()) / \
                                         max(len(text.split()), 1),
                'compression_ratio': len(text.encode('utf-8')) / (len(tokens) * 2)
            }
        
        return stats
    
    @staticmethod
    def compare_tokenizers_fairness(tokenizers: Dict,
                                   group_texts: Dict[str, str]) -> Dict:
        """
        Compare fairness of multiple tokenizers.
        
        Args:
            tokenizers: {tokenizer_name: tokenizer}
            group_texts: {group_name: text}
            
        Returns:
            Fairness comparison across tokenizers
        """
        results = {}
        
        for tok_name, tokenizer in tokenizers.items():
            fairness_result = FairnessAnalyzer.evaluate_multilingual_fairness(
                tokenizer, group_texts
            )
            results[tok_name] = fairness_result
        
        return results
    
    @staticmethod
    def identify_underrepresented_groups(fairness_results: Dict) -> Dict:
        """
        Identify which groups are disadvantaged.
        
        Returns recommendations for mitigation.
        """
        oov_rates = fairness_results['oov_rates']
        token_parity = fairness_results['token_parity']
        
        # Find groups with high OOV
        oov_threshold = sum(oov_rates.values()) / len(oov_rates) * 1.5
        underrep_oov = {g: r for g, r in oov_rates.items() if r > oov_threshold}
        
        # Find groups with high token count
        parity_threshold = sum(token_parity.values()) / len(token_parity) * 1.3
        underrep_parity = {g: p for g, p in token_parity.items() if p > parity_threshold}
        
        recommendations = []
        
        if underrep_oov:
            recommendations.append({
                'issue': 'High OOV Rate',
                'affected_groups': list(underrep_oov.keys()),
                'severity': 'high' if max(underrep_oov.values()) > 0.05 else 'medium',
                'mitigation': [
                    'Allocate more vocabulary to these language groups',
                    'Use byte-level fallback for OOV tokens',
                    'Train language-specific tokenizers'
                ]
            })
        
        if underrep_parity:
            recommendations.append({
                'issue': 'High Tokenization Disparity',
                'affected_groups': list(underrep_parity.keys()),
                'severity': 'high' if max(underrep_parity.values()) > 3.0 else 'medium',
                'mitigation': [
                    'Increase vocabulary size for affected languages',
                    'Use multi-word tokens for common phrases',
                    'Consider vocabulary balancing strategies'
                ]
            })
        
        return {
            'issues_identified': len(recommendations),
            'recommendations': recommendations,
            'overall_assessment': 'Tokenizer is fair' if not recommendations \
                                else 'Tokenizer has fairness issues'
        }


class BiasEvaluator:
    """Evaluate bias in downstream tasks due to tokenization."""
    
    @staticmethod
    def analyze_downstream_bias(tokenizer,
                               group_texts: Dict[str, str],
                               labels: Dict[str, float]) -> Dict:
        """
        Simple downstream task to detect tokenization bias.
        
        Args:
            tokenizer: Trained tokenizer
            group_texts: {group_name: text}
            labels: {group_name: task_label} (e.g., sentiment)
            
        Returns:
            Bias analysis per group
        """
        results = {}
        
        for group, text in group_texts.items():
            tokens = tokenizer.encode(text)
            
            results[group] = {
                'num_tokens': len(tokens),
                'label': labels.get(group, None),
                'tokens_per_char': len(tokens) / max(len(text), 1)
            }
        
        # Compute accuracy gaps (simulated)
        token_counts = [r['num_tokens'] for r in results.values()]
        token_range = max(token_counts) - min(token_counts)
        
        # Higher token range = higher bias potential
        bias_score = min(1.0, token_range / 1000)  # Normalize
        
        return {
            'per_group_metrics': results,
            'bias_score': bias_score,
            'bias_level': 'high' if bias_score > 0.3 else \
                         'medium' if bias_score > 0.1 else 'low'
        }

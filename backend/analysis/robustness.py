"""
Robustness Testing Module
Evaluate tokenizer resilience to noise and perturbations
"""

from typing import List, Dict, Tuple
from backend.utils import DataLoader
from backend.metrics.efficiency import RobustnessMetrics


class RobustnessEvaluator:
    """Comprehensive robustness analysis pipeline."""
    
    @staticmethod
    def evaluate_noise_impact(tokenizer, 
                             test_text: str,
                             noise_levels: List[float] = None) -> Dict:
        """
        Evaluate how tokenizer performs under noise.
        
        Args:
            tokenizer: Tokenizer to test
            test_text: Clean text
            noise_levels: List of noise percentages to test (0.1 = 10%)
            
        Returns:
            Dict with robustness metrics
        """
        if noise_levels is None:
            noise_levels = [0.05, 0.1, 0.15, 0.2]
        
        # Get clean tokens
        clean_tokens = tokenizer.encode(test_text)
        
        results = {
            'clean_tokens': len(clean_tokens),
            'noise_levels': {}
        }
        
        # Test each noise level
        for noise_level in noise_levels:
            noisy_text = DataLoader.add_noise(test_text, noise_type='spelling', 
                                             noise_level=noise_level)
            noisy_tokens = tokenizer.encode(noisy_text)
            
            # Compute stability metrics
            stability = RobustnessMetrics.tokenization_stability(
                test_text, clean_tokens, noisy_tokens
            )
            
            results['noise_levels'][str(noise_level)] = stability
        
        return results
    
    @staticmethod
    def compare_tokenizers(tokenizers: Dict, test_text: str) -> Dict:
        """
        Compare robustness of multiple tokenizers.
        
        Args:
            tokenizers: {name: tokenizer_instance}
            test_text: Test corpus
            
        Returns:
            Comparison results
        """
        results = {}
        
        for name, tokenizer in tokenizers.items():
            eval_result = RobustnessEvaluator.evaluate_noise_impact(
                tokenizer, test_text
            )
            results[name] = eval_result
        
        return results
    
    @staticmethod
    def analyze_failure_cases(tokenizer, 
                             test_texts: Dict[str, str]) -> Dict:
        """
        Identify edge cases and failure modes.
        
        Args:
            tokenizer: Tokenizer to test
            test_texts: {label: text} - various edge cases
            
        Returns:
            Analysis of failure modes
        """
        results = {}
        
        for label, text in test_texts.items():
            try:
                tokens = tokenizer.encode(text)
                decoded = tokenizer.decode(tokens)
                
                # Check if invertible
                is_invertible = (text == decoded or 
                                text.strip() == decoded.strip())
                
                results[label] = {
                    'num_tokens': len(tokens),
                    'num_chars': len(text),
                    'tokens_per_char': len(tokens) / max(len(text), 1),
                    'invertible': is_invertible,
                    'original': text[:50],
                    'decoded': decoded[:50]
                }
            except Exception as e:
                results[label] = {
                    'error': str(e)
                }
        
        return results

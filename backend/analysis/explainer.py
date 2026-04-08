"""
Explainable Tokenization Module
Provides interpretability and explanations for tokenization
"""

from typing import List, Dict, Tuple, Optional
from backend.tokenizers.base import BaseTokenizer


class TokenExplainer:
    """Explain tokenization decisions."""
    
    @staticmethod
    def get_token_merge_history(tokenizer: BaseTokenizer,
                               token_id: int) -> Dict:
        """
        Trace the merge history of a token.
        
        Args:
            tokenizer: Trained tokenizer
            token_id: ID of token to explain
            
        Returns:
            History of merges that created this token
        """
        if not hasattr(tokenizer, 'id2token'):
            raise ValueError("Tokenizer must have id2token mapping")
        
        token_str = tokenizer.id2token.get(token_id, '[UNK]')
        
        if len(token_str) <= 1:
            return {
                'token': token_str,
                'token_id': token_id,
                'type': 'primitive',  # Single character
                'merge_history': []
            }
        
        # For multi-character tokens, trace back merges
        if not hasattr(tokenizer, 'merges'):
            return {
                'token': token_str,
                'token_id': token_id,
                'type': 'merged',
                'merge_history': 'Tokenizer does not track merges'
            }
        
        # Find merges that created this token
        merge_history = []
        for i, merge in enumerate(tokenizer.merges):
            merged_str = ''.join(merge)
            if merged_str in token_str:
                merge_history.append({
                    'rank': i,
                    'pair': merge,
                    'result': merged_str
                })
        
        return {
            'token': token_str,
            'token_id': token_id,
            'type': 'merged' if token_str not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' else 'primitive',
            'merge_history': merge_history
        }
    
    @staticmethod
    def create_character_to_token_mapping(text: str,
                                         tokens: List[int],
                                         id2token: Dict) -> Dict:
        """
        Create mapping from characters to tokens.
        
        Args:
            text: Original text
            tokens: List of token IDs
            id2token: Token ID to string mapping
            
        Returns:
            Character to token mapping with visualization
        """
        token_strings = [id2token.get(tid, '[UNK]') for tid in tokens]
        
        # Reconstruct text from tokens
        reconstructed = ''
        char_to_token = {}
        
        for token_id, token_str in zip(tokens, token_strings):
            for char in token_str:
                char_to_token[len(reconstructed)] = {
                    'token_id': token_id,
                    'token_str': token_str,
                    'char': char,
                    'position_in_token': len(token_str) - 1
                }
                reconstructed += char
        
        return {
            'original': text,
            'reconstructed': reconstructed,
            'matches': text == reconstructed,
            'char_to_token_mapping': char_to_token,
            'num_chars': len(text),
            'num_tokens': len(tokens),
            'compression_ratio': len(text) / len(tokens) if tokens else 0
        }
    
    @staticmethod
    def compute_token_saliency(text: str,
                              tokens: List[int],
                              token_frequency: Dict[int, int]) -> Dict[int, float]:
        """
        Compute saliency (importance) of each token based on frequency.
        
        Args:
            text: Original text
            tokens: Token IDs
            token_frequency: {token_id: count}
            
        Returns:
            {token_position: saliency_score}
        """
        # Saliency based on token frequency
        saliency = {}
        
        max_freq = max(token_frequency.values()) if token_frequency else 1
        
        for pos, token_id in enumerate(tokens):
            freq = token_frequency.get(token_id, 0)
            # High frequency = lower saliency (less informative)
            # Low frequency = higher saliency (more informative/rare)
            saliency[pos] = 1.0 - (freq / max_freq)
        
        return saliency
    
    @staticmethod
    def analyze_token_overlap(tokens_list: List[List[int]]) -> Dict:
        """
        Analyze overlap and uniqueness of tokens.
        
        Args:
            tokens_list: List of tokenizations for multiple texts
            
        Returns:
            Overlap statistics
        """
        all_tokens = set()
        token_counts = {}
        
        for tokens in tokens_list:
            for token in tokens:
                all_tokens.add(token)
                token_counts[token] = token_counts.get(token, 0) + 1
        
        # Compute statistics
        total_unique = len(all_tokens)
        avg_uniqueness = sum(1 for count in token_counts.values() if count == 1) / total_unique \
                        if total_unique > 0 else 0
        
        return {
            'total_unique_tokens': total_unique,
            'avg_token_frequency': sum(token_counts.values()) / total_unique if total_unique > 0 else 0,
            'redundancy_ratio': 1 - avg_uniqueness,
            'most_common_tokens': sorted(token_counts.items(), 
                                        key=lambda x: x[1], 
                                        reverse=True)[:10],
            'unique_tokens': [t for t, c in token_counts.items() if c == 1][:10]
        }
    
    @staticmethod
    def generate_explanation_html(text: str,
                                 tokens: List[int],
                                 token_strs: List[str],
                                 token_saliency: Dict[int, float] = None) -> str:
        """
        Generate HTML visualization of tokenization.
        
        Args:
            text: Original text
            tokens: Token IDs
            token_strs: Token strings
            token_saliency: Optional saliency scores
            
        Returns:
            HTML string for visualization
        """
        html = """
        <div style="font-family: monospace; padding: 20px; background: #f5f5f5;">
        <h3>Tokenization Explanation</h3>
        <p><strong>Original Text:</strong> {}</p>
        <p><strong>Tokens:</strong></p>
        <div style="display: flex; flex-wrap: wrap; margin: 10px 0;">
        """.format(text)
        
        for i, (token_id, token_str) in enumerate(zip(tokens, token_strs)):
            saliency = token_saliency.get(i, 0.5) if token_saliency else 0.5
            
            # Color based on saliency
            if saliency > 0.7:
                color = '#ff6b6b'  # Red for high saliency
            elif saliency > 0.4:
                color = '#ffd93d'  # Yellow for medium
            else:
                color = '#6bcf7f'  # Green for low
            
            html += f"""
            <div style="
                background-color: {color};
                padding: 5px 10px;
                margin: 3px;
                border-radius: 3px;
                font-weight: bold;
                opacity: 0.6;
            " title="Token ID: {token_id}, Saliency: {saliency:.2f}">
                {token_str}
            </div>
            """
        
        html += """
        </div>
        <p><strong>Legend:</strong>
        <span style="background: #ff6b6b; padding: 2px 5px; margin: 0 5px;">🔴 High Saliency</span>
        <span style="background: #ffd93d; padding: 2px 5px; margin: 0 5px;">🟡 Medium Saliency</span>
        <span style="background: #6bcf7f; padding: 2px 5px; margin: 0 5px;">🟢 Low Saliency</span>
        </p>
        </div>
        """
        
        return html


class TokenInvertibilityChecker:
    """Check if tokenization is reversible (lossless)."""
    
    @staticmethod
    def check_invertibility(text: str,
                           tokenizer: BaseTokenizer) -> Dict:
        """
        Check if text can be perfectly reconstructed from tokens.
        
        Args:
            text: Original text
            tokenizer: Tokenizer instance
            
        Returns:
            Invertibility analysis
        """
        # Encode and decode
        tokens = tokenizer.encode(text)
        decoded = tokenizer.decode(tokens)
        
        # Check match
        exact_match = (text == decoded)
        normalized_match = (text.strip() == decoded.strip())
        
        # Character-level comparison
        char_precision = TokenExplainer.create_character_to_token_mapping(
            text, tokens, tokenizer.id2token
        )
        
        return {
            'original_text': text,
            'decoded_text': decoded,
            'exact_match': exact_match,
            'normalized_match': normalized_match,
            'num_tokens': len(tokens),
            'compression_ratio': len(text) / len(tokens) if tokens else 0,
            'character_alignment': char_precision,
            'invertible': exact_match or normalized_match
        }

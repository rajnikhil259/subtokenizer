"""
Code-Mixed Aware Tokenizer
Handles text with mixed scripts (e.g., Hindi-English) intelligently
"""

from typing import List, Dict, Tuple, Optional
from .bpe import BPETokenizer


class ScriptDetector:
    """Detect and classify script of text."""
    
    # Unicode ranges for common scripts
    SCRIPT_RANGES = {
        'LATIN': [(0x0041, 0x005A), (0x0061, 0x007A), (0x0030, 0x0039)],  # A-Z, a-z, 0-9
        'DEVANAGARI': [(0x0900, 0x097F)],  # Hindi, Sanskrit, Marathi, etc.
        'GURMUKHI': [(0x0A00, 0x0A7F)],  # Punjabi
        'BENGALI': [(0x0980, 0x09FF)],  # Bengali
        'ARABIC': [(0x0600, 0x06FF)],  # Arabic, Urdu
        'CJK': [(0x4E00, 0x9FFF), (0x3040, 0x309F), (0xAC00, 0xD7AF)],  # Chinese, Japanese, Korean
    }
    
    @staticmethod
    def detect_script(char: str) -> str:
        """
        Detect script of a single character.
        
        Args:
            char: Single character
            
        Returns:
            Script name or 'OTHER'
        """
        code_point = ord(char)
        
        for script, ranges in ScriptDetector.SCRIPT_RANGES.items():
            for start, end in ranges:
                if start <= code_point <= end:
                    return script
        
        return 'OTHER'
    
    @staticmethod
    def detect_dominant_script(text: str) -> str:
        """
        Detect dominant script in text.
        
        Args:
            text: Input text
            
        Returns:
            Dominant script name
        """
        script_counts = {}
        
        for char in text:
            if char.isspace():
                continue
            
            script = ScriptDetector.detect_script(char)
            script_counts[script] = script_counts.get(script, 0) + 1
        
        if not script_counts:
            return 'OTHER'
        
        return max(script_counts, key=script_counts.get)
    
    @staticmethod
    def is_code_mixed(text: str, threshold: float = 0.1) -> bool:
        """
        Determine if text is code-mixed.
        
        Args:
            text: Input text
            threshold: Minimum script ratio to consider as code-mixed
            
        Returns:
            True if code-mixed, False otherwise
        """
        script_counts = {}
        
        for char in text:
            if char.isspace():
                continue
            
            script = ScriptDetector.detect_script(char)
            script_counts[script] = script_counts.get(script, 0) + 1
        
        if len(script_counts) < 2:
            return False
        
        total = sum(script_counts.values())
        for count in script_counts.values():
            if threshold <= count / total <= 1 - threshold:
                return True
        
        return False


class CodeMixedTokenizer(BPETokenizer):
    """
    Code-mixed aware tokenizer.
    
    Handles text with multiple scripts intelligently by:
    1. Detecting scripts
    2. Grouping by script
    3. Preventing harmful cross-script merges
    4. Maintaining language information
    """
    
    def __init__(self, vocab_size: int = 1000, special_tokens: Optional[List[str]] = None):
        super().__init__(vocab_size, special_tokens)
        self.script_map = {}  # Maps token to dominant script
        self.script_detector = ScriptDetector()
    
    def fit(self, text: str) -> None:
        """Train code-mixed aware tokenizer."""
        # Use parent BPE training
        super().fit(text)
        
        # Build script map for vocabulary
        for token in self.vocab.keys():
            dominant = self.script_detector.detect_dominant_script(token)
            self.script_map[token] = dominant
    
    def encode(self, text: str) -> List[int]:
        """
        Encode code-mixed text.
        
        Args:
            text: Potentially code-mixed input
            
        Returns:
            Token IDs with script information
        """
        if not self.is_fitted:
            raise ValueError("Tokenizer must be fitted first")
        
        # Detect if code-mixed
        is_mixed = self.script_detector.is_code_mixed(text)
        
        if not is_mixed:
            # Delegate to parent
            return super().encode(text)
        
        # For code-mixed: group by script, then tokenize
        script_groups = self._group_by_script(text)
        
        all_tokens = []
        for script_group in script_groups:
            group_text = ''.join([char for char, _ in script_group])
            group_script = script_group[0][1] if script_group else 'OTHER'
            
            # Tokenize this group with parent method
            group_tokens = super().encode(group_text)
            
            all_tokens.extend(group_tokens)
        
        return all_tokens
    
    def _group_by_script(self, text: str) -> List[List[Tuple[str, str]]]:
        """
        Group characters by script.
        
        Returns:
            List of groups: [[(char, script), ...], ...]
        """
        groups = []
        current_group = []
        current_script = None
        
        for char in text:
            if char.isspace():
                if current_group:
                    groups.append(current_group)
                    current_group = []
                    current_script = None
                groups.append([(char, 'SPACE')])
                continue
            
            script = self.script_detector.detect_script(char)
            
            if current_script is None:
                current_script = script
            
            if script == current_script or script == 'OTHER':
                current_group.append((char, script))
            else:
                # Script boundary
                if current_group:
                    groups.append(current_group)
                
                current_group = [(char, script)]
                current_script = script
        
        if current_group:
            groups.append(current_group)
        
        return groups
    
    def analyze_code_mixing(self, text: str) -> Dict:
        """
        Analyze code-mixing properties of text.
        
        Returns:
            Dict with analysis results
        """
        # Detect scripts
        is_mixed = self.script_detector.is_code_mixed(text)
        
        # Count scripts
        script_dist = {}
        for char in text:
            if not char.isspace():
                script = self.script_detector.detect_script(char)
                script_dist[script] = script_dist.get(script, 0) + 1
        
        # Tokenize
        tokens = self.encode(text)
        
        # Analyze fragmentation
        words = text.split()
        fragmentation = len(tokens) / len(words) if words else 0
        
        return {
            'is_code_mixed': is_mixed,
            'script_distribution': script_dist,
            'num_scripts': len(script_dist),
            'fragmentation_rate': fragmentation,
            'num_tokens': len(tokens),
            'num_words': len(words),
            'tokens_per_word': fragmentation
        }
    
    def visualize_code_mixing(self, text: str) -> str:
        """
        Create a visual representation of code-mixing.
        
        Shows which script each token belongs to.
        """
        tokens = self.encode(text)
        words = text.split()
        
        output = []
        for word in words:
            word_script = self.script_detector.detect_dominant_script(word)
            output.append(f"[{word}:{word_script}]")
        
        return " ".join(output)

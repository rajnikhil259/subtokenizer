"""
Utility functions for data loading and processing
"""

from typing import List, Dict, Tuple
import os
import json


class DataLoader:
    """Load and process text data for tokenizer training and evaluation."""
    
    @staticmethod
    def create_sample_datasets() -> Dict[str, str]:
        """
        Create sample datasets for different languages/scripts.
        
        Returns:
            Dict of dataset_name -> sample_text
        """
        datasets = {
            'english': """
            The quick brown fox jumps over the lazy dog. Machine learning is transforming 
            how we process natural language. Deep neural networks learn representations directly 
            from data. Neural machine translation produces state-of-the-art results on language pairs.
            Python is the programming language of choice for AI and machine learning.
            """,
            
            'hindi': """
            स्वागत है आपका। यह एक excellent sample text है। कृत्रिम बुद्धिमत्ता का भविष्य बहुत 
            उज्ज्वल है। वैज्ञानिक शोध में मशीन लर्निंग एक क्रांति ला रही है।
            """,
            
            'code_mixed': """
            Hello, main aaj kal machine learning seekh raha hoon. It's very interesting isko learn karna.
            Mera naam John hai aur mein ek software engineer hoon. Python language bahut powerful hai.
            Deep learning models aaj kal bade-bade projects mein use ho rahe hain.
            """,
            
            'mixed_script': """
            English text here. फिर हिंदी text. Again some English. और फिर हिंदी।
            Machine learning का future bright है। Programming is fun!
            """
        }
        
        return datasets
    
    @staticmethod
    def add_noise(text: str, noise_type: str = 'spelling', 
                 noise_level: float = 0.1) -> str:
        """
        Add noise to text for robustness testing.
        
        Args:
            text: Input text
            noise_type: 'spelling', 'ocr', or 'character'
            noise_level: Percentage of characters to corrupt (0-1)
            
        Returns:
            Noisy text
        """
        import random
        
        chars = list(text)
        num_corruptions = int(len(chars) * noise_level)
        corruption_indices = random.sample(range(len(chars)), min(num_corruptions, len(chars)))
        
        if noise_type == 'spelling':
            # Random character substitution
            for idx in corruption_indices:
                if chars[idx].isalpha():
                    chars[idx] = random.choice('abcdefghijklmnopqrstuvwxyz')
        
        elif noise_type == 'ocr':
            # OCR-like errors (0->O, 1->l, etc.)
            ocr_map = {'0': 'O', '1': 'l', '5': 'S', '8': 'B', 'O': '0', 'l': '1'}
            for idx in corruption_indices:
                if chars[idx] in ocr_map:
                    chars[idx] = ocr_map[chars[idx]]
        
        elif noise_type == 'character':
            # Random character deletion/insertion
            for idx in corruption_indices:
                if random.random() < 0.5 and idx < len(chars):
                    chars[idx] = ''  # Delete
                else:
                    chars[idx] = random.choice('abcdefghijklmnopqrstuvwxyz')  # Replace
        
        return ''.join(chars)
    
    @staticmethod
    def split_by_language(text: str, script_map: Dict = None) -> Dict[str, str]:
        """
        Split code-mixed text by language/script.
        
        Args:
            text: Mixed script text
            script_map: Mapping of Unicode ranges to languages
            
        Returns:
            Dict of language -> text segments
        """
        if script_map is None:
            script_map = {
                'english': ('a', 'z', 'A', 'Z'),
                'hindi': ('\u0900', '\u097F'),  # Devanagari script
                'numbers': ('0', '9'),
            }
        
        segments = {lang: [] for lang in script_map}
        segments['other'] = []
        
        current_script = None
        for char in text:
            found = False
            for lang, (start, end) in script_map.items():
                if isinstance((start, end), tuple) and len((start, end)) == 4:
                    start1, end1, start2, end2 = (start, end)
                    if (start1 <= char <= end1) or (start2 <= char <= end2):
                        segments[lang].append(char)
                        found = True
                        break
                else:
                    if start <= char <= end:
                        segments[lang].append(char)
                        found = True
                        break
            
            if not found:
                segments['other'].append(char)
        
        return {lang: ''.join(chars) for lang, chars in segments.items() if chars}


class TextAnalyzer:
    """Analyze text properties."""
    
    @staticmethod
    def get_statistics(text: str) -> Dict:
        """Compute basic text statistics."""
        words = text.split()
        chars = list(text)
        
        return {
            'num_characters': len(chars),
            'num_words': len(words),
            'num_unique_chars': len(set(chars)),
            'num_unique_words': len(set(words)),
            'avg_word_length': sum(len(w) for w in words) / len(words) if words else 0,
            'bytes_utf8': len(text.encode('utf-8')),
        }
    
    @staticmethod
    def get_character_distribution(text: str) -> Dict[str, int]:
        """Get frequency of each character."""
        from collections import Counter
        return dict(Counter(text))

"""
Complete End-to-End Example
Demonstrates all 6 parts of the tokenization system
"""

import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers import (
    BPETokenizer, ByteLevelBPETokenizer, CodeMixedTokenizer, EdgeOptimizedTokenizer
)
from backend.metrics.efficiency import EfficiencyMetrics, DetailedAnalysis
from backend.analysis.robustness import RobustnessEvaluator
from backend.analysis.fairness import FairnessAnalyzer
from backend.analysis.explainer import TokenExplainer, TokenInvertibilityChecker
from backend.utils import DataLoader
import json


def demo_part1_bpe():
    """Demonstrate BPE tokenization."""
    print("\n" + "="*70)
    print(" "*20 + "PART 1: BYTE PAIR ENCODING")
    print("="*70)
    
    datasets = DataLoader.create_sample_datasets()
    training_text = datasets['english'] * 2
    
    print("\n✅ Training BPE with vocab size 1000...")
    tokenizer = BPETokenizer(vocab_size=1000)
    tokenizer.fit(training_text)
    
    test_text = "Hello world! This is tokenization."
    tokens = tokenizer.encode(test_text)
    token_ids, token_strs = tokenizer.encode_with_tokens(test_text)
    
    print(f"\nInput: '{test_text}'")
    print(f"Tokens: {token_strs}")
    print(f"Token IDs: {tokens}")
    
    compression = EfficiencyMetrics.compression_ratio(test_text, tokens)
    tokens_per_word = EfficiencyMetrics.avg_tokens_per_word(test_text, tokens)
    
    print(f"\n📊 Metrics:")
    print(f"  Compression Ratio: {compression:.2f}x")
    print(f"  Avg Tokens/Word: {tokens_per_word:.2f}")
    
    print("\n✅ BPE complete!")


def demo_part2_byte_bpe():
    """Demonstrate Byte-level BPE and noise robustness."""
    print("\n" + "="*70)
    print(" "*15 + "PART 2: BYTE-LEVEL BPE & ROBUSTNESS")
    print("="*70)
    
    datasets = DataLoader.create_sample_datasets()
    training_text = datasets['english']
    
    print("\n✅ Training Byte-level BPE...")
    tokenizer = ByteLevelBPETokenizer(vocab_size=512)
    tokenizer.fit(training_text)
    
    test_text = "Hello café! 你好 🎉"
    tokens = tokenizer.encode(test_text)
    
    print(f"\nInput: '{test_text}'")
    print(f"Num Tokens: {len(tokens)}")
    print(f"✅ Handles Unicode & Emoji seamlessly!")
    
    # Test robustness
    print("\n🔄 Testing robustness to noise...")
    clean_tokens = tokenizer.encode("Hello world")
    noisy_text = DataLoader.add_noise("Hello world", noise_type='spelling', noise_level=0.2)
    noisy_tokens = tokenizer.encode(noisy_text)
    
    from backend.metrics.efficiency import RobustnessMetrics
    drift = RobustnessMetrics.token_drift(clean_tokens, noisy_tokens)
    
    print(f"Clean Text: 'Hello world'")
    print(f"Noisy Text: '{noisy_text}'")
    print(f"Token Drift: {drift:.3f} (lower is better)")
    print(f"Stability: {1-drift:.3f}/1.0")
    
    print("\n✅ Byte-BPE complete!")


def demo_part3_fairness():
    """Demonstrate fairness analysis across languages."""
    print("\n" + "="*70)
    print(" "*18 + "PART 3: FAIRNESS & BIAS ANALYSIS")
    print("="*70)
    
    # Create tokenizer
    print("\n✅ Training multilingual tokenizer...")
    datasets = DataLoader.create_sample_datasets()
    training_text = datasets['english'] + " " + datasets['hindi'] + " " + datasets['code_mixed']
    
    tokenizer = BPETokenizer(vocab_size=2000)
    tokenizer.fit(training_text)
    
    # Evaluate fairness
    group_texts = {
        'English': datasets['english'][:200],
        'Hindi': datasets['hindi'][:200],
        'Hinglish': datasets['code_mixed'][:200],
    }
    
    print("\n📊 Evaluating fairness across groups...")
    analyzer = FairnessAnalyzer()
    results = analyzer.evaluate_multilingual_fairness(tokenizer, group_texts)
    
    print(f"\nOOV Rates per group:")
    for group, oov in results['oov_rates'].items():
        print(f"  {group}: {oov*100:.2f}%")
    
    print(f"\nTokens per Word:")
    for group, ratio in results['token_parity'].items():
        print(f"  {group}: {ratio:.2f}")
    
    print(f"\nFairness Score: {results['fairness_score']:.3f}/1.0")
    
    # Identify issues
    issues = analyzer.identify_underrepresented_groups(results)
    if issues['recommendations']:
        print(f"\n⚠️ Fairness Issues:")
        for rec in issues['recommendations']:
            print(f"  - {rec['issue']}: {rec['affected_groups']}")
    else:
        print("\n✅ Tokenizer is fair across groups!")


def demo_part4_codemixed():
    """Demonstrate code-mixed tokenization."""
    print("\n" + "="*70)
    print(" "*18 + "PART 4: CODE-MIXED TOKENIZATION")
    print("="*70)
    
    print("\n✅ Training code-mixed aware tokenizer...")
    datasets = DataLoader.create_sample_datasets()
    training_text = datasets['code_mixed'] * 3
    
    tokenizer = CodeMixedTokenizer(vocab_size=1000)
    tokenizer.fit(training_text)
    
    test_text = "Main Python seekh raha hoon"
    
    print(f"\nInput: '{test_text}'")
    
    # Analyze code-mixing
    analysis = tokenizer.analyze_code_mixing(test_text)
    
    print(f"\n📊 Code-Mixing Analysis:")
    print(f"  Is Code-Mixed: {analysis['is_code_mixed']}")
    print(f"  Scripts Found: {analysis['script_distribution']}")
    print(f"  Fragmentation Rate: {analysis['fragmentation_rate']:.2f}")
    print(f"  Tokens per Word: {analysis['tokens_per_word']:.2f}")
    
    # Visualize
    print(f"\nVisualization:")
    print(f"  {tokenizer.visualize_code_mixing(test_text)}")
    
    print("\n✅ Code-mixed tokenization complete!")


def demo_part5_edge():
    """Demonstrate edge-optimized tokenization."""
    print("\n" + "="*70)
    print(" "*17 + "PART 5: EDGE DEVICE OPTIMIZATION")
    print("="*70)
    
    print("\n✅ Training edge-optimized tokenizer...")
    datasets = DataLoader.create_sample_datasets()
    training_text = datasets['english']
    
    tokenizer = EdgeOptimizedTokenizer(vocab_size=4096)
    tokenizer.fit(training_text)
    
    # Check memory footprint
    memory = tokenizer.get_memory_footprint()
    
    print(f"\n💾 Memory Footprint:")
    print(f"  Vocabulary: {memory['vocabulary']} bytes")
    print(f"  Merges: {memory['merges']} bytes")
    print(f"  Trie: {memory['trie']} bytes")
    print(f"  Total: {memory['total_kb']:.1f} KB ({memory['total_mb']:.2f} MB)")
    print(f"  Fits on EdgeDevice: {'✅ YES' if memory['total_kb'] < 100 else '❌ NO'}")
    
    # Benchmark speed
    test_text = datasets['english'][:500]
    benchmark = tokenizer.benchmark_encoding_speed(test_text, iterations=100)
    
    print(f"\n⚡ Performance Benchmarks:")
    print(f"  Avg Latency: {benchmark['avg_latency_ms']:.4f} ms")
    print(f"  Throughput: {benchmark['throughput_tokens_per_sec']:.0f} tokens/sec")
    print(f"  Latency per Word: {benchmark['avg_latency_per_word_ms']:.4f} ms")
    
    print("\n✅ Edge optimization complete!")


def demo_part6_explainability():
    """Demonstrate explainable tokenization."""
    print("\n" + "="*70)
    print(" "*17 + "PART 6: EXPLAINABLE TOKENIZATION")
    print("="*70)
    
    print("\n✅ Training tokenizer...")
    datasets = DataLoader.create_sample_datasets()
    training_text = datasets['english']
    
    tokenizer = BPETokenizer(vocab_size=1000)
    tokenizer.fit(training_text)
    
    test_text = "running"
    tokens = tokenizer.encode(test_text)
    
    print(f"\nInput: '{test_text}'")
    print(f"Tokens: {[tokenizer.id2token.get(t, 'UNK') for t in tokens]}")
    
    # Check invertibility
    print("\n🔄 Invertibility Check:")
    checker = TokenInvertibilityChecker()
    invertibility = checker.check_invertibility(test_text, tokenizer)
    
    print(f"  Original: '{invertibility['original_text']}'")
    print(f"  Decoded: '{invertibility['decoded_text']}'")
    print(f"  Invertible: {'✅ YES' if invertibility['invertible'] else '❌ NO'}")
    print(f"  Compression Ratio: {invertibility['compression_ratio']:.2f}")
    
    # Token explanation
    print("\n🔍 Token Explanations:")
    for token_id in tokens[:3]:
        explanation = TokenExplainer.get_token_merge_history(tokenizer, token_id)
        token_str = tokenizer.id2token.get(token_id, 'UNK')
        print(f"  Token '{token_str}' (ID: {token_id}):")
        if explanation['merge_history']:
            for history in explanation['merge_history'][:2]:
                print(f"    - Rank {history['rank']}: {history['pair']} → {history['result']}")
        else:
            print(f"    - Primitive (single character)")
    
    print("\n✅ Explainability complete!")


def main():
    """Run all demos."""
    print("\n" + "🔤"*35)
    print("\n" + " "*10 + "SUB-WORD TOKENIZATION & EVALUATION SYSTEM")
    print(" "*10 + "Complete End-to-End Demonstration")
    print("\n" + "🔤"*35)
    
    try:
        demo_part1_bpe()
        demo_part2_byte_bpe()
        demo_part3_fairness()
        demo_part4_codemixed()
        demo_part5_edge()
        demo_part6_explainability()
        
        print("\n" + "="*70)
        print(" "*15 + "✅ ALL PARTS COMPLETED SUCCESSFULLY!")
        print("="*70)
        
        print("""
        🎉 You now have a complete tokenization research system!
        
        Next Steps:
        1. Run the Streamlit UI: streamlit run ui/app.py
        2. Explore interactive dashboards
        3. Generate research reports
        4. Optimize for your specific use case
        """)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

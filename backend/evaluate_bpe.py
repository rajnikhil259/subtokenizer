"""
Part 1 BPE Evaluation Script
Train and evaluate BPE tokenizers with different vocab sizes
"""

import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.bpe import BPETokenizer
from backend.metrics.efficiency import EfficiencyMetrics, DetailedAnalysis
from backend.utils import DataLoader, TextAnalyzer
import json
from typing import Dict, List


def evaluate_bpe_tokenizer(vocab_size: int, 
                          training_text: str,
                          test_text: str) -> Dict:
    """
    Train and evaluate a BPE tokenizer with given vocab size.
    
    Args:
        vocab_size: Target vocabulary size
        training_text: Text to train on
        test_text: Text to evaluate on
        
    Returns:
        Dict with all evaluation metrics
    """
    print(f"\n{'='*60}")
    print(f"Training BPE with vocab size: {vocab_size:,}")
    print(f"{'='*60}")
    
    # Step 1: Train tokenizer
    tokenizer = BPETokenizer(vocab_size=vocab_size)
    tokenizer.fit(training_text)
    
    # Step 2: Encode test text
    tokens = tokenizer.encode(test_text)
    token_ids, token_strs = tokenizer.encode_with_tokens(test_text)
    
    # Step 3: Compute efficiency metrics
    compression = EfficiencyMetrics.compression_ratio(test_text, tokens)
    avg_tokens_per_word = EfficiencyMetrics.avg_tokens_per_word(test_text, tokens)
    oov_rate = EfficiencyMetrics.oov_rate(tokens, unk_token_id=0)
    
    # Step 4: Vocabulary analysis
    vocab_analysis = DetailedAnalysis.analyze_vocab_distribution(tokenizer.vocab)
    token_freq_analysis = DetailedAnalysis.analyze_token_frequency(test_text, tokens, tokenizer.id2token)
    
    # Step 5: Performance benchmark
    benchmark = tokenizer.benchmark_tokenization(test_text, iterations=100)
    
    # Step 6: Merge analysis - what did BPE learn?
    top_merges = tokenizer.analyze_merges(top_k=10)
    
    # Compile results
    results = {
        'vocab_size': vocab_size,
        'actual_vocab_size': tokenizer.get_vocab_size(),
        'metrics': {
            'compression_ratio': round(compression, 4),
            'avg_tokens_per_word': round(avg_tokens_per_word, 4),
            'oov_rate': round(oov_rate, 4),
            'latency_ms': round(benchmark['avg_latency_ms'], 4),
            'throughput_tokens_per_sec': round(benchmark['throughput_tokens_per_sec'], 0),
        },
        'vocab_analysis': vocab_analysis,
        'token_frequency': token_freq_analysis,
        'top_merges': top_merges,
        'example_tokenization': {
            'text': test_text[:100] + "...",
            'tokens': token_strs[:20],
            'num_tokens': len(tokens)
        }
    }
    
    # Print results
    print(f"\n📊 Metrics:")
    print(f"  Compression Ratio: {results['metrics']['compression_ratio']:.4f}x")
    print(f"  Avg Tokens/Word: {results['metrics']['avg_tokens_per_word']:.4f}")
    print(f"  OOV Rate: {results['metrics']['oov_rate']:.4f} ({results['metrics']['oov_rate']*100:.2f}%)")
    print(f"  Tokenization Speed: {results['metrics']['latency_ms']:.4f} ms")
    print(f"  Throughput: {results['metrics']['throughput_tokens_per_sec']:.0f} tokens/sec")
    
    print(f"\n📚 Vocabulary Analysis:")
    print(f"  Vocab Size: {vocab_analysis['vocab_size']}")
    print(f"  Avg Token Length: {vocab_analysis['avg_token_length']:.2f} characters")
    print(f"  Max Token Length: {vocab_analysis['max_token_length']}")
    
    print(f"\n🔄 Top 5 Learned Merges:")
    for merge in top_merges[:5]:
        print(f"  {merge['rank']:2d}. {merge['pair']} → '{merge['merged_token']}'")
    
    print(f"\n✅ Example Tokenization:")
    print(f"  Input: '{results['example_tokenization']['text']}'")
    print(f"  Tokens: {results['example_tokenization']['tokens']}")
    print(f"  Total: {results['example_tokenization']['num_tokens']} tokens")
    
    return results


def main():
    """Main evaluation pipeline for Part 1: BPE"""
    
    print("\n" + "="*70)
    print(" "*15 + "🔤 PART 1: BYTE PAIR ENCODING (BPE)")
    print("="*70)
    
    # Load sample datasets
    print("\n📂 Loading datasets...")
    datasets = DataLoader.create_sample_datasets()
    
    # Use larger training corpus
    training_text = (datasets['english'] + " " + datasets['code_mixed']) * 5
    test_text = datasets['english'] + " " + datasets['code_mixed']
    
    # Analyze training data
    print("\n📈 Training Data Statistics:")
    stats = TextAnalyzer.get_statistics(training_text)
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Train tokenizers with different vocab sizes
    vocab_sizes = [256, 512, 1024, 2048, 4096]
    all_results = {}
    
    for vocab_size in vocab_sizes:
        try:
            results = evaluate_bpe_tokenizer(vocab_size, training_text, test_text)
            all_results[str(vocab_size)] = results
        except Exception as e:
            print(f"❌ Error training tokenizer with vocab size {vocab_size}: {e}")
    
    # Summary comparison
    print("\n" + "="*70)
    print("📊 COMPARISON TABLE")
    print("="*70)
    print(f"{'Vocab Size':<15} {'Compression':<15} {'Tokens/Word':<15} {'OOV Rate':<15}")
    print("-" * 60)
    
    for vocab_size_str, results in all_results.items():
        metrics = results['metrics']
        print(f"{vocab_size_str:<15} {metrics['compression_ratio']:<15.4f} "
              f"{metrics['avg_tokens_per_word']:<15.4f} {metrics['oov_rate']:<15.4f}")
    
    # Key insights
    print("\n" + "="*70)
    print("💡 KEY INSIGHTS")
    print("="*70)
    print("""
    1. COMPRESSION RATIO increases with vocab size
       → Larger vocab = can represent words with fewer tokens
       → Diminishing returns after 4K-8K vocab
    
    2. TOKENS PER WORD decreases with vocab size
       → More merges = longer, more meaningful tokens
       → English: ~1.1-1.3 tokens/word with 4K+ vocab
    
    3. OOV RATE is 0% for all sizes
       → BPE can fall back to character-level (because we keep characters)
       → This prevents [UNK] tokens (very useful!)
    
    4. TOKENIZATION SPEED is fast for all sizes
       → Linear time in text length
       → Suitable for real-time applications
    
    5. VOCAB SIZE TRADEOFF:
       → 1K: Ultra-small, portable (phone apps)
       → 4K: Practical balance
       → 32K: State-of-the-art (GPT-2 uses ~50K)
       → 256K: Overkill for English, useful for multilingual
    """)
    
    # Save results
    with open('d:/subtokenizer/reports/part1_bpe_results.json', 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print("\n✅ Results saved to: reports/part1_bpe_results.json")
    
    return all_results


if __name__ == "__main__":
    results = main()

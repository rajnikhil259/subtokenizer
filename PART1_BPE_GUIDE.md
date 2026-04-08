# 🔤 PART 1: Byte Pair Encoding (BPE) - Complete Guide

---

## STEP 1: Understanding BPE Intuitively

### What is BPE?

**Byte Pair Encoding** is a data compression algorithm that learns frequent character sequences and replaces them with new tokens. For NLP, we use it to build a vocabulary that balances:
- **Generalization** (representing diverse text)
- **Efficiency** (short token sequences)
- **Speed** (fast tokenization)

### Simple Example

**Original text:** `"hug is love"`

Characters: `h u g i s l o v e`

**Iteration 1**: Find most frequent adjacent pair
- Pairs: `(h,u)`, `(u,g)`, `(g,i)`, `(i,s)`, `(s,_)`, `(l,o)`, `(o,v)`, `(v,e)`
- Frequency: `(i,s)` appears in "is" → create token `[is]`

Text becomes: `"hug [is] love"`

**Iteration 2**: Find next most frequent pair
- Pairs: `(h,u)`, `(u,g)`, `(g,i)`, `([is],_)`, etc.
- Frequency: `(u,g)` appears in "hug" → create token `[ug]`

Text becomes: `"h[ug] [is] love"`

**Continue** this process 32K, 128K, or 256K times to build vocabulary!

---

## Why is BPE useful?

| Property | Benefit |
|----------|---------|
| **Subword splits** | Handle rare words (e.g., "uncomfortably" → "un@@comfort@@ably") |
| **Learned vocab** | Data-driven character combinations |
| **Fixed vocab size** | No UNK tokens through character-level fallback |
| **Compression** | Reduce sequence length by ~30-50% |
| **Speed** | Fast tokenization (no complex rules) |

---

## STEP 2: Algorithm Overview

```
1. Initialize vocabulary with all characters
2. For I iterations (e.g., I=32K):
   a) Count all adjacent token pairs in corpus
   b) Find the most frequent pair (a, b)
   c) Create new token [ab]
   d) Replace all occurrences (a, b) → [ab]
   e) Add [ab] to vocabulary
3. Return trained tokenizer: {vocab, merges}
```

---

## STEP 3: Key Decisions

| Decision | Impact |
|----------|--------|
| **Vocab Size** | 8K (small) ↔ 256K (large) → compression vs. generalization |
| **Merge Count** | Must stop at predetermined number |
| **Starting tokens** | Characters vs. bytes |
| **Merge Strategy** | Greedy (highest freq) vs. learned ordering |

---

## STEP 4: Output Metrics We'll Compute

1. **Compression Ratio**: Original bytes / Token bytes
2. **Avg Tokens/Word**: How many tokens per word (English)
3. **OOV Rate**: % of unknown tokens (should be 0%)
4. **Tokenization Speed**: Tokens per second
5. **Memory Usage**: Vocab size × bytes per token

---

## STEP 5: Intuition Summary

> **BPE learns a tokenization scheme from data by repeatedly merging the most frequent character pairs.**

This is:
- ✅ **Data-driven** (learns from your text)
- ✅ **Automatic** (no hand-crafted rules)
- ✅ **Reversible** (can track merge history)
- ✅ **Practical** (used in GPT, BERT, etc.)

---

Next: Let's implement! 👇

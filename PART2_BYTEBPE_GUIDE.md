# 🔢 PART 2: Byte-Level BPE - Complete Guide

---

## STEP 1: Understanding the Difference from BPE

### Regular BPE (Character-level)
- **Starts with**: Characters (a, b, c, ... 256 ASCII chars)
- **Merges**: Frequent character pairs
- **Limitation**: Only handles characters in training data

**Example:**
```
Text: "Hello" → ['H', 'e', 'l', 'l', 'o']
```

### Byte-Level BPE
- **Starts with**: UTF-8 bytes (0-255)
- **Merges**: Frequent byte pairs
- **Advantage**: Can handle ANY character (including emojis, rare Unicode)
- **Used by**: GPT-2, RoBERTa, GPT-3

**Example:**
```
Text: "Hello" → [72, 101, 108, 108, 111]  (UTF-8 bytes)
```

---

## Why Byte-Level?

| Aspect | Character BPE | Byte-Level BPE |
|--------|---------------|----------------|
| **Vocabulary Start** | ~256 (ASCII) | 256 (all bytes) |
| **Unicode Support** | Limited | Perfect |
| **Emoji Support** | ❌ | ✅ |
| **New Language** | Needs retraining | Works immediately |
| **Noise Robustness** | Lower | Higher |
| **More Common** | Older models | Modern: GPT-2+ |

---

## STEP 2: Algorithm

```
1. Encode text to UTF-8 bytes: "Café" → [67, 61, 102, c3, a9]
2. Initialize vocab with all 256 bytes as tokens
3. Count adjacent byte pairs
4. Merge most frequent pair
5. Repeat I times (until vocab_size reached)
```

**Key Difference:** Instead of merging characters, we merge bytes!

---

## STEP 3: Robustness Benefits

### Example: Character Noise

**Original:** `"Hello World"`
**Noisy:** `"H3llo W0rld"` (numbers replace letters)

- **Character-level BPE**: Tokenization BREAKS completely
- **Byte-level BPE**: Slightly different but still works

### Byte fallback mechanism:
```
If token not found → Fall back to UTF-8 bytes
→ Always can represent ANY byte sequence
→ Never have [UNK] tokens!
```

---

## STEP 4: Metrics for Robustness

1. **Token Drift**: How much tokenization changes under noise
2. **Stability Score**: 1 - Token Drift (higher = better)
3. **Token Count Change**: Does sequence length change much?
4. **Levenshtein Distance**: Edit distance between token sequences

---

## STEP 5: Noise Types We'll Test

1. **Spelling Errors**: Character substitution (e → 3)
2. **OCR Errors**: Common misread pairs (O↔0, l↔1)
3. **Typos**: Key press distance errors

---

## STEP 6: Summary

> **Byte-level BPE is character-agnostic and robust to noise.**

✅ **Advantages:**
- Works with any Unicode
- Robust to noise
- Single tokenizer for all languages
- Never produces [UNK]

⚠️ **Disadvantages:**
- Slightly less efficient (more tokens for rare languages)
- Larger initial vocabulary needed

---

Next: Implementation! 👇

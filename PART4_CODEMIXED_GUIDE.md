# 🌍 PART 4: CODE-MIXED TOKENIZATION - Complete Guide

---

## STEP 1: What is Code-Mixing?

**Code-mixing** = Using two or more languages in the same text

### Examples:

| Text | Languages | Usage |
|------|-----------|-------|
| "Main Python seekh raha hoon" | Hindi + English | Learning Hindi + English programming |
| "Is sach hai na?" | Hindi + English | Casual Hindi conversation |
| "The का use करते हैं" | English + Hindi | Technical documentation |

**Why It Matters:**
- 🌍 **Billions speak** mixed languages (Hinglish, Spanglish, etc.)
- 🔴 **Standard tokenizers fail** - they treat mixed text as "noisy"
- 💡 **Research gap** - not enough multilingual support

---

## STEP 2: The Problem

### Standard English BPE on "Main aaj Python seekh raha hoon"

```
[Main] [aaj] [Py] [th] [on] [seekh] [rah] [a] [hoon]
↑                                   ↑ Split! Very bad!
English OK                          Fragmented Hindi
```

### Why It Breaks:
1. Hindi words not in English vocabulary
2. Devanagari script characters not seen during training
3. BPE makes wrong merge decisions (merges across languages!)

---

## STEP 3: Solutions

### Approach 1: Script-Aware Tokenization
```
1. Detect script of each character (Unicode ranges)
2. Group adjacent same-script characters
3. Tokenize within-script groups separately
4. Merge results
```

### Approach 2: Language-Aware BPE
```
1. Detect language per token
2. Apply language-specific merge rules
3. Prevent merging across language boundaries
4. Use language-specific vocabularies
```

### Approach 3: Character-Language Fallback
```
When we see unknown script:
1. First try: Within-language tokenization
2. Fallback: Byte-level tokens
3. Fallback: Character level
```

---

## STEP 4: Script Detection

**Unicode Ranges by Script:**

| Script | Hex Range | Characters |
|--------|-----------|------------|
| **Latin** | U+0000-U+007F | a-z, A-Z, 0-9 |
| **Devanagari** | U+0900-U+097F | ा,  ा,  क |
| **Gurmukhi** | U+0A00-U+0A7F | ਅ, ਆ, ਇ |
| **Arabic** | U+0600-U+06FF | ا, ب, ت |
| **Han** | U+4E00-U+9FFF | 中, 文, 字 |

---

## STEP 5: Metrics for Code-Mixed Text

1. **Fragmentation Rate** = Avg tokens per word (higher = worse)
2. **Cross-Language Merges** = How often does BPE merge across scripts
3. **Script Consistency** = Do words from same script stay together?
4. **Semantic Preservation** = Does decoded text make sense?

---

## STEP 6: Implementation Strategy

```
┌─────────────────────────────────────────┐
│ Input: "Main Python seekh raha hoon"    │
├─────────────────────────────────────────┤
│ Step 1: Detect script per character     │
│ Main → LATIN                            │
│ seekh → DEVANAGARI                      │
├─────────────────────────────────────────┤
│ Step 2: Group by script                 │
│ [Main] [Python] [seekh] [raha] [hoon]  │
├─────────────────────────────────────────┤
│ Step 3: Tokenize separately             │
│ L-tokens: [Main] [Py][th][on]          │
│ D-tokens: [seekh] [raha] [hoon]        │
├─────────────────────────────────────────┤
│ Step 4: Merge with language markers     │
│ [Main]_EN [Py]_EN [seekh]_HI [raha]_HI │
└─────────────────────────────────────────┘
```

---

## STEP 7: Summary

> **Code-mixed tokenization requires script awareness and language-specific strategies.**

✅ **We will:**
- Detect scripts in mixed text
- Prevent harmful cross-language merges
- Measure fragmentation and quality
- Provide language-aware tokenization

---

Next: Implementation! 👇

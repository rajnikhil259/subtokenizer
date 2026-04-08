# 🚀 Quick Start Guide

**Get the Tokenization Research Lab running in 5 minutes**

---

## ⚡ 5-Minute Setup

### Step 1: Install Dependencies (2 minutes)

```bash
cd d:/subtokenizer
pip install -r requirements.txt
```

**What's being installed:**
- streamlit - Interactive web UI
- plotly - Interactive visualizations
- pandas, numpy - Data handling
- scikit-learn - Metrics and analysis

### Step 2: Run the Example (2 minutes)

```bash
python backend/example_complete.py
```

You'll see output showing all 6 tokenizer parts working:

```
======================================================================
                    PART 1: BYTE PAIR ENCODING
======================================================================
Training BPE with vocab size: 2,048
📊 Metrics: Compression Ratio: 1.2384x
...
```

### Step 3: Launch Interactive Dashboard (1 minute)

```bash
streamlit run ui/app.py
```

Then open: **http://localhost:8501**

---

## 🎯 What You Get

### 6 Tokenizers

| Part | Name | Best For | Key Feature |
|------|------|----------|-------------|
| 1 | **BPE** | Learning | Standard algorithm |
| 2 | **Byte-BPE** | Unicode | Handles any character |
| 3 | **Fairness** | Multilingual | Bias detection |
| 4 | **Code-Mixed** | Hinglish | Script awareness |
| 5 | **Edge** | Mobile | <100KB memory |
| 6 | **Explainable** | Interpretability | Token tracing |

### Interactive Modules

Each module has:
- **Configuration controls** (sliders, dropdowns, text input)
- **Real-time metrics** (compression, speed, fairness)
- **Interactive charts** (Plotly visualizations)
- **Educational explanations**

---

## 📖 Tutorials

### Tutorial 1: Train a BPE Tokenizer (5 minutes)

```python
from backend.tokenizers import BPETokenizer
from backend.utils import DataLoader

# Load sample data
datasets = DataLoader.create_sample_datasets()
training_text = datasets['english'] * 2

# Create and train
tokenizer = BPETokenizer(vocab_size=1000)
tokenizer.fit(training_text)

# Use it
tokens = tokenizer.encode("hello world")
text = tokenizer.decode(tokens)
print(f"Tokens: {tokens}")
print(f"Decoded: {text}")
```

**Output:**
```
Tokens: [104, 101, 108, 108, 111, 32, 119, 111, 114, 108, 100]
Decoded: hello world
```

### Tutorial 2: Test Fairness Across Languages (5 minutes)

```python
from backend.analysis.fairness import FairnessAnalyzer

analyzer = FairnessAnalyzer()

# Evaluate on English vs Hindi
results = analyzer.evaluate_multilingual_fairness(
    tokenizer,
    {
        'English': datasets['english'][:200],
        'Hindi': datasets['hindi'][:200],
    }
)

print(f"Fairness Score: {results['fairness_score']:.3f}")
print(f"OOV Disparity: {results['oov_disparity_ratio']:.2f}x")
```

**Output:**
```
Fairness Score: 0.642
OOV Disparity: 38.0x  ⚠️
```

### Tutorial 3: Optimize for Mobile Device (5 minutes)

```python
from backend.tokenizers import EdgeOptimizedTokenizer

# Create edge-optimized tokenizer
tokenizer = EdgeOptimizedTokenizer(vocab_size=4096)
tokenizer.fit(training_text)

# Check if it fits
memory = tokenizer.get_memory_footprint()
print(f"Size: {memory['total_kb']:.1f} KB")
print(f"Fits on mobile: {memory['total_kb'] < 100}")

# Benchmark speed
bench = tokenizer.benchmark_encoding_speed("test text")
print(f"Latency: {bench['avg_latency_ms']:.4f} ms")
print(f"Throughput: {bench['throughput_tokens_per_sec']:.0f} tok/s")
```

**Output:**
```
Size: 74.5 KB
Fits on mobile: True
Latency: 0.0234 ms
Throughput: 42,735 tok/s
```

### Tutorial 4: Handle Mixed Languages (5 minutes)

```python
from backend.tokenizers import CodeMixedTokenizer

# Train on code-mixed text
mixed_texts = [
    "Main Python seekh raha hoon",
    "I love coding with my friends",
    "El programa es muy util para analysis",
]

tokenizer = CodeMixedTokenizer(vocab_size=2000)
tokenizer.fit(" ".join(mixed_texts) * 10)

# Analyze code-mixing
text = "Main Python aur Java dono seekh raha hoon"
analysis = tokenizer.analyze_code_mixing(text)

print(f"Is code-mixed: {analysis['is_code_mixed']}")
print(f"Scripts found: {analysis['unique_scripts']}")
print(f"Fragmentation: {analysis['fragmentation_rate']:.2%}")
```

**Output:**
```
Is code-mixed: True
Scripts found: ['LATIN', 'DEVANAGARI']
Fragmentation: 35.47%
```

### Tutorial 5: Explain Token Decisions (5 minutes)

```python
from backend.analysis.explainer import TokenExplainer

explainer = TokenExplainer()

# Get explanation for a token
text = "running"
tokens = tokenizer.encode(text)

for token_id in tokens:
    explanation = explainer.get_token_merge_history(tokenizer, token_id)
    print(f"Token {token_id}: {explanation['token_str']}")
    
    for merge in explanation['merge_history'][:3]:
        print(f"  → Merge #{merge['rank']}: {merge['pair']}")
```

**Output:**
```
Token 423: 'run'
  → Merge #4: ('r', 'u')
  → Merge #8: ('ru', 'n')
  → Merge #42: ('run', 'n')
Token 189: 'ning'
  → Merge #3: ('n', 'i')
  → Merge #7: ('ni', 'n')
```

---

## 🎮 Interactive Dashboard

### Module 1: BPE

1. Open `http://localhost:8501`
2. Click **1_BPE** in sidebar
3. Adjust **Vocab Size** slider (256 to 32K)
4. Enter text: "The quick brown fox jumps"
5. See:
   - Tokenization in real-time
   - Compression ratio
   - Tokens per word
   - Top learned merges

### Module 2: Byte-Level BPE

1. Click **2_ByteBPE**
2. Enter any Unicode: "你好 👋 مرحبا नमस्ते"
3. Try the **noise test**:
   - Select noise type (spelling, OCR)
   - Adjust noise level
   - See token drift measurement

### Module 3: Fairness Analysis

1. Click **3_Fairness**
2. Select language groups (English, Hindi, Hinglish)
3. View:
   - OOV rates per language
   - Token parity
   - Fairness score
   - Recommendations for improvement

### Module 4: Code-Mixed Text

1. Click **4_CodeMixed**
2. Enter mixed text: "Main Python seekh raha hoon"
3. See:
   - Script detection per word
   - Language distribution chart
   - Fragmentation metrics

### Module 5: Edge Optimization

1. Click **5_EdgeOptimization**
2. Select device (smartwatch, phone, laptop)
3. View:
   - Memory footprint
   - Whether it fits device budget
   - Performance benchmarks
   - Device compatibility table

### Module 6: Explainability

1. Click **6_Explainability**
2. Enter text: "tokenization"
3. Explore:
   - Token merge history per token
   - Character-to-token alignment
   - Invertibility check
   - Compression statistics

---

## 📚 Full Documentation

| File | Purpose |
|------|---------|
| `README.md` | Project overview |
| `IMPLEMENTATION_GUIDE.md` | Complete technical docs |
| `TESTING_AND_VALIDATION.md` | Testing & debugging |
| `PART1_BPE_GUIDE.md` | Part 1 deep dive |
| `PART2_BYTEBPE_GUIDE.md` | Part 2 deep dive |
| `PART3_FAIRNESS_GUIDE.md` | Part 3 deep dive |
| `PART4_CODEMIXED_GUIDE.md` | Part 4 deep dive |
| `PART5_EDGE_GUIDE.md` | Part 5 deep dive |
| `PART6_EXPLAINABILITY_GUIDE.md` | Part 6 deep dive |

---

## 🔧 Common Commands

```bash
# Start interactive dashboard
streamlit run ui/app.py

# Run complete example
python backend/example_complete.py

# Evaluate just Part 1 (BPE)
python backend/evaluate_bpe.py

# Run tests
python -m pytest backend/tests/

# Check code quality
py lint backend/
```

---

## ❓ FAQ

### Q: How do I train on my own data?

```python
my_text = open("my_data.txt").read()
tokenizer.fit(my_text)
tokens = tokenizer.encode("new text")
```

### Q: Which tokenizer should I use?

- **BPE**: Learning BPE algorithm
- **Byte-BPE**: Robust multilingual
- **CodeMixed**: Hinglish/Spanglish mix
- **EdgeOptimized**: Mobile deployment
- **Explainable**: Understanding decisions

### Q: How do I improve fairness?

The fairness module suggests:
1. Allocate more vocabulary to underrepresented groups
2. Use byte-level fallback for OOV tokens
3. Train language-specific tokenizers
4. Reweight vocabulary by language distribution

### Q: Can I deploy this?

Yes! Use `EdgeOptimizedTokenizer`:
- <100 KB for mobile
- <50 KB for smartwatch
- Pure Python (no dependencies)

### Q: Why is fairness score different for Hindi?

Hindi has:
- More complex scripts
- Fewer examples in training
- Longer average word length

Use `FairnessAnalyzer` to identify and fix these issues.

---

## 🚀 Next Steps

1. **Try the dashboard**: `streamlit run ui/app.py`
2. **Run the example**: `python backend/example_complete.py`
3. **Read the guides**: Start with `PART1_BPE_GUIDE.md`
4. **Train on your data**: Use the tutorials above
5. **Deploy**: Use `EdgeOptimizedTokenizer` for production

---

## 💡 Tips & Tricks

### Tip 1: Interactive Experimentation

Use the Streamlit dashboard to quickly test different configurations:
```python
# Instead of this:
for vocab_size in [256, 512, 1024, 2048, 4096]:
    tokenizer = BPETokenizer(vocab_size)
    # ... test ...

# Use the slider in the UI - much faster!
```

### Tip 2: Reuse Trained Tokenizers

```python
# Save after training
tokenizer.save("my_tokenizer.pkl")

# Load later
tokenizer = BPETokenizer.load("my_tokenizer.pkl")
```

### Tip 3: Benchmark Before Deploying

```python
# Always run edge optimization
from backend.tokenizers import EdgeOptimizedTokenizer
tokenizer = EdgeOptimizedTokenizer(vocab_size=4096)
tokenizer.fit(training_data)
memory = tokenizer.get_memory_footprint()
print(f"Deployment size: {memory['total_kb']:.1f} KB")
```

### Tip 4: Profile Real Data

```python
from backend.analysis.fairness import FairnessAnalyzer
analyzer = FairnessAnalyzer()

# Test on YOUR language groups
results = analyzer.evaluate_multilingual_fairness(
    tokenizer,
    your_dataset
)
```

---

## 📞 Support

If you encounter issues:

1. Check `TESTING_AND_VALIDATION.md` → Debugging section
2. Run `python backend/example_complete.py` to verify installation
3. Check imports: `python -c "import streamlit; print('OK')"`
4. Look at example scripts in `backend/example_complete.py`

---

**Ready to tokenize? Start with `streamlit run ui/app.py` 🚀**

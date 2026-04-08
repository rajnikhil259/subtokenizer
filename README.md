# 🧠 Sub-word Tokenization and Evaluation System

**A comprehensive research + engineering project exploring tokenization strategies for NLP**

---

## 📋 Project Overview

This project implements a complete tokenization research system with:
- **Multiple tokenizer implementations** (BPE, Byte-BPE, code-mixed aware)
- **Comprehensive evaluation metrics** (compression, efficiency, robustness)
- **Fairness & bias analysis** across multiple languages/scripts
- **Edge device optimization** strategies
- **Interactive UI dashboard** for visualization and exploration
- **Research-level documentation** with insights and recommendations

---

## 🏗️ Project Architecture

```
/subtokenizer
├── /backend                      # Core Python backend
│   ├── /tokenizers              # Tokenizer implementations
│   │   ├── base.py              # Abstract base tokenizer
│   │   ├── bpe.py               # Byte Pair Encoding
│   │   ├── byte_bpe.py          # Byte-level BPE
│   │   ├── codemixed.py         # Code-mixed aware tokenizer
│   │   └── edge_optimized.py    # Edge device tokenizer
│   ├── /metrics                 # Evaluation metrics
│   │   ├── efficiency.py        # Speed, memory, compression
│   │   ├── robustness.py        # Noise handling
│   │   └── fairness.py          # Bias & fairness analysis
│   ├── /analysis                # Analysis pipelines
│   │   ├── evaluator.py         # Main evaluation pipeline
│   │   ├── visualizer.py        # Plotting & visualization
│   │   └── explainer.py         # Explainability tools
│   └── utils.py                 # Helper functions
├── /ui                          # Streamlit frontend
│   ├── app.py                   # Main Streamlit app
│   ├── pages/                   # Multi-page Streamlit app
│   │   ├── 1_BPE.py
│   │   ├── 2_ByteBPE.py
│   │   ├── 3_Fairness.py
│   │   ├── 4_CodeMixed.py
│   │   ├── 5_EdgeOptimization.py
│   │   └── 6_Explainability.py
├── /data
│   ├── /raw                     # Raw text datasets
│   │   ├── english.txt
│   │   ├── hindi.txt
│   │   ├── hinglish.txt
│   │   └── mixed.txt
│   └── /processed               # Processed datasets
├── /notebooks                   # Jupyter notebooks
│   ├── 01_BPE_Exploration.ipynb
│   ├── 02_Fairness_Analysis.ipynb
│   └── 03_Edge_Optimization.ipynb
├── /reports                     # Generated reports
│   ├── bpe_evaluation.md
│   ├── fairness_report.md
│   └── summary.md
└── requirements.txt             # Python dependencies
```

---

## 🎯 Why This Architecture?

1. **Modular Backend**: Each tokenizer is independent, testable, and reusable
2. **Separated Concerns**: Tokenizers, metrics, and analysis are decoupled
3. **Interactive UI**: Streamlit provides rapid prototyping and real-time updates
4. **Data Organization**: Raw vs. processed data separation for reproducibility
5. **Research Documentation**: Notebooks capture exploration; reports capture findings
6. **Scalable Design**: Easy to add new tokenizers, metrics, or languages

---

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the interactive dashboard
streamlit run ui/app.py

# Or explore via Jupyter notebooks
jupyter notebook notebooks/
```

---

## 📚 Project Parts

### Part 1️⃣: Byte Pair Encoding (BPE)
- Core tokenization algorithm
- Multi-vocabulary training (8K-256K)
- Compression & efficiency metrics
- Interactive dashboard

### Part 2️⃣: Byte-Level BPE
- UTF-8 byte-level tokenization
- Noise robustness testing
- Character-level fallback

### Part 3️⃣: Fairness & Bias Analysis
- Multi-lingual evaluation
- OOV analysis per language
- Bias in downstream tasks
- Fairness metrics

### Part 4️⃣: Code-Mixed Tokenization
- Script detection (Hindi/English/Punjabi)
- Language-aware merge strategies
- Token fragmentation analysis

### Part 5️⃣: Edge Device Optimization
- Trie-based vocabulary lookup
- Memory-efficient implementations
- Throughput benchmarking

### Part 6️⃣: Explainable Tokenization
- Token alignment visualization
- Character-to-token mapping
- Saliency-based importance

---

## 📊 Key Metrics

- **Compression Ratio**: Original bytes / Tokenized bytes
- **OOV Rate**: Out-of-vocabulary tokens
- **Avg Tokens per Word**: Tokenization efficiency
- **Latency**: Tokenization time
- **Memory Usage**: Vocabulary footprint
- **Robustness Score**: Performance under noise
- **Fairness Metrics**: Bias across demographics

---

## 🎨 UI Features

- Sidebar navigation for 6 modules
- Real-time text tokenization
- Interactive parameter controls
- Live graphing (Plotly integration)
- Token highlighting and visualization
- Performance benchmarks
- Fairness dashboards

---

## 💡 Creative Additions

1. **Noise-Aware BPE**: Learn merge operations resistant to character noise
2. **Adaptive Vocabulary**: Dynamically adjust vocab size based on text statistics
3. **Language-Aware Merging**: Consider Unicode script properties during merge decisions

---

## 📖 Learning Path

1. Read BPE explanation and intuition
2. Explore BPE implementation
3. Experiment with different vocab sizes
4. Analyze fairness properties
5. Test code-mixed handling
6. Optimize for edge devices
7. Build explainability tools
8. Generate comprehensive reports

---

## 🧪 Testing & Validation

Each module includes:
- Unit tests for core algorithms
- Integration tests for pipelines
- Example datasets for experimentation
- Benchmark comparisons

---

## 📝 Output Examples

Each implementation includes:
✓ Step-by-step explanation  
✓ Clean, commented code  
✓ Example inputs and outputs  
✓ Visualization and graphs  
✓ Insights and recommendations  

---

**Let's build something amazing! 🚀**

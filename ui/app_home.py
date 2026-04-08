"""
Main Home Page - Tokenization Research Lab
Streamlit Multipage App
"""

import streamlit as st

st.set_page_config(
    page_title="🔤 Tokenization Lab",
    page_icon="🔤",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling
st.markdown("""
<style>
    .title-main {
        font-size: 3em;
        font-weight: bold;
        color: #0066CC;
        text-align: center;
        margin-bottom: 1em;
    }
    .subtitle {
        font-size: 1.5em;
        color: #666;
        text-align: center;
        margin-bottom: 2em;
    }
    .feature-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 2em;
        border-radius: 1em;
        margin: 1em 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("<div class='title-main'>🔤 Tokenization Lab</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Complete Research Platform for Sub-word Tokenization</div>", unsafe_allow_html=True)

# Welcome section
st.markdown("""
### 🎯 Welcome to the Tokenization Research Lab!

This platform provides a complete, production-quality implementation of sub-word tokenization 
research with 6 comprehensive modules covering everything from basic BPE to advanced fairness analysis.

---
""")

# Feature cards
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    #### 🔤 Part 1: BPE
    
    Learn Byte Pair Encoding, the foundation of modern NLP
    
    - Character-level tokenization
    - Iterative merging strategy
    - Compression metrics
    - Interactive visualization
    """)

with col2:
    st.markdown("""
    #### 🔢 Part 2: Byte-BPE
    
    Robust Unicode handling and noise resilience
    
    - Byte-level tokenization
    - Emoji & Unicode support
    - Noise robustness testing
    - Stability metrics
    """)

with col3:
    st.markdown("""
    #### ⚖️ Part 3: Fairness
    
    Eliminate bias across languages
    
    - Multilingual evaluation
    - OOV disparity analysis
    - Fairness metrics
    - Bias mitigation
    """)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    #### 🌍 Part 4: Code-Mixed
    
    Handle mixed-script text intelligently
    
    - Script detection
    - Hindi-English mixing
    - Language-aware tokenization
    - Fragmentation analysis
    """)

with col2:
    st.markdown("""
    #### ⚡ Part 5: Edge Optimization
    
    Deploy to devices with tight constraints
    
    - Memory footprint reduction
    - Trie-based optimization
    - Throughput benchmarking
    - Device compatibility
    """)

with col3:
    st.markdown("""
    #### 🔍 Part 6: Explainability
    
    Understand tokenization decisions
    
    - Merge history tracing
    - Invertibility checking
    - Character alignment
    - Token importance
    """)

st.markdown("---")

# Quick stats
st.subheader("📊 Platform Statistics")

cols = st.columns(4)

with cols[0]:
    st.metric("Total Modules", "6", "Complete coverage")

with cols[1]:
    st.metric("Supported Languages", "4+", "English, Hindi, Code-mixed")

with cols[2]:
    st.metric("Evaluation Metrics", "20+", "Comprehensive analysis")

with cols[3]:
    st.metric("Implementation Types", "5", "BPE variants + edge optimized")

st.markdown("---")

# Getting started
st.subheader("🚀 Getting Started")

with st.expander("📖 How to Use This Platform", expanded=True):
    st.markdown("""
    1. **Navigate**: Use the sidebar to select any of the 6 modules
    2. **Configure**: Each module has interactive controls for experimentation
    3. **Visualize**: See real-time results with metrics and charts
    4. **Learn**: Each page includes detailed explanations and insights
    
    **Recommended Order:**
    - Start with **Part 1 (BPE)** to understand the fundamentals
    - Move to **Part 2 (Byte-BPE)** for robustness
    - Explore **Part 3 (Fairness)** for real-world considerations
    - Investigate **Part 4 (Code-Mixed)** for multilingual challenges
    - Optimize with **Part 5 (Edge)** for deployment
    - Understand with **Part 6 (Explainability)** for interpretability
    """)

with st.expander("⚙️ System Requirements"):
    st.markdown("""
    - **Python 3.8+**
    - **Streamlit 1.20+**
    - **4 GB RAM minimum**
    - **100 MB disk space**
    
    All dependencies are in `requirements.txt`
    """)

with st.expander("📚 Key Concepts"):
    st.markdown("""
    ### Tokenization Fundamentals
    
    **Tokenization** breaks text into pieces (tokens) that neural networks can process.
    
    **Vocabulary Size Trade-offs:**
    - Small (256): Portable, slow
    - Medium (4K-8K): Practical default
    - Large (32K): Better compression
    - Huge (256K): Multilingual coverage
    
    ### Why This Matters
    - ✅ Affects model size, speed, and accuracy
    - ✅ Creates bias across languages
    - ✅ Determines how edge devices process text
    - ✅ Impacts fairness in NLP systems
    """)

st.markdown("---")

# Footer
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    **Quick Navigation:**
    - [Part 1: BPE](/Part 1: BPE)
    - [Part 2: Byte-BPE](/Part 2: Byte-BPE)
    - [Part 3: Fairness](/Part 3: Fairness)
    """)

with col2:
    st.markdown("""
    **Continue:**
    - [Part 4: Code-Mixed](/Part 4: Code-Mixed)
    - [Part 5: Edge Optimization](/Part 5: Edge Optimization)
    - [Part 6: Explainability](/Part 6: Explainability)
    """)

with col3:
    st.markdown("""
    **Resources:**
    - [GitHub Repository](#)
    - [Documentation](#)
    - [Research Papers](#)
    """)

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; margin-top: 2em;'>
    <p><small>🔤 Tokenization Research Lab | Built with ❤️ for NLP Education</small></p>
    <p><small>All 6 modules are fully implemented and interactive</small></p>
</div>
""", unsafe_allow_html=True)

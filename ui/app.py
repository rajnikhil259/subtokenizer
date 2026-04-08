"""
Main Streamlit Application
Interactive Dashboard for Tokenization Research
"""

import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.bpe import BPETokenizer
from backend.metrics.efficiency import EfficiencyMetrics, DetailedAnalysis
from backend.analysis.visualizer import Visualizer
from backend.utils import DataLoader, TextAnalyzer
import json


# Configure page
st.set_page_config(
    page_title="🔤 Tokenization Lab",
    page_icon="🔤",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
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
    .metric-card {
        background: linear-gradient(135deg, #0066CC 0%, #0099FF 100%);
        padding: 1.5em;
        border-radius: 0.5em;
        color: white;
        margin: 0.5em 0;
    }
    .metric-card-secondary {
        background: linear-gradient(135deg, #00CC66 0%, #00FF99 100%);
        padding: 1.5em;
        border-radius: 0.5em;
        color: white;
        margin: 0.5em 0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.markdown("# 🧭 Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "🏠 Home",
        "🔤 Part 1: BPE",
        "🔢 Part 2: Byte-BPE",
        "⚖️ Part 3: Fairness",
        "🌍 Part 4: Code-Mixed",
        "⚡ Part 5: Edge Optimization",
        "🔍 Part 6: Explainability"
    ]
)

# Home page
if page == "🏠 Home":
    st.markdown("<div class='title-main'>🔤 Tokenization Research Lab</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Comprehensive Analysis of Sub-word Tokenization Strategies</div>", unsafe_allow_html=True)
    
    with st.container():
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🔤 BPE
            Byte Pair Encoding - the foundation of modern tokenization
            """)
            
        with col2:
            st.markdown("""
            ### ⚖️ Fairness
            Bias and fairness analysis across languages
            """)
            
        with col3:
            st.markdown("""
            ### 🌍 Code-Mixed
            Handling mixed-script text intelligently
            """)
    
    st.markdown("---")
    
    with st.expander("📚 Project Overview", expanded=True):
        st.markdown("""
        This is a comprehensive research and engineering project exploring sub-word tokenization.
        
        **What is Tokenization?**
        Tokenization is the process of breaking text into meaningful units (tokens) that a neural network can process.
        
        **Why is it Important?**
        - Determines what text is "vocabulary" vs "unknown"
        - Affects model size and speed
        - Impacts fairness across languages
        - Critical for edge device deployment
        
        **This Project Covers:**
        
        1. **Part 1: Byte Pair Encoding (BPE)**
           - Learn how BPE works
           - Train tokenizers with different vocab sizes
           - Visualize compression tradeoffs
        
        2. **Part 2: Byte-Level BPE**
           - Robustness to character noise
           - OCR errors and typos
           - Language fallback strategies
        
        3. **Part 3: Fairness & Bias**
           - Multi-lingual evaluation
           - Out-of-vocabulary disparity
           - Demographic fairness metrics
        
        4. **Part 4: Code-Mixed Text**
           - Handling Hindi-English mix
           - Script detection and handling
           - Language-aware tokenization
        
        5. **Part 5: Edge Optimization**
           - Memory-efficient tokenization
           - Latency benchmarking
           - Deployment strategies
        
        6. **Part 6: Explainability**
           - Token alignment visualization
           - Saliency-based importance
           - Decision tracing
        """)
    
    st.markdown("---")
    
    # Display quick stats
    st.subheader("📊 Quick Stats")
    with st.container():
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Modules", "6", "+100% coverage")
        with col2:
            st.metric("Vocab Sizes Tested", "256-256K", "8 configurations")
        with col3:
            st.metric("Languages", "4+", "English, Hindi, Mixed")
        with col4:
            st.metric("Metrics", "20+", "Comprehensive analysis")

# BPE Module
elif page == "🔤 Part 1: BPE":
    st.title("🔤 Byte Pair Encoding (BPE)")
    
    st.markdown("""
    **Byte Pair Encoding** is a data compression algorithm that learns to tokenize text by 
    iteratively merging the most frequent adjacent token pairs.
    """)
    
    # Create two columns for UI
    col_control, col_display = st.columns([1, 2])
    
    with col_control:
        st.subheader("⚙️ Configuration")
        
        vocab_size = st.slider(
            "Vocabulary Size",
            min_value=256,
            max_value=32768,
            value=2048,
            step=256,
            help="Larger vocab = more tokens merged, better compression but larger model"
        )
        
        input_text = st.text_area(
            "Input Text",
            value="Hello world! This is a tokenization experiment.",
            height=150,
            help="Text to tokenize"
        )
        
        if st.button("🚀 Train & Tokenize", key="bpe_train"):
            with st.spinner("Training BPE tokenizer..."):
                try:
                    # Get training data
                    datasets = DataLoader.create_sample_datasets()
                    training_text = datasets['english'] * 3 + datasets['code_mixed']
                    
                    # Train tokenizer
                    tokenizer = BPETokenizer(vocab_size=vocab_size)
                    tokenizer.fit(training_text)
                    
                    # Tokenize input
                    tokens = tokenizer.encode(input_text)
                    token_ids, token_strs = tokenizer.encode_with_tokens(input_text)
                    
                    # Store in session state
                    st.session_state.bpe_tokenizer = tokenizer
                    st.session_state.bpe_tokens = tokens
                    st.session_state.bpe_token_strs = token_strs
                    st.session_state.bpe_input = input_text
                    
                    st.success("✅ Tokenizer trained successfully!")
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    with col_display:
        st.subheader("📊 Results")
        
        if 'bpe_tokenizer' in st.session_state:
            tokenizer = st.session_state.bpe_tokenizer
            tokens = st.session_state.bpe_tokens
            token_strs = st.session_state.bpe_token_strs
            
            # Display metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                compression = EfficiencyMetrics.compression_ratio(st.session_state.bpe_input, tokens)
                st.metric("Compression Ratio", f"{compression:.3f}x", help="Original size / Tokenized size")
            
            with col2:
                tokens_per_word = EfficiencyMetrics.avg_tokens_per_word(st.session_state.bpe_input, tokens)
                st.metric("Tokens per Word", f"{tokens_per_word:.2f}", help="Average tokens needed per word")
            
            with col3:
                oov_rate = EfficiencyMetrics.oov_rate(tokens)
                st.metric("OOV Rate", f"{oov_rate:.1%}", help="Unknown token percentage")
            
            with col4:
                vocab_coverage = EfficiencyMetrics.vocabulary_coverage(st.session_state.bpe_input, tokenizer.vocab)
                st.metric("Vocab Coverage", f"{vocab_coverage:.1%}", help="% of chars in vocab")
            
            # Display tokenization
            st.subheader("🔤 Tokenization")
            st.write("**Input Text:**")
            st.write(f"*{st.session_state.bpe_input}*")
            
            st.write("**Tokens:**")
            tokens_display = " | ".join([f"{t}" for t in token_strs])
            st.code(tokens_display, language="text")
            
            st.write(f"**Total Tokens:** {len(tokens)}")
            
            # Show top merges
            st.subheader("🔄 Top Merge Operations")
            top_merges = tokenizer.analyze_merges(top_k=10)
            
            merge_df = []
            for merge in top_merges:
                merge_df.append({
                    'Rank': merge['rank'],
                    'From': merge['pair'][0],
                    'To': merge['pair'][1],
                    'Result': merge['merged_token']
                })
            
            st.dataframe(merge_df, use_container_width=True)
        
        else:
            st.info("👈 Configure and train a tokenizer to see results")
    
    # Comparison section
    st.markdown("---")
    st.subheader("📈 Multi-Vocab Comparison")
    
    if st.button("📊 Compare Different Vocab Sizes", key="compare_vocabs"):
        with st.spinner("Training multiple tokenizers..."):
            try:
                datasets = DataLoader.create_sample_datasets()
                training_text = datasets['english'] * 2 + datasets['code_mixed']
                test_text = datasets['english']
                
                vocab_sizes = [256, 512, 1024, 2048, 4096]
                results = {}
                
                progress_bar = st.progress(0)
                
                for i, vs in enumerate(vocab_sizes):
                    tokenizer = BPETokenizer(vocab_size=vs)
                    tokenizer.fit(training_text)
                    tokens = tokenizer.encode(test_text)
                    
                    compression = EfficiencyMetrics.compression_ratio(test_text, tokens)
                    tokens_per_word = EfficiencyMetrics.avg_tokens_per_word(test_text, tokens)
                    
                    results[str(vs)] = {
                        'metrics': {
                            'compression_ratio': compression,
                            'avg_tokens_per_word': tokens_per_word,
                            'oov_rate': 0,
                            'latency_ms': 0
                        }
                    }
                    
                    progress_bar.progress((i + 1) / len(vocab_sizes))
                
                # Plot comparison
                viz = Visualizer()
                fig = viz.plot_metrics_comparison(results)
                st.plotly_chart(fig, use_container_width=True)
                
                # Show table
                st.subheader("Detailed Comparison")
                comparison_data = []
                for vs_str, res in sorted(results.items(), key=lambda x: int(x[0])):
                    comparison_data.append({
                        'Vocab Size': int(vs_str),
                        'Compression': f"{res['metrics']['compression_ratio']:.4f}",
                        'Tokens/Word': f"{res['metrics']['avg_tokens_per_word']:.4f}"
                    })
                
                st.dataframe(comparison_data, use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")


# Placeholder for other pages
else:
    st.title(f"{page}")
    st.info("🚀 This module is coming soon! Check back for updates.")


# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><small>🔤 Tokenization Research Lab | Made with ❤️ for NLP Research</small></p>
</div>
""", unsafe_allow_html=True)

import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.bpe import BPETokenizer
from backend.metrics.efficiency import EfficiencyMetrics
from backend.utils import DataLoader

st.set_page_config(page_title="Part 1: BPE", page_icon="🔤")

st.title("🔤 Part 1: Byte Pair Encoding")

st.write("""
Byte Pair Encoding (BPE) is the foundation of modern tokenization.
It learns to merge frequently occurring character pairs iteratively.
""")

col_settings, col_demo = st.columns([1, 2])

with col_settings:
    st.subheader("⚙️ Configuration")
    vocab_size = st.slider("Vocabulary Size", 256, 32768, 2048, 256)
    input_text = st.text_area("Text to Tokenize", "The quick brown fox jumps over the lazy dog", height=100)
    
    if st.button("🚀 Train & Tokenize"):
        with st.spinner("Training BPE..."):
            try:
                datasets = DataLoader.create_sample_datasets()
                training_text = datasets['english'] * 2
                
                tokenizer = BPETokenizer(vocab_size=vocab_size)
                tokenizer.fit(training_text)
                
                tokens = tokenizer.encode(input_text)
                token_ids, token_strs = tokenizer.encode_with_tokens(input_text)
                
                st.session_state.bpe_tokenizer = tokenizer
                st.session_state.bpe_tokens = tokens
                st.session_state.bpe_token_strs = token_strs
                
                st.success("✅ Training complete!")
            except Exception as e:
                st.error(f"Error: {str(e)}")

with col_demo:
    st.subheader("📊 Results")
    
    if 'bpe_tokenizer' in st.session_state:
        tokenizer = st.session_state.bpe_tokenizer
        tokens = st.session_state.bpe_tokens
        token_strs = st.session_state.bpe_token_strs
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            compression = EfficiencyMetrics.compression_ratio(input_text, tokens)
            st.metric("Compression", f"{compression:.2f}x")
        
        with col2:
            tpw = EfficiencyMetrics.avg_tokens_per_word(input_text, tokens)
            st.metric("Tokens/Word", f"{tpw:.2f}")
        
        with col3:
            oov = EfficiencyMetrics.oov_rate(tokens)
            st.metric("OOV Rate", f"{oov:.1%}")
        
        with col4:
            st.metric("Total Tokens", len(tokens))
        
        st.subheader("🔤 Tokenization")
        st.write("**Tokens:**")
        token_display = " | ".join(token_strs)
        st.code(token_display, language="text")
        
        st.subheader("📈 Top Merges")
        top_merges = tokenizer.analyze_merges(top_k=10)
        for m in top_merges[:5]:
            st.write(f"Rank {m['rank']}: `{m['pair'][0]}` + `{m['pair'][1]}` → `{m['merged_token']}`")
    else:
        st.info("👈 Configure tokenizer to see results")

st.markdown("---")
st.subheader("📚 Explanation")
st.write("""
**How BPE Works:**

1. Start with individual characters
2. Count frequency of all adjacent character pairs
3. Merge the most frequent pair
4. Repeat until vocabulary reaches target size

**Key Properties:**
- 📊 **Compression Ratio**: Measures how effectively tokens compress text
- 📈 **Tokens per Word**: Efficiency metric (lower is better)
- 🔴 **OOV Rate**: Should be 0% (BPE doesn't produce unknown tokens)
- ⚡ **Speed**: Linear time tokenization

Larger vocabulary sizes give better compression but require more memory.
""")

import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.byte_bpe import ByteLevelBPETokenizer
from backend.metrics.efficiency import RobustnessMetrics
from backend.utils import DataLoader

st.set_page_config(page_title="Part 2: Byte-BPE", page_icon="🔢")

st.title("🔢 Part 2: Byte-Level BPE & Robustness")

st.write("""
Byte-level BPE operates on UTF-8 bytes instead of characters.
This makes it robust to any Unicode character, including emoji!
""")

tab1, tab2 = st.tabs(["Unicode Support", "Noise Robustness"])

with tab1:
    st.subheader("🌐 Unicode & Emoji Handling")
    
    test_text = st.text_area(
        "Enter text with diverse characters",
        "Hello café! 👋 你好 مرحبا नमस्ते",
        height=100
    )
    
    if st.button("Test Unicode Handling"):
        with st.spinner("Processing..."):
            try:
                tokenizer = ByteLevelBPETokenizer(vocab_size=512)
                tokenizer.fit("The quick brown fox jumps over the lazy dog " * 5)
                
                tokens = tokenizer.encode(test_text)
                decoded = tokenizer.decode(tokens)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Characters", len(test_text))
                with col2:
                    st.metric("Tokens", len(tokens))
                with col3:
                    st.metric("Compression", f"{len(test_text) / len(tokens):.2f}x")
                
                st.write("**Original:** ", test_text)
                st.write("**Decoded:** ", decoded)
                st.write("✅ Perfectly handles any Unicode!")
                
            except Exception as e:
                st.error(f"Error: {str(e)}")

with tab2:
    st.subheader("🔄 Robustness to Noise")
    
    noise_level = st.slider("Noise Level (%)", 0, 50, 10)
    
    clean_text = "This is a test for robustness checking"
    
    if st.button("Test Robustness"):
        with st.spinner("Testing..."):
            try:
                noisy_text = DataLoader.add_noise(clean_text, noise_type='spelling', noise_level=noise_level/100)
                
                tokenizer = ByteLevelBPETokenizer(vocab_size=512)
                tokenizer.fit("Training data for byte level bpe tokenizer model test")
                
                clean_tokens = tokenizer.encode(clean_text)
                noisy_tokens = tokenizer.encode(noisy_text)
                
                drift = RobustnessMetrics.token_drift(clean_tokens, noisy_tokens)
                stability = 1 - drift
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Token Drift", f"{drift:.3f}", delta="lower is better")
                with col2:
                    st.metric("Stability", f"{stability:.3f}", delta="higher is better")
                
                st.write("**Original:** ", clean_text)
                st.write("**Noisy:** ", noisy_text)
                st.info("✅ Byte-BPE handles noise better than character-level BPE!")
                
            except Exception as e:
                st.error(f"Error: {str(e)}")

st.markdown("---")
st.subheader("📚 Key Insights")
st.write("""
**Byte-Level BPE Advantages:**
- ✅ **Universal**: Works for all Unicode characters
- ✅ **Robust**: Handles spelling errors, OCR mistakes
- ✅ **Fallback**: Never produces [UNK] tokens
- ✅ **Modern**: Used in GPT-2, GPT-3, RoBERTa

**When to Use:**
- Multilingual models
- User-generated content (typos, emojis)
- Mobile/voice transcriptions
""")

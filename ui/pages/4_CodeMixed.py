import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.codemixed import CodeMixedTokenizer, ScriptDetector
from backend.utils import DataLoader

st.set_page_config(page_title="Part 4: Code-Mixed", page_icon="🌍")

st.title("🌍 Part 4: Code-Mixed Tokenization")

st.write("""
Code-mixing occurs when speakers use multiple languages in the same text.
This is common in bilingual communities (Hinglish, Spanglish, etc.).
""")

st.subheader("🔤 Script Detection & Analysis")

test_text = st.text_area(
    "Enter code-mixed text",
    "Main Python seekh raha hoon aur NumPy bhi sikha hai",
    height=100
)

if st.button("Analyze Code-Mixing"):
    with st.spinner("Analyzing..."):
        try:
            datasets = DataLoader.create_sample_datasets()
            
            # Create tokenizer
            tokenizer = CodeMixedTokenizer(vocab_size=1000)
            tokenizer.fit(datasets['code_mixed'] * 3)
            
            # Analyze
            analysis = tokenizer.analyze_code_mixing(test_text)
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Scripts Detected", analysis['num_scripts'])
            with col2:
                st.metric("Is Code-Mixed", "Yes" if analysis['is_code_mixed'] else "No")
            with col3:
                st.metric("Fragmentation", f"{analysis['fragmentation_rate']:.2f}")
            with col4:
                st.metric("Total Tokens", analysis['num_tokens'])
            
            # Script distribution
            st.subheader("📊 Script Distribution")
            import pandas as pd
            script_df = pd.DataFrame(
                list(analysis['script_distribution'].items()),
                columns=['Script', 'Count']
            )
            st.bar_chart(script_df.set_index('Script'))
            
            # Visualization
            st.subheader("🔍 Word-Script Mapping")
            visualization = tokenizer.visualize_code_mixing(test_text)
            st.code(visualization, language="text")
            
            # Analysis
            st.subheader("📈 Tokenization Efficiency")
            words = test_text.split()
            tokens = tokenizer.encode(test_text)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Words", len(words))
            with col2:
                st.metric("Tokens", len(tokens))
            with col3:
                st.metric("Compression", f"{len(words) / len(tokens) * 100:.1f}%")
            
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")
st.subheader("👥 Script Examples")

col1, col2 = st.columns(2)

with col1:
    st.write("**Latin-Devanagari (Hinglish):**")
    st.code("""
Main      → Latin
Python    → Latin  
seekh     → Devanagari
raha      → Devanagari
hoon      → Devanagari
    """)

with col2:
    st.write("**Unicode Ranges:**")
    st.code("""
Latin:      U+0000-U+007F
Devanagari: U+0900-U+097F
Gurmukhi:   U+0A00-U+0A7F
Arabic:     U+0600-U+06FF
CJK:        U+4E00-U+9FFF
    """)

st.markdown("---")
st.subheader("💡 How It Works")
st.write("""
**Script-Aware Tokenization:**

1. **Script Detection**: Identify script of each character
2. **Grouping**: Group consecutive same-script characters
3. **Tokenization**: Tokenize each group separately
4. **Merging**: Combine tokens while preserving script boundaries

**Benefits:**
- ✅ Prevents harmful cross-script merges
- ✅ Maintains language semantic boundaries
- ✅ Better token quality
- ✅ Easier to debug and analyze

**Challenges:**
- Some characters (numbers, punctuation) are cross-script
- Handling transitional characters
- Performance trade-offs
""")

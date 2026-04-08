import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.bpe import BPETokenizer
from backend.analysis.explainer import TokenExplainer, TokenInvertibilityChecker
from backend.utils import DataLoader

st.set_page_config(page_title="Part 6: Explainability", page_icon="🔍")

st.title("🔍 Part 6: Explainable Tokenization")

st.write("""
Explainability helps us understand:
- Why was this word tokenized this way?
- Which tokens are important?
- Can we recover the original text?
- Where do merges help vs. hurt?
""")

st.subheader("⚙️ Interactive Tokenization Explorer")

test_text = st.text_input(
    "Enter text to explain",
    value="running",
    help="Short words work best for visualization"
)

if st.button("🔍 Explain"):
    with st.spinner("Analyzing..."):
        try:
            datasets = DataLoader.create_sample_datasets()
            
            # Train tokenizer
            tokenizer = BPETokenizer(vocab_size=1000)
            tokenizer.fit(datasets['english'])
            
            # Tokenize
            tokens = tokenizer.encode(test_text)
            token_strs = [tokenizer.id2token.get(t, '[UNK]') for t in tokens]
            
            st.markdown("## 📊 Tokenization Result")
            
            # Display tokens
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write("**Tokens:**")
                token_display = " + ".join([f"[{t}]" for t in token_strs])
                st.code(token_display, language="text")
            
            with col2:
                st.metric("Num Tokens", len(tokens))
            
            with col3:
                st.metric("Num Chars", len(test_text))
            
            # Invertibility analysis
            st.markdown("---")
            st.markdown("## 🔄 Invertibility Analysis")
            
            checker = TokenInvertibilityChecker()
            invert = checker.check_invertibility(test_text, tokenizer)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                status = "✅ YES" if invert['invertible'] else "❌ NO"
                st.metric("Invertible", status)
            
            with col2:
                st.metric("Compression", f"{invert['compression_ratio']:.2f}x")
            
            with col3:
                st.metric("Decoded Matches", "✅" if invert['exact_match'] else "⚠️")
            
            if not invert['exact_match']:
                st.warning(f"""
                Original: "{invert['original_text']}"
                Decoded:  "{invert['decoded_text']}"
                """)
            else:
                st.success("✅ Perfect reconstruction possible!")
            
            # Token merge history
            st.markdown("---")
            st.markdown("## 📜 Token Merge History")
            st.write("Click to expand each token and see how it was created through merges:")
            
            for token_id in tokens:
                token_str = tokenizer.id2token.get(token_id, '[UNK]')
                explanation = TokenExplainer.get_token_merge_history(tokenizer, token_id)
                
                with st.expander(f"Token: **{token_str}**"):
                    if explanation['merge_history']:
                        st.write("**Merge operations that created this token:**")
                        for i, h in enumerate(explanation['merge_history'][:5]):
                            st.write(f"{i+1}. Rank **{h['rank']}**: `{h['pair'][0]}` + `{h['pair'][1]}` → `{h['result']}`")
                        
                        if len(explanation['merge_history']) > 5:
                            st.write(f"... and {len(explanation['merge_history']) - 5} more merges")
                    else:
                        st.write("🔤 Primitive token (single character, no merges)")
            
            # Character to token mapping
            st.markdown("---")
            st.markdown("## 🔤 Character-to-Token Mapping")
            
            mapping = TokenExplainer.create_character_to_token_mapping(
                test_text, tokens, tokenizer.id2token
            )
            
            # Create visualization
            st.write("Each character is mapped to a token:")
            
            char_map_data = []
            for i, char in enumerate(test_text):
                if i < len(mapping['char_to_token_mapping']):
                    token_info = mapping['char_to_token_mapping'][i]
                    char_map_data.append({
                        'Char': char,
                        'Token ID': token_info['token_id'],
                        'Token': token_info['token_str']
                    })
            
            if char_map_data:
                import pandas as pd
                df = pd.DataFrame(char_map_data)
                st.table(df)
            
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")
st.subheader("📚 Understanding Explainability")
st.write("""
### Why Explainability Matters

Consider a model that misclassifies text. Without explainability:
- ❌ We don't know if it's a tokenization problem or model problem
- ❌ We waste time debugging the wrong component

With explainability:
- ✅ We can see exactly how text was tokenized
- ✅ We can trace token fusion decisions
- ✅ We can identify problematic merges

### Key Concepts

**Invertibility**: Can we perfectly recover the original text from tokens?
- Yes: Tokenization is lossless
- No: Information is lost somewhere

**Token Merge History**: Understanding why BPE made specific decisions
- Which character pairs were merged?
- In what order?
- Why was this merge chosen?

**Character Alignment**: Which characters belong to which tokens?
- Essential for debugging
- Important for aligning models with text
- Helps understand fragmentation

### Use Cases

1. **Debug Model Failures**
   - Text: "I love this!" 
   - Prediction: Negative sentiment ❌
   - Explanation: Emoji 😊 tokenized as 15 tokens, confusing model

2. **Optimize Vocabulary**
   - Identify frequently merged pairs
   - Identify never-used merges
   - Rebalance vocabulary

3. **Fairness Auditing**
   - Do all languages fragment equally?
   - Are some characters over-represented?

4. **Research**
   - Understand what BPE learns
   - Compare merge strategies
   - Validate assumptions
""")

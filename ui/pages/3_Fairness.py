import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.bpe import BPETokenizer
from backend.analysis.fairness import FairnessAnalyzer
from backend.utils import DataLoader

st.set_page_config(page_title="Part 3: Fairness", page_icon="⚖️")

st.title("⚖️ Part 3: Fairness & Bias Analysis")

st.write("""
Tokenizers trained on English perform much worse on other languages.
This creates **bias** that disadvantages speakers of minority languages.
""")

st.subheader("🔬 Multilingual Fairness Evaluation")

select_langs = st.multiselect(
    "Select languages to evaluate",
    ["English", "Hinglish"],
    default=["English", "Hinglish"]
)

if st.button("📊 Analyze Fairness"):
    with st.spinner("Analyzing across languages..."):
        try:
            datasets = DataLoader.create_sample_datasets()
            
            # Prepare training text
            training_text = datasets['english'] + datasets['code_mixed']
            
            # Create tokenizer
            tokenizer = BPETokenizer(vocab_size=2000)
            tokenizer.fit(training_text)
            
            # Prepare group texts
            group_texts = {}
            if "English" in select_langs:
                group_texts['English'] = datasets['english'][:150]
            if "Hinglish" in select_langs:
                group_texts['Hinglish'] = datasets['code_mixed'][:150]
            
            # Analyze
            analyzer = FairnessAnalyzer()
            results = analyzer.evaluate_multilingual_fairness(tokenizer, group_texts)
            
            # Display metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Fairness Score", f"{results['fairness_score']:.3f}", delta="1.0 = Perfect")
            with col2:
                st.metric("OOV Disparity", f"{results['oov_disparity_ratio']:.2f}x", delta="1.0 = Fair")
            with col3:
                st.metric("Parity Disparity", f"{results['parity_disparity_ratio']:.2f}x")
            with col4:
                st.metric("Languages", len(group_texts))
            
            # OOV Rates
            st.subheader("📈 Out-of-Vocabulary Rates")
            oov_data = []
            for group, oov in results['oov_rates'].items():
                oov_data.append({
                    'Group': group,
                    'OOV Rate': f"{oov*100:.2f}%",
                    'Value': oov
                })
            
            import pandas as pd
            df = pd.DataFrame(oov_data)
            st.bar_chart(df.set_index('Group')['Value'])
            
            # Token parity
            st.subheader("📊 Tokens per Word")
            parity_data = []
            for group, ratio in results['token_parity'].items():
                parity_data.append({'Group': group, 'Ratio': ratio})
            
            import pandas as pd
            df_parity = pd.DataFrame(parity_data)
            st.bar_chart(df_parity.set_index('Group'))
            
            # Recommendations
            issues = analyzer.identify_underrepresented_groups(results)
            
            if issues['recommendations']:
                st.warning("⚠️ Fairness Issues Detected")
                for rec in issues['recommendations']:
                    st.write(f"**{rec['issue']}**")
                    st.write(f"- Affected groups: {', '.join(rec['affected_groups'])}")
                    st.write(f"- Severity: {rec['severity'].upper()}")
                    st.write("**Mitigation strategies:**")
                    for mit in rec['mitigation']:
                        st.write(f"  - {mit}")
            else:
                st.success("✅ Tokenizer appears fair across groups!")
                
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")
st.subheader("📚 Understanding Fairness")
st.write("""
**The Fairness Problem:**
- English: "hello" → 1 token
- Hindi: "नमस्ते" → 8-10 tokens!

This creates **cascading problems**:
1. Longer sequences → Slower inference
2. More tokens → More compute
3. Language bias → Model works better for English

**Our Metrics:**
- **OOV Rate**: % of unknown tokens per language
- **Disparity Ratio**: max(OOV) / min(OOV)
- **Fairness Score**: Combined fairness metric (0-1)

**Solutions:**
1. Language-specific vocabularies
2. Balanced vocabulary allocation  
3. Byte-level fallback
4. Post-hoc rebalancing
""")

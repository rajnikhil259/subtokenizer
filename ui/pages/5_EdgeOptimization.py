import streamlit as st
import sys
sys.path.insert(0, '/subtokenizer')

from backend.tokenizers.edge_optimized import EdgeOptimizedTokenizer
from backend.utils import DataLoader

st.set_page_config(page_title="Part 5: Edge Optimization", page_icon="⚡")

st.title("⚡ Part 5: Edge Device Optimization")

st.write("""
Edge devices (phones, IoT, smartwatches) have severe constraints:
- Limited memory (1-4 GB RAM)
- Limited storage (100 KB - 10 MB for entire model)
- Slower CPUs, no GPU
- Battery constraints

This requires aggressive optimization!
""")

st.subheader("🎯 Optimize for Your Target Device")

vocab_size = st.slider(
    "Target Vocabulary Size",
    256, 16384, 4096, 256,
    help="Smaller = less memory, less accurate"
)

device_type = st.radio(
    "Target Device",
    ["Smartwatch (50 KB)", "Mid-range Phone (100 KB)", "High-end Phone (500 KB)"]
)

# Get device budget
device_budgets = {
    "Smartwatch (50 KB)": 50,
    "Mid-range Phone (100 KB)": 100,
    "High-end Phone (500 KB)": 500
}
device_budget_kb = device_budgets[device_type]

if st.button("⚡ Optimize & Benchmark"):
    with st.spinner("Training and optimizing..."):
        try:
            datasets = DataLoader.create_sample_datasets()
            
            # Train tokenizer
            tokenizer = EdgeOptimizedTokenizer(vocab_size=vocab_size)
            tokenizer.fit(datasets['english'])
            
            # Get memory footprint
            memory = tokenizer.get_memory_footprint()
            
            # Benchmark
            test_text = datasets['english'][:200]
            benchmark = tokenizer.benchmark_encoding_speed(test_text, iterations=50)
            
            # Display results
            st.markdown("## 📊 Results")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Memory", f"{memory['total_kb']:.1f} KB")
            with col2:
                fits = "✅" if memory['total_kb'] < device_budget_kb else "❌"
                st.metric("Fits Device", fits, help=f"Budget: {device_budget_kb} KB")
            with col3:
                st.metric("Latency", f"{benchmark['avg_latency_ms']:.4f} ms")
            with col4:
                st.metric("Throughput", f"{benchmark['throughput_tokens_per_sec']:.0f} tok/s")
            
            # Detailed breakdown
            st.subheader("💾 Memory Breakdown")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("""
                **Memory Usage:**
                """)
                st.json({
                    "Vocabulary": f"{memory['vocabulary']} bytes",
                    "Merges": f"{memory['merges']} bytes",
                    "Trie Structure": f"{memory['trie']} bytes",
                    "**Total**": f"**{memory['total_kb']:.1f} KB**"
                })
            
            with col2:
                st.write("""
                **Performance:**
                """)
                st.json({
                    "Avg Latency": f"{benchmark['avg_latency_ms']:.4f} ms",
                    "Throughput": f"{benchmark['throughput_tokens_per_sec']:.0f} tok/s",
                    "Per-Word": f"{benchmark['avg_latency_per_word_ms']:.4f} ms",
                    "Words/Second": f"{benchmark['throughput_words_per_sec']:.0f}"
                })
            
            # Device compatibility
            st.subheader("🎯 Device Compatibility")
            
            devices = {
                "Smartwatch": 50,
                "Smart Ring": 30,
                "Basic Phone": 100,
                "Mid-range Phone": 500,
                "Modern Phone": 2000,
            }
            
            compatibility = []
            for device, budget in devices.items():
                fits = memory['total_kb'] < budget
                status = "✅ Fits" if fits else "❌ Too Large"
                compatibility.append({
                    'Device': device,
                    'Budget': f"{budget} KB",
                    'Status': status
                })
            
            import pandas as pd
            df = pd.DataFrame(compatibility)
            st.table(df)
            
            # Recommendations
            st.markdown("---")
            st.subheader("💡 Optimization Recommendations")
            
            if memory['total_kb'] > device_budget_kb:
                st.warning(f"""
                ⚠️ **Tokenizer is too large for {device_type}**
                
                Suggestions:
                1. Reduce vocabulary size (currently {vocab_size})
                2. Use byte-level fallback instead of full merges
                3. Compress merge operations
                4. Consider language-specific tokenizer
                """)
            else:
                savings_pct = ((device_budget_kb - memory['total_kb']) / device_budget_kb) * 100
                st.success(f"""
                ✅ **Tokenizer fits on device!**
                
                Memory available: {savings_pct:.1f}%
                
                You can:
                1. Increase vocabulary for better accuracy
                2. Add language-specific optimizations
                3. Embed in larger model
                """)
            
        except Exception as e:
            st.error(f"Error: {str(e)}")

st.markdown("---")
st.subheader("📚 Optimization Strategies")
st.write("""
**1. Vocabulary Reduction**
- Full: 50K vocab = 500 KB
- Optimized: 4K vocab = 50 KB
- Trade-off: Less compression, but acceptable

**2. Trie-Based Lookup**
- Replaces hashmap with Trie structure
- Saves ~70% memory for lookup
- Only slightly slower

**3. Quantization**
- 32-bit → 16-bit token IDs
- Saves 50% space
- All text fits in 2 bytes / token

**4. Lazy Loading**
- Load vocab sections on demand
- Never load unused merge operations
- Significant memory savings

**5. Batch Processing**
- Process multiple texts together
- Amortize initialization cost
- Better throughput
""")

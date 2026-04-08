"""
Visualization Module
Create interactive plots and graphs using Plotly
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List, Tuple
import json


class Visualizer:
    """Create publication-quality interactive visualizations."""
    
    @staticmethod
    def plot_metrics_comparison(results_dict: Dict) -> go.Figure:
        """
        Compare BPE performance across different vocab sizes.
        
        Args:
            results_dict: {vocab_size: {metrics: {...}, ...}, ...}
            
        Returns:
            Plotly figure
        """
        vocab_sizes = []
        compression_ratios = []
        tokens_per_word = []
        oov_rates = []
        latencies = []
        
        for vocab_size_str, results in sorted(results_dict.items(), 
                                             key=lambda x: int(x[0])):
            vocab_sizes.append(int(vocab_size_str))
            metrics = results['metrics']
            compression_ratios.append(metrics['compression_ratio'])
            tokens_per_word.append(metrics['avg_tokens_per_word'])
            oov_rates.append(metrics['oov_rate'])
            latencies.append(metrics['latency_ms'])
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Compression Ratio vs Vocab Size',
                'Avg Tokens per Word vs Vocab Size',
                'OOV Rate vs Vocab Size',
                'Tokenization Latency vs Vocab Size'
            ),
            specs=[[{'type': 'scatter'}, {'type': 'scatter'}],
                   [{'type': 'scatter'}, {'type': 'scatter'}]]
        )
        
        # Compression ratio
        fig.add_trace(
            go.Scatter(x=vocab_sizes, y=compression_ratios,
                      mode='lines+markers',
                      name='Compression Ratio',
                      line=dict(color='#0066CC', width=3),
                      marker=dict(size=8)),
            row=1, col=1
        )
        
        # Tokens per word
        fig.add_trace(
            go.Scatter(x=vocab_sizes, y=tokens_per_word,
                      mode='lines+markers',
                      name='Tokens/Word',
                      line=dict(color='#00CC66', width=3),
                      marker=dict(size=8)),
            row=1, col=2
        )
        
        # OOV rate
        fig.add_trace(
            go.Scatter(x=vocab_sizes, y=oov_rates,
                      mode='lines+markers',
                      name='OOV Rate',
                      line=dict(color='#CC0000', width=3),
                      marker=dict(size=8)),
            row=2, col=1
        )
        
        # Latency
        fig.add_trace(
            go.Scatter(x=vocab_sizes, y=latencies,
                      mode='lines+markers',
                      name='Latency (ms)',
                      line=dict(color='#FF6600', width=3),
                      marker=dict(size=8)),
            row=2, col=2
        )
        
        # Update layout
        fig.update_xaxes(title_text='Vocabulary Size', row=1, col=1)
        fig.update_xaxes(title_text='Vocabulary Size', row=1, col=2)
        fig.update_xaxes(title_text='Vocabulary Size', row=2, col=1)
        fig.update_xaxes(title_text='Vocabulary Size', row=2, col=2)
        
        fig.update_yaxes(title_text='Ratio', row=1, col=1)
        fig.update_yaxes(title_text='Tokens/Word', row=1, col=2)
        fig.update_yaxes(title_text='Rate', row=2, col=1)
        fig.update_yaxes(title_text='Milliseconds', row=2, col=2)
        
        fig.update_layout(
            height=800,
            title_text='BPE Tokenizer Evaluation Metrics',
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def plot_vocab_distribution(results_dict: Dict) -> go.Figure:
        """
        Visualize vocabulary composition.
        """
        data = []
        
        for vocab_size_str, results in sorted(results_dict.items(), 
                                             key=lambda x: int(x[0])):
            vocab_analysis = results['vocab_analysis']
            data.append({
                'Vocab Size': int(vocab_size_str),
                'Avg Token Length': vocab_analysis['avg_token_length'],
                'Max Token Length': vocab_analysis['max_token_length'],
            })
        
        df = pd.DataFrame(data)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=df['Vocab Size'],
            y=df['Avg Token Length'],
            mode='lines+markers',
            name='Avg Token Length',
            line=dict(color='#0066CC'),
            marker=dict(size=10)
        ))
        
        fig.add_trace(go.Scatter(
            x=df['Vocab Size'],
            y=df['Max Token Length'],
            mode='lines+markers',
            name='Max Token Length',
            line=dict(color='#CC0000'),
            marker=dict(size=10)
        ))
        
        fig.update_layout(
            title='Token Length Statistics',
            xaxis_title='Vocabulary Size',
            yaxis_title='Length (characters)',
            height=500,
            hovermode='x unified',
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_merge_operations(top_merges: List[Dict]) -> go.Figure:
        """
        Visualize top learned merge operations.
        """
        df = pd.DataFrame([
            {
                'Rank': m['rank'],
                'Merge': f"{m['pair'][0]}+{m['pair'][1]} → {m['merged_token']}",
                'Token': m['merged_token']
            }
            for m in top_merges[:15]
        ])
        
        fig = go.Figure(data=[
            go.Bar(
                x=df['Merge'],
                y=df['Rank'],
                marker_color='#0066CC',
                text=df['Token'],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title='Top BPE Merge Operations',
            xaxis_title='Merge Operation',
            yaxis_title='Rank (lower = earlier)',
            height=500,
            template='plotly_white',
            showlegend=False
        )
        
        fig.update_xaxes(tickangle=-45)
        
        return fig
    
    @staticmethod
    def plot_token_frequency(results: Dict) -> go.Figure:
        """
        Visualize most common tokens in text.
        """
        token_freq = results['token_frequency']['top_tokens']
        
        df = pd.DataFrame([
            {
                'Token': t['token'],
                'Frequency': t['frequency'],
                'Percentage': t['percentage']
            }
            for t in token_freq
        ])
        
        fig = go.Figure(data=[
            go.Bar(
                x=df['Token'],
                y=df['Frequency'],
                marker_color='#00CC66',
                text=df['Percentage'].round(1),
                texttemplate='%{text:.1f}%',
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title='Most Frequent Tokens in Text',
            xaxis_title='Token',
            yaxis_title='Frequency',
            height=500,
            template='plotly_white',
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def plot_compression_curve(results_dict: Dict) -> go.Figure:
        """
        Show compression gains as vocab size increases.
        """
        vocab_sizes = []
        compression_ratios = []
        
        for vocab_size_str, results in sorted(results_dict.items(), 
                                             key=lambda x: int(x[0])):
            vocab_sizes.append(int(vocab_size_str))
            compression_ratios.append(results['metrics']['compression_ratio'])
        
        # Calculate compression gain
        base_compression = compression_ratios[0]
        compression_gains = [(c / base_compression - 1) * 100 for c in compression_ratios]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=vocab_sizes,
            y=compression_ratios,
            mode='lines+markers',
            name='Compression Ratio',
            yaxis='y',
            line=dict(color='#0066CC', width=3),
            marker=dict(size=10)
        ))
        
        fig.add_trace(go.Scatter(
            x=vocab_sizes,
            y=compression_gains,
            mode='lines+markers',
            name='Improvement vs Min (%)',
            yaxis='y2',
            line=dict(color='#CC0000', width=3),
            marker=dict(size=10)
        ))
        
        fig.update_layout(
            title='Compression Gains with Larger Vocabulary',
            xaxis_title='Vocabulary Size',
            yaxis=dict(title='Compression Ratio', side='left'),
            yaxis2=dict(title='Improvement (%)', overlaying='y', side='right'),
            height=500,
            hovermode='x unified',
            template='plotly_white'
        )
        
        return fig


class StylingHelper:
    """Helper functions for consistent styling."""
    
    # Color palette
    COLORS = {
        'primary': '#0066CC',
        'success': '#00CC66',
        'danger': '#CC0000',
        'warning': '#FF6600',
        'info': '#0099CC',
        'secondary': '#6600CC'
    }
    
    PLOT_TEMPLATE = 'plotly_white'
    
    @staticmethod
    def get_color(key: str) -> str:
        """Get color by semantic name."""
        return StylingHelper.COLORS.get(key, '#0066CC')

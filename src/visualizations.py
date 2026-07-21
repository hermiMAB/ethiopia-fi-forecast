import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')

def plot_temporal_coverage(df, time_col, category_col):
    """Plot temporal coverage (scatter plot of indicators over time)."""
    fig, ax = plt.subplots(figsize=(10, 6))
    plot_df = df.dropna(subset=[time_col]).copy()
    
    sns.scatterplot(data=plot_df, x=time_col, y=category_col, hue='pillar', s=100, ax=ax)
    ax.set_title("Temporal Coverage by Indicator")
    ax.set_xlabel("Date")
    ax.set_ylabel("Indicator Code")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    return fig

def plot_trend(df, time_col, val_col, title, ylabel, ylim=None):
    """Reusable line plot function for trends."""
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.lineplot(data=df, x=time_col, y=val_col, marker='o', linewidth=3, ax=ax)
    
    for _, row in df.iterrows():
        offset = row[val_col] * 0.05
        ax.text(row[time_col], row[val_col] + offset, 
                f"{row[val_col]:.1f}", ha='center', va='bottom', fontweight='bold')
                
    ax.set_title(title, pad=15)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Time")
    if ylim:
        ax.set_ylim(ylim)
    plt.tight_layout()
    return fig

def plot_events_timeline(trend_df, events_df, time_col, val_col, event_time_col, event_label_col):
    """Overlay events on top of an existing trend."""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    sns.lineplot(data=trend_df, x=time_col, y=val_col, marker='o', linewidth=3, ax=ax, label='Trend')
    
    events_plot = events_df.dropna(subset=[event_time_col]).copy()
    for _, row in events_plot.iterrows():
        event_time = row[event_time_col]
        ax.axvline(x=event_time, color='red', linestyle='--', alpha=0.5)
        ax.text(event_time, ax.get_ylim()[1]*0.9, row[event_label_col], 
                rotation=90, color='darkred', fontsize=9)
            
    ax.set_title("Indicators Intersecting with Major Ecosystem Events", pad=20)
    plt.legend()
    plt.tight_layout()
    return fig
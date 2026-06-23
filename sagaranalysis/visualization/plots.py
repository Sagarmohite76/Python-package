import base64
from io import BytesIO
from typing import Dict, Any, List, Optional
import logging
import warnings

# Suppress matplotlib font lookup warnings on systems missing the specified fonts
logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)
warnings.filterwarnings("ignore", message=".*findfont.*")

import matplotlib
# Use the non-interactive Agg backend to avoid GUI/thread errors in scripts or notebooks
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Configure premium aesthetic defaults
sns.set_theme(style="white")
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "Helvetica Neue", "Arial", "sans-serif"],
    "axes.edgecolor": "#E2E8F0",
    "axes.labelcolor": "#475569",
    "text.color": "#1E293B",
    "xtick.color": "#64748B",
    "ytick.color": "#64748B",
    "grid.color": "#F1F5F9",
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
})

PRIMARY_COLOR = "#4F46E5"  # Indigo
SECONDARY_COLOR = "#0D9488"  # Teal
ACCENT_COLOR = "#E11D48"  # Rose/Red
MUTED_COLOR = "#94A3B8"  # Slate
PALETTE = [PRIMARY_COLOR, SECONDARY_COLOR, ACCENT_COLOR, "#7C3AED", "#EA580C", "#06B6D4"]

def fig_to_base64(fig: plt.Figure) -> str:
    """
    Converts a matplotlib figure into a base64 encoded PNG data URI.
    """
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    buf.seek(0)
    img_str = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return f"data:image/png;base64,{img_str}"


def plot_missing_values(df: pd.DataFrame) -> Optional[str]:
    """
    Generates a missingness bar chart. Returns None if there are no missing values.
    """
    null_counts = df.isnull().sum()
    null_counts = null_counts[null_counts > 0].sort_values(ascending=False)
    
    if null_counts.empty:
        return None

    null_pct = (null_counts / len(df)) * 100
    
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(
        x=null_pct.values,
        y=null_pct.index,
        ax=ax,
        color=ACCENT_COLOR,
        alpha=0.85,
        edgecolor="#B91C1C",
        linewidth=1
    )
    
    ax.set_title("Missing Values Percentage by Column", fontsize=14, pad=15, weight="bold", color="#0F172A")
    ax.set_xlabel("Percentage Missing (%)", fontsize=11, labelpad=10)
    ax.set_xlim(0, 100)
    ax.grid(axis="x", linestyle="--", alpha=0.7)
    
    # Annotate bars with actual counts
    for i, p in enumerate(ax.patches):
        width = p.get_width()
        col_name = null_pct.index[i]
        count = null_counts[col_name]
        ax.text(
            width + 2,
            p.get_y() + p.get_height() / 2,
            f"{width:.1f}% ({count} rows)",
            va="center",
            ha="left",
            fontsize=9,
            color="#334155",
            weight="semibold"
        )

    sns.despine(left=True, bottom=True)
    fig.tight_layout()
    return fig_to_base64(fig)


def plot_numerical_distribution(series: pd.Series, col_name: str) -> str:
    """
    Generates a combined histogram (with KDE) and boxplot side-by-side.
    """
    clean_series = series.dropna()
    if clean_series.empty:
        # Return empty state figure if no data
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.text(0.5, 0.5, "No numeric data available", ha='center', va='center')
        ax.axis('off')
        return fig_to_base64(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [1.8, 1]})
    
    # 1. Histogram with KDE
    sns.histplot(
        clean_series,
        kde=True,
        ax=axes[0],
        color=PRIMARY_COLOR,
        stat="density",
        alpha=0.6,
        linewidth=1.5,
        edgecolor="#FFFFFF"
    )
    axes[0].set_title(f"Density Plot: {col_name}", fontsize=12, pad=10, weight="semibold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Density")
    axes[0].grid(linestyle="--", alpha=0.5)

    # 2. Boxplot
    sns.boxplot(
        y=clean_series,
        ax=axes[1],
        color=SECONDARY_COLOR,
        width=0.4,
        flierprops={"markerfacecolor": ACCENT_COLOR, "markeredgecolor": "none", "markersize": 5, "alpha": 0.6}
    )
    axes[1].set_title(f"Box Plot: {col_name}", fontsize=12, pad=10, weight="semibold")
    axes[1].set_ylabel("")
    axes[1].grid(linestyle="--", alpha=0.5)

    sns.despine()
    fig.tight_layout()
    return fig_to_base64(fig)


def plot_categorical_frequency(series: pd.Series, col_name: str) -> str:
    """
    Generates a horizontal bar chart of the top 10 categories.
    """
    clean_series = series.dropna().astype(str)
    if clean_series.empty:
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.text(0.5, 0.5, "No categorical data available", ha='center', va='center')
        ax.axis('off')
        return fig_to_base64(fig)

    counts = clean_series.value_counts().head(10)
    
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(
        x=counts.values,
        y=counts.index,
        ax=ax,
        hue=counts.index,
        legend=False,
        palette="viridis",
        alpha=0.85,
        linewidth=1.2,
        edgecolor="#FFFFFF"
    )
    
    ax.set_title(f"Top {len(counts)} Frequency: {col_name}", fontsize=12, pad=10, weight="semibold")
    ax.set_xlabel("Count")
    ax.set_ylabel("")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    
    # Annotate bars
    total = len(clean_series)
    for i, p in enumerate(ax.patches):
        width = p.get_width()
        pct = (width / total) * 100
        ax.text(
            width + (max(counts.values) * 0.01),
            p.get_y() + p.get_height() / 2,
            f"{int(width)} ({pct:.1f}%)",
            va="center",
            ha="left",
            fontsize=9,
            color="#475569"
        )

    sns.despine(left=True, bottom=True)
    fig.tight_layout()
    return fig_to_base64(fig)


def plot_correlation_heatmap(df: pd.DataFrame) -> Optional[str]:
    """
    Generates a Pearson correlation heatmap for numerical columns.
    """
    num_cols = df.select_dtypes(include=[np.number])
    # Drop binary columns with 2 or fewer unique values for cleaner correlations
    valid_cols = [col for col in num_cols.columns if df[col].nunique() > 2]
    
    if len(valid_cols) < 2:
        return None

    corr_df = df[valid_cols].corr().fillna(0.0)
    
    # Set up mask to draw only lower triangle
    mask = np.triu(np.ones_like(corr_df, dtype=bool))
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    cmap = sns.diverging_palette(230, 20, as_cmap=True)
    
    sns.heatmap(
        corr_df,
        mask=mask,
        cmap=cmap,
        vmax=1.0,
        vmin=-1.0,
        center=0,
        square=True,
        linewidths=.5,
        cbar_kws={"shrink": .8, "label": "Pearson Correlation Coefficient"},
        annot=len(valid_cols) <= 12,
        fmt=".2f",
        annot_kws={"size": 9, "weight": "medium"},
        ax=ax
    )
    
    ax.set_title("Numerical Feature Correlations", fontsize=14, pad=15, weight="bold", color="#0F172A")
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    fig.tight_layout()
    return fig_to_base64(fig)


def plot_target_relationship(df: pd.DataFrame, col: str, target: str, target_type: str) -> str:
    """
    Generates relationship charts between a feature column and the target.
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    
    # 1. Target is numeric, feature is numeric -> Scatter Plot + Regression Line
    if target_type == "numeric" and pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
        sns.regplot(
            data=df.dropna(subset=[col, target]),
            x=col,
            y=target,
            ax=ax,
            scatter_kws={"color": PRIMARY_COLOR, "alpha": 0.4, "s": 30},
            line_kws={"color": ACCENT_COLOR, "linewidth": 2}
        )
        ax.set_title(f"{target} vs {col} (Scatter + Trend)", fontsize=11, weight="semibold")
        ax.set_xlabel(col)
        ax.set_ylabel(target)
        ax.grid(linestyle="--", alpha=0.5)

    # 2. Target is categorical, feature is numeric -> Grouped Boxplot
    elif target_type == "categorical" and pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
        sns.boxplot(
            data=df.dropna(subset=[col, target]),
            x=target,
            y=col,
            ax=ax,
            hue=target,
            legend=False,
            palette="Set2",
            width=0.5
        )
        ax.set_title(f"Distribution of {col} by {target} class", fontsize=11, weight="semibold")
        ax.set_xlabel(target)
        ax.set_ylabel(col)
        ax.grid(linestyle="--", alpha=0.5)

    # 3. Target is categorical, feature is categorical -> Grouped Countplot
    else:
        # Keep top categories to avoid massive unreadable charts
        top_cats = df[col].value_counts().head(5).index
        filtered_df = df[df[col].isin(top_cats)].dropna(subset=[col, target])
        
        sns.countplot(
            data=filtered_df,
            x=col,
            hue=target,
            ax=ax,
            palette="Set2"
        )
        ax.set_title(f"Frequency of {col} (Top 5) by {target} Class", fontsize=11, weight="semibold")
        ax.set_xlabel(col)
        ax.set_ylabel("Count")
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.legend(title=target)

    sns.despine()
    fig.tight_layout()
    return fig_to_base64(fig)

import streamlit as st
import pandas as pd


def format_number(value):
    """Format numeric values with comma separators."""

    if pd.isna(value):
        return "-"

    return f"{value:,.0f}"


def show_metric(label, value, help_text=None):
    """Display a single metric."""

    st.metric(
        label=label,
        value=value,
        help=help_text
    )


def render_metrics(metrics, columns=4):
    """Display multiple metrics in columns."""

    metric_columns = st.columns(columns)

    for index, metric in enumerate(metrics):

        with metric_columns[index]:
            show_metric(
                label=metric["label"],
                value=metric["value"],
                help_text=metric.get("help")
            )
import streamlit as st
import pandas as pd


def show_empty_message(df, message="No records available."):

    if df is None or df.empty:
        st.info(message)
        return True

    return False


def render_table(
    df,
    columns=None,
    sort_by=None,
    ascending=False,
    height=None
):

    if show_empty_message(df):
        return

    display_df = df.copy()

    # Select only the requested columns.
    if columns:

        available_columns = [
            column
            for column in columns
            if column in display_df.columns
        ]

        display_df = display_df[available_columns]

    # Sort the table if the column exists.
    if sort_by and sort_by in display_df.columns:

        display_df = display_df.sort_values(
            by=sort_by,
            ascending=ascending
        )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=height
    )


def render_searchable_table(
    df,
    columns=None,
    search_column="player",
    label="Search player",
    placeholder="Enter player name..."
):

    if show_empty_message(df):
        return

    search = st.text_input(
        label,
        placeholder=placeholder
    )

    display_df = df.copy()

    if search and search_column in display_df.columns:

        display_df = display_df[
            display_df[search_column]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False
            )
        ]

    
def render_table(df, columns=None, sort_by=None, ascending=False, height=None):

    if show_empty_message(df):
        return

    display_df = df.copy()

    if columns:
        available_columns = [
            column for column in columns
            if column in display_df.columns
        ]
        display_df = display_df[available_columns]

    if sort_by and sort_by in display_df.columns:
        display_df = display_df.sort_values(
            by=sort_by,
            ascending=ascending
        )

    # Build dataframe arguments
    table_options = {
        "use_container_width": True,
        "hide_index": True
    }

    # Only pass height when a valid value is provided
    if height is not None:
        table_options["height"] = height

    st.dataframe(display_df, **table_options)

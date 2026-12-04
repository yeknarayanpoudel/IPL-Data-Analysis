import streamlit as st
import plotly.express as px


def render_bar_chart(
    df,
    x,
    y,
    title=None,
    color=None,
    color_scale="Blues",
    orientation="h",
    height=420,
    hover_data=None,
    x_title=None,
    y_title=None
):

    if df is None or df.empty:
        st.info("No data available for this chart.")
        return

    fig = px.bar(
        df,
        x=x,
        y=y,
        orientation=orientation,
        color=color,
        color_continuous_scale=color_scale,
        hover_data=hover_data,
        title=title
    )

    fig.update_layout(
        height=height,
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title=x_title or x.replace("_", " ").title(),
        yaxis_title=y_title or "",
        title_x=0,
        margin=dict(l=10, r=10, t=50, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial, sans-serif",
            color="#334155"
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#EEF2F7",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=False,
        zeroline=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def render_line_chart(
    df,
    x,
    y,
    title=None,
    color=None,
    height=420
):

    if df is None or df.empty:
        st.info("No data available for this chart.")
        return

    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        markers=True
    )

    fig.update_layout(
        height=height,
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(
            family="Arial, sans-serif",
            color="#334155"
        ),
        margin=dict(l=10, r=10, t=50, b=10)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def render_pie_chart(
    df,
    names,
    values,
    title=None,
    height=420
):

    if df is None or df.empty:
        st.info("No data available for this chart.")
        return

    fig = px.pie(
        df,
        names=names,
        values=values,
        title=title,
        hole=0.45
    )

    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        font=dict(
            family="Arial, sans-serif",
            color="#334155"
        ),
        margin=dict(l=10, r=10, t=50, b=10)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
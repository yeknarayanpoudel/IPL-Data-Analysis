
import streamlit as st

PAGES = ["Overview", "Batting", "Bowling", "Teams", "Matches"]


def render_navbar():

    # Initialize active page
    if "active_page" not in st.session_state:
        st.session_state.active_page = "Overview"

    # Main navigation container
    with st.container(key="ipl_main_top_nav"):

        left, right = st.columns(
            [1.5, 5],
            vertical_alignment="center"
        )

        # Brand section
        with left:
            st.markdown(
                """
                <div class="brand-area">
                    <div class="brand-title">🏏 IPL Analytics</div>
                    <div class="brand-subtitle">
                        INDIAN PREMIER LEAGUE · 2026
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # Navigation buttons
        with right:
            nav_columns = st.columns(5)

            for index, page in enumerate(PAGES):

                with nav_columns[index]:

                    is_active = (
                        st.session_state.active_page == page
                    )

                    if st.button(
                        page,
                        key=f"ipl_nav_{page.lower()}",
                        type="primary" if is_active else "tertiary",
                        use_container_width=True
                    ):
                        st.session_state.active_page = page
                        st.rerun()

    return st.session_state.active_page

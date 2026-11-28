import streamlit as st


def inject_custom_css() -> None:
    """Apply clean corporate styling, tighter spacing, and elevated metric cards."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        .biq-hero {
            background: linear-gradient(135deg, #132F4C 0%, #1F4E78 100%);
            color: #FFFFFF;
            padding: 1.5rem 1.75rem;
            border-radius: 12px;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 14px rgba(19, 47, 76, 0.14);
        }
        .biq-hero-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
        }
        .biq-hero h1 {
            margin: 0;
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .biq-badge {
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.28);
            color: #FFFFFF;
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            white-space: nowrap;
        }
        .biq-hero p {
            margin: 0.45rem 0 0 0;
            color: #DCE8F5;
            font-size: 0.96rem;
        }
        div[data-testid="stMetric"] {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.85rem 1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        }
        button[data-baseweb="tab"] {
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero_banner(status_label: str) -> None:
    """Render the branded BarterIQ executive header banner."""
    st.markdown(
        f"""
        <div class="biq-hero">
            <div class="biq-hero-top">
                <h1>BarterIQ</h1>
                <span class="biq-badge">{status_label}</span>
            </div>
            <p>
                Procurement document automation — extract, cross-validate, review,
                and populate Current Year Cost Sheets with full audit traceability.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

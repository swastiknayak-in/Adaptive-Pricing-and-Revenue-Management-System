import streamlit as st


def show_login_page():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Lato:wght@300;400;700&display=swap');

    .login-container {
        max-width: 500px;
        margin: 0 auto;
        padding: 3rem;
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border-radius: 20px;
        box-shadow: 0 25px 60px rgba(0,0,0,0.4);
        border: 1px solid rgba(255,215,0,0.2);
    }

    .hotel-logo {
        text-align: center;
        margin-bottom: 2rem;
    }

    .hotel-name {
        font-family: 'Playfair Display', serif;
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #FFD700, #FFA500);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .hotel-tagline {
        font-family: 'Lato', sans-serif;
        font-size: 0.9rem;
        color: #aaa;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-top: 0.5rem;
    }

    .role-card {
        border: 2px solid transparent;
        border-radius: 12px;
        padding: 1.5rem;
        cursor: pointer;
        transition: all 0.3s;
        background: rgba(255,255,255,0.05);
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center; padding: 2rem 0 1rem">
            <div style="font-size: 4rem">🏨</div>
            <div style="font-family: 'Playfair Display', serif; font-size: 2.8rem; font-weight: 700;
                        background: linear-gradient(135deg, #FFD700, #FFA500);
                        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                        background-clip: text;">Grand Azure</div>
            <div style="font-family: 'Lato', sans-serif; color: #888; letter-spacing: 4px;
                        font-size: 0.85rem; margin-top: 0.3rem; text-transform: uppercase;">
                Adaptive Pricing & Revenue Management
            </div>
            <hr style="border: 1px solid rgba(255,215,0,0.3); margin: 1.5rem 0">
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 👤 Select Your Role")
        role = st.radio(
            "Login as:",
            ["🛎️ Customer — Book a Room", "📊 Manager — View Analytics"],
            index=0,
            label_visibility="collapsed"
        )

        if st.button("✨ Enter Portal", use_container_width=True, type="primary"):
            if "Customer" in role:
                st.session_state['role'] = 'customer'
            else:
                st.session_state['role'] = 'manager'
            st.session_state['logged_in'] = True
            st.rerun()

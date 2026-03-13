import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pricing_engine import ROOM_BASE_PRICES, build_feature_row, forecast_revenue
from core.demand_engine import compute_demand_score, apply_dynamic_pricing

PALETTE = {
    'gold': '#FFD700',
    'gold_light': '#FFF176',
    'blue': '#0f3460',
    'teal': '#00BCD4',
    'green': '#4CAF50',
    'orange': '#FF9800',
    'red': '#F44336',
    'bg': '#0d1117',
    'card': '#161b22'
}


def load_bookings():
    path = "storage/bookings.csv"
    if os.path.exists(path):
        df = pd.read_csv(path)
        if not df.empty:
            return df
    # Generate synthetic bookings for demo
    np.random.seed(42)
    n = 300
    months = np.random.randint(1, 13, n)
    room_types = np.random.choice(['Standard', 'Deluxe', 'Suite', 'Family'], n,
                                   p=[0.35, 0.30, 0.15, 0.20])
    prices = np.array([ROOM_BASE_PRICES[r] for r in room_types], dtype=float)
    prices += np.random.normal(0, 500, n)
    prices = np.clip(prices, 1000, 15000)
    lead_times = np.random.randint(0, 200, n)
    stay_lengths = np.random.randint(1, 10, n)
    guests = np.random.randint(1, 6, n)

    dates = pd.date_range('2024-01-01', periods=n, freq='D')

    return pd.DataFrame({
        'customer_name': [f'Guest_{i}' for i in range(n)],
        'room_type': room_types,
        'stay_length': stay_lengths,
        'guests': guests,
        'predicted_price': prices.round(0),
        'final_price': (prices * np.random.uniform(0.85, 1.0, n)).round(0),
        'booking_date': dates.strftime('%Y-%m-%d'),
        'arrival_month': months,
        'lead_time': lead_times
    })


def kpi_card(label, value, delta=None, icon="📊"):
    delta_html = f'<div style="color:#4CAF50;font-size:0.85rem">▲ {delta}</div>' if delta else ''
    return f"""
    <div style="background:linear-gradient(135deg,#1a1f35,#252b45);border:1px solid rgba(255,215,0,0.2);
                border-radius:12px;padding:1.2rem;text-align:center">
        <div style="font-size:1.8rem">{icon}</div>
        <div style="color:#aaa;font-size:0.8rem;letter-spacing:2px;text-transform:uppercase">{label}</div>
        <div style="color:#FFD700;font-size:1.8rem;font-weight:700;margin:0.3rem 0">{value}</div>
        {delta_html}
    </div>
    """


def show_manager_dashboard(pricing_model, occupancy_model):
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Lato:wght@300;400;700&display=swap');
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-bottom:1.5rem">
        <h1 style="font-family:'Playfair Display',serif;color:#FFD700;margin:0">📊 Revenue Command Center</h1>
        <p style="color:#aaa;letter-spacing:2px;font-size:0.85rem;text-transform:uppercase;margin:0">
            Grand Azure — Manager Analytics Dashboard
        </p>
    </div>
    """, unsafe_allow_html=True)

    df = load_bookings()

    # KPI Row
    total_rev = (df['final_price'] * df['stay_length']).sum()
    avg_price = df['final_price'].mean()
    total_bookings = len(df)
    avg_stay = df['stay_length'].mean()

    cols = st.columns(4)
    kpis = [
        ("Total Revenue", f"₹{total_rev/1e6:.2f}M", "↑ 12%", "💰"),
        ("Total Bookings", f"{total_bookings:,}", "↑ 8%", "📅"),
        ("Avg. Room Rate", f"₹{avg_price:,.0f}", "↑ 5%", "🏷️"),
        ("Avg. Stay Length", f"{avg_stay:.1f} nights", None, "🌙"),
    ]
    for col, (label, value, delta, icon) in zip(cols, kpis):
        with col:
            st.markdown(kpi_card(label, value, delta, icon), unsafe_allow_html=True)

    st.markdown("---")

    # Charts Row 1
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📅 Booking Demand by Month")
        monthly = df.groupby('arrival_month').size().reset_index(name='bookings')
        month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
                       7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
        monthly['month_name'] = monthly['arrival_month'].map(month_names)
        fig = px.bar(monthly, x='month_name', y='bookings',
                     color='bookings', color_continuous_scale='YlOrRd',
                     template='plotly_dark')
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                          showlegend=False, coloraxis_showscale=False,
                          margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 💰 Revenue by Room Type")
        df['revenue'] = df['final_price'] * df['stay_length']
        room_rev = df.groupby('room_type')['revenue'].sum().reset_index()
        fig = px.pie(room_rev, names='room_type', values='revenue',
                     color_discrete_sequence=['#FFD700', '#FF9800', '#00BCD4', '#4CAF50'],
                     template='plotly_dark', hole=0.4)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                          margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    # Charts Row 2
    col3, col4 = st.columns(2)

    with col3:
        st.markdown("#### 📈 Revenue Trend")
        df['booking_date'] = pd.to_datetime(df['booking_date'], errors='coerce')
        df_sorted = df.dropna(subset=['booking_date']).sort_values('booking_date')
        df_sorted['week'] = df_sorted['booking_date'].dt.to_period('W').astype(str)
        weekly_rev = df_sorted.groupby('week')['revenue'].sum().reset_index()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=weekly_rev['week'], y=weekly_rev['revenue'],
            fill='tozeroy', line=dict(color='#FFD700', width=2),
            fillcolor='rgba(255,215,0,0.1)'
        ))
        fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)', margin=dict(t=20,b=20,l=20,r=20),
                          xaxis=dict(showticklabels=False))
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.markdown("#### ⏳ Lead Time Distribution")
        if 'lead_time' in df.columns:
            fig = px.histogram(df, x='lead_time', nbins=30,
                               color_discrete_sequence=['#00BCD4'],
                               template='plotly_dark')
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                              margin=dict(t=20,b=20,l=20,r=20))
            st.plotly_chart(fig, use_container_width=True)

    # Room Popularity
    st.markdown("#### 🏆 Room Popularity & Avg. Revenue")
    room_stats = df.groupby('room_type').agg(
        bookings=('room_type', 'count'),
        avg_revenue=('revenue', 'mean'),
        total_revenue=('revenue', 'sum')
    ).reset_index()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=room_stats['room_type'], y=room_stats['bookings'],
                          name='Bookings', marker_color='#FFD700'), secondary_y=False)
    fig.add_trace(go.Scatter(x=room_stats['room_type'], y=room_stats['avg_revenue'],
                              name='Avg Revenue', line=dict(color='#00BCD4', width=3),
                              mode='lines+markers'), secondary_y=True)
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)', margin=dict(t=20,b=20,l=20,r=20))
    st.plotly_chart(fig, use_container_width=True)

    # Customer Segmentation
    st.markdown("#### 👥 Guest Segmentation by Group Size")
    df['guest_segment'] = pd.cut(df['guests'], bins=[0,1,2,4,10],
                                  labels=['Solo', 'Couple', 'Small Group', 'Family'])
    seg = df.groupby('guest_segment', observed=True).size().reset_index(name='count')
    fig = px.bar(seg, x='guest_segment', y='count',
                 color='guest_segment',
                 color_discrete_sequence=['#4CAF50','#FFD700','#FF9800','#00BCD4'],
                 template='plotly_dark')
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      showlegend=False, margin=dict(t=20,b=20,l=20,r=20))
    st.plotly_chart(fig, use_container_width=True)

    # Pricing Simulator
    st.markdown("---")
    st.markdown("## 🎛️ Pricing Simulator")
    st.markdown("*Model live pricing scenarios with demand-based adjustments*")

    sim_col1, sim_col2 = st.columns(2)
    with sim_col1:
        sim_room = st.selectbox("Room Type", list(ROOM_BASE_PRICES.keys()))
        sim_stay = st.slider("Stay Duration (nights)", 1, 14, 3)
        sim_rooms = st.slider("Rooms Available", 1, 50, 10)
    with sim_col2:
        sim_guests = st.number_input("Expected Guests/Room", 1, 5, 2)
        sim_lead = st.slider("Lead Time (days)", 0, 365, 30)
        sim_month = st.selectbox("Month", list(range(1, 13)),
                                  format_func=lambda m: datetime(2024, m, 1).strftime('%B'),
                                  index=5, key='sim_month')

    if st.button("🔮 Simulate Pricing", type="primary", use_container_width=True):
        try:
            feature_row = build_feature_row(
                room_type=sim_room, lead_time=sim_lead, month=sim_month,
                stay_length=sim_stay, guests=sim_guests,
                adults=sim_guests, children=0, babies=0
            )
            predicted = float(pricing_model.predict(feature_row)[0])
            predicted = max(ROOM_BASE_PRICES[sim_room] * 0.7, predicted)

            occ_pred = float(occupancy_model.predict(feature_row)[0])
            occ_pred = np.clip(occ_pred, 0.3, 1.0)

            demand_score = compute_demand_score(sim_lead, sim_month, sim_room)
            pricing = apply_dynamic_pricing(predicted, demand_score)
            revenue = forecast_revenue(pricing['final_dynamic_price'], sim_rooms, occ_pred)

            r1, r2, r3, r4 = st.columns(4)
            sim_kpis = [
                ("Recommended Price", f"₹{pricing['final_dynamic_price']:,.0f}", "💡"),
                ("Price Floor", f"₹{pricing['price_floor']:,.0f}", "📉"),
                ("Price Ceiling", f"₹{pricing['price_ceiling']:,.0f}", "📈"),
                ("Expected Revenue", f"₹{revenue:,.0f}", "💰"),
            ]
            for col, (label, value, icon) in zip([r1, r2, r3, r4], sim_kpis):
                with col:
                    st.metric(label, value)

            st.info(f"📊 **Demand Score:** {demand_score:.3f} | **Predicted Occupancy:** {occ_pred:.1%}")

            # Demand gauge
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=demand_score * 100,
                title={'text': "Demand Score", 'font': {'color': '#FFD700'}},
                number={'suffix': "%", 'font': {'color': '#FFD700'}},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': '#FFD700'},
                    'steps': [
                        {'range': [0, 33], 'color': '#1a3c4e'},
                        {'range': [33, 66], 'color': '#1a4a2e'},
                        {'range': [66, 100], 'color': '#4a2e1a'}
                    ]
                }
            ))
            fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                              height=280, margin=dict(t=30, b=10, l=40, r=40))
            st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"Simulation error: {e}")

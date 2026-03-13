import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pricing_engine import (
    ROOM_BASE_PRICES, ROOM_CAPACITIES, ROOM_AMENITIES,
    build_feature_row, apply_discounts, forecast_revenue
)
from core.demand_engine import compute_demand_score, apply_dynamic_pricing, recommend_room

ROOM_EMOJIS = {'Standard': '🛏️', 'Deluxe': '🌟', 'Suite': '👑', 'Family': '👨‍👩‍👧‍👦'}
ROOM_DESC = {
    'Standard': 'Comfortable and cozy. Perfect for solo travelers or couples seeking a relaxing stay.',
    'Deluxe': 'Elevated comfort with a private balcony and beautiful city/garden views.',
    'Suite': 'Luxury at its finest. Jacuzzi, butler service, and panoramic views.',
    'Family': 'Spacious family retreat with a dedicated living area and kids play zone.'
}
ROOM_IMAGES = {
    'Standard': 'assets/room_images/standard.svg',
    'Deluxe':   'assets/room_images/deluxe.svg',
    'Suite':    'assets/room_images/suite.svg',
    'Family':   'assets/room_images/family.svg',
}


def show_customer_interface(pricing_model, occupancy_model):
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Lato:wght@300;400;700&display=swap');
    .room-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
        border: 1px solid rgba(255,215,0,0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        transition: transform 0.2s;
    }
    .room-title { font-family: 'Playfair Display', serif; font-size: 1.4rem; color: #FFD700; }
    .price-tag { font-size: 1.8rem; font-weight: 700; color: #4CAF50; }
    .amenity-chip {
        display: inline-block; background: rgba(255,215,0,0.15);
        color: #FFD700; border-radius: 20px; padding: 2px 12px;
        font-size: 0.75rem; margin: 2px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-bottom:1rem">
        <h1 style="font-family:'Playfair Display',serif; color:#FFD700; margin:0">🏨 Grand Azure Hotel</h1>
        <p style="color:#aaa; letter-spacing:2px; font-size:0.85rem; text-transform:uppercase; margin:0">
            Adaptive Pricing — Best Rates Guaranteed
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar booking conditions
    with st.sidebar:
        st.markdown("## 🗓️ Your Stay Details")
        customer_name = st.text_input("Your Name", "Guest")
        adults = st.number_input("Adults", 1, 4, 2)
        children = st.number_input("Children", 0, 3, 0)
        babies = st.number_input("Babies", 0, 2, 0)
        total_guests = adults + children + babies

        stay_length = st.slider("Stay Duration (nights)", 1, 14, 3)
        lead_time = st.slider("Days until Check-in", 0, 365, 30)
        month = st.selectbox("Arrival Month", list(range(1, 13)),
                              format_func=lambda m: datetime(2024, m, 1).strftime('%B'), index=5)
        is_repeat = st.checkbox("Returning Guest")
        traveler_type = st.selectbox("Traveler Type", ['leisure', 'business', 'family'])

        # Smart recommendation
        rec = recommend_room(total_guests, stay_length, traveler_type)
        st.info(f"💡 **Recommended:** {rec}")

    # Room cards
    st.markdown("### 🛏️ Available Rooms")
    cols = st.columns(2)

    for idx, (room_type, base_price) in enumerate(ROOM_BASE_PRICES.items()):
        with cols[idx % 2]:
            emoji = ROOM_EMOJIS[room_type]
            capacity = ROOM_CAPACITIES[room_type]
            amenities = ROOM_AMENITIES[room_type]

            # Predict price
            try:
                feature_row = build_feature_row(
                    room_type=room_type, lead_time=lead_time, month=month,
                    stay_length=stay_length, guests=total_guests,
                    adults=adults, children=children, babies=babies
                )
                predicted_price = float(pricing_model.predict(feature_row)[0])
                predicted_price = max(base_price * 0.7, predicted_price)

                demand_score = compute_demand_score(lead_time, month, room_type)
                pricing_info = apply_dynamic_pricing(predicted_price, demand_score)
                final_ml_price = pricing_info['final_dynamic_price']

                discount_info = apply_discounts(final_ml_price, lead_time, stay_length, is_repeat)
                display_price = discount_info['final_price']
            except Exception:
                display_price = base_price
                discount_info = {'discounts': [], 'final_price': base_price, 'coupon_applied': 0}

            with st.container():
                # Show room illustration
                img_path = ROOM_IMAGES.get(room_type)
                if img_path and os.path.exists(img_path):
                    st.image(img_path, use_container_width=True)

                st.markdown(f"""
                <div class="room-card">
                    <div style="font-size:2rem">{emoji}</div>
                    <div class="room-title">{room_type} Room</div>
                    <div style="color:#aaa; font-size:0.85rem; margin:0.3rem 0">{ROOM_DESC[room_type]}</div>
                    <div>👥 Capacity: <b>{capacity} guests</b></div>
                    <div style="margin:0.5rem 0">
                        {"".join(f'<span class="amenity-chip">{a}</span>' for a in amenities)}
                    </div>
                    <div class="price-tag">₹{display_price:,.0f}<span style="font-size:0.9rem;color:#aaa">/night</span></div>
                    <div style="color:#aaa;font-size:0.75rem">Base: ₹{base_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

                if discount_info['discounts']:
                    for d_name, d_pct in discount_info['discounts']:
                        st.markdown(f"✅ {d_name}: -{int(d_pct*100)}%")
                if discount_info['coupon_applied'] > 0:
                    st.markdown(f"🎟️ Coupon Applied: -₹{discount_info['coupon_applied']}")

                if st.button(f"📅 Book {room_type}", key=f"book_{room_type}", use_container_width=True):
                    save_booking(customer_name, room_type, stay_length, total_guests,
                                 base_price, display_price)
                    st.success(f"✅ **{room_type} Room booked!** Total: ₹{display_price * stay_length:,.0f}")
                    st.balloons()


def save_booking(name, room_type, stay_length, guests, predicted_price, final_price):
    os.makedirs("storage", exist_ok=True)
    booking = {
        'customer_name': name,
        'room_type': room_type,
        'stay_length': stay_length,
        'guests': guests,
        'predicted_price': predicted_price,
        'final_price': final_price,
        'booking_date': datetime.now().strftime('%Y-%m-%d %H:%M')
    }
    path = "storage/bookings.csv"
    df_new = pd.DataFrame([booking])
    if os.path.exists(path):
        df_existing = pd.read_csv(path)
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_combined = df_new
    df_combined.to_csv(path, index=False)

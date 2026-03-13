import pandas as pd
import numpy as np
from core.feature_engineering import engineer_features


ROOM_BASE_PRICES = {
    'Standard': 3500,
    'Deluxe': 5200,
    'Suite': 8200,
    'Family': 7000
}

ROOM_CAPACITIES = {
    'Standard': 2,
    'Deluxe': 3,
    'Suite': 4,
    'Family': 5
}

ROOM_AMENITIES = {
    'Standard': ['WiFi', 'Breakfast', 'AC'],
    'Deluxe': ['WiFi', 'Breakfast', 'Balcony', 'Mini Bar'],
    'Suite': ['WiFi', 'Breakfast', 'Balcony', 'Jacuzzi', 'Butler Service'],
    'Family': ['WiFi', 'Breakfast', 'Living Area', 'Kitchen', 'Kids Play Area']
}


def build_feature_row(room_type: str, lead_time: int, month: int, stay_length: int,
                       guests: int, adults: int, children: int, babies: int,
                       hotel: str = 'City Hotel', week_number: int = 25,
                       prev_cancel: int = 0, prev_not_cancel: int = 0) -> pd.DataFrame:
    week_nights = max(0, stay_length - min(stay_length, 2))
    weekend_nights = stay_length - week_nights

    row = pd.DataFrame([{
        'hotel': hotel,
        'lead_time': lead_time,
        'arrival_month': month,
        'arrival_week_number': week_number,
        'stays_in_week_nights': week_nights,
        'stays_in_weekend_nights': weekend_nights,
        'adults': adults,
        'children': children,
        'babies': babies,
        'room_type': room_type,
        'previous_cancellations': prev_cancel,
        'previous_bookings_not_canceled': prev_not_cancel
    }])
    return engineer_features(row)


def apply_discounts(price: float, lead_time: int, stay_length: int,
                    is_repeat_guest: bool = False) -> dict:
    discounts = []
    discount_total = 0.0

    if lead_time > 60:
        discounts.append(('Advance Booking (>60 days)', 0.10))
        discount_total += 0.10

    if stay_length >= 5:
        discounts.append(('Long Stay (≥5 nights)', 0.08))
        discount_total += 0.08

    if is_repeat_guest:
        discounts.append(('Loyal Guest', 0.05))
        discount_total += 0.05

    discounted_price = price * (1 - discount_total)
    coupon = 500 if discounted_price > 5000 else 0
    final_price = discounted_price - coupon

    # Minimum price floor: 80% of predicted
    min_price = price * 0.80
    final_price = max(final_price, min_price)

    return {
        'original_price': round(price, 2),
        'discounts': discounts,
        'discount_pct': discount_total,
        'discounted_price': round(discounted_price, 2),
        'coupon_applied': coupon,
        'final_price': round(final_price, 2)
    }


def forecast_revenue(predicted_price: float, rooms_available: int, occupancy_rate: float) -> float:
    return round(predicted_price * rooms_available * occupancy_rate, 2)

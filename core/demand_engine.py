import numpy as np

MONTH_DEMAND = {
    1: 0.5, 2: 0.55, 3: 0.65, 4: 0.7, 5: 0.75,
    6: 0.9, 7: 1.0, 8: 0.95, 9: 0.8, 10: 0.7,
    11: 0.6, 12: 0.85
}

ROOM_DEMAND = {
    'Standard': 0.8,
    'Deluxe': 0.75,
    'Suite': 0.5,
    'Family': 0.65
}


def compute_demand_score(lead_time: int, month: int, room_type: str) -> float:
    lead_time_factor = max(0, 1 - lead_time / 365)
    month_factor = MONTH_DEMAND.get(month, 0.7)
    room_demand_factor = ROOM_DEMAND.get(room_type, 0.7)
    demand_score = (0.4 * lead_time_factor) + (0.3 * month_factor) + (0.3 * room_demand_factor)
    return round(demand_score, 4)


def apply_dynamic_pricing(predicted_price: float, demand_score: float,
                           price_floor_pct: float = 0.85, price_ceiling_pct: float = 1.40) -> dict:
    dynamic_price = predicted_price * (1 + demand_score)
    price_floor = predicted_price * price_floor_pct
    price_ceiling = predicted_price * price_ceiling_pct
    final_price = max(price_floor, min(dynamic_price, price_ceiling))
    return {
        'dynamic_price': round(dynamic_price, 2),
        'price_floor': round(price_floor, 2),
        'price_ceiling': round(price_ceiling, 2),
        'final_dynamic_price': round(final_price, 2),
        'demand_score': demand_score
    }


def recommend_room(guests: int, stay_length: int, traveler_type: str = 'leisure') -> str:
    if guests >= 4:
        return 'Family Suite'
    if stay_length >= 5:
        return 'Deluxe Room'
    if traveler_type == 'business':
        return 'Premium Room'
    return 'Standard Room'

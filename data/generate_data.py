import pandas as pd
import numpy as np

np.random.seed(42)
n = 5000

hotel_types = np.random.choice(['City Hotel', 'Resort Hotel'], n)
months = np.random.randint(1, 13, n)
arrival_week = np.random.randint(1, 53, n)
lead_time = np.random.randint(0, 365, n)
stays_week = np.random.randint(0, 8, n)
stays_weekend = np.random.randint(0, 4, n)
room_types = np.random.choice(['Standard', 'Deluxe', 'Suite', 'Family'], n)
adults = np.random.randint(1, 4, n)
children = np.random.randint(0, 3, n)
babies = np.random.randint(0, 2, n)
prev_cancel = np.random.randint(0, 5, n)
prev_not_cancel = np.random.randint(0, 10, n)

base_price = {'Standard': 3500, 'Deluxe': 5200, 'Suite': 8200, 'Family': 7000}
adr = np.array([base_price[r] for r in room_types], dtype=float)
adr += (months - 6) * 150
adr += lead_time * (-2)
adr += (stays_week + stays_weekend) * 100
adr += (adults + children) * 200
adr += np.random.normal(0, 500, n)
adr = np.clip(adr, 1500, 15000)

occupancy = np.clip(0.5 + (months / 12) * 0.3 + np.random.normal(0, 0.1, n), 0.3, 1.0)

df = pd.DataFrame({
    'hotel': hotel_types,
    'lead_time': lead_time,
    'arrival_month': months,
    'arrival_week_number': arrival_week,
    'stays_in_week_nights': stays_week,
    'stays_in_weekend_nights': stays_weekend,
    'adults': adults,
    'children': children,
    'babies': babies,
    'room_type': room_types,
    'previous_cancellations': prev_cancel,
    'previous_bookings_not_canceled': prev_not_cancel,
    'adr': adr.round(2),
    'occupancy_rate': occupancy.round(3),
    'booking_date': pd.date_range('2022-01-01', periods=n, freq='2h').strftime('%Y-%m-%d')
})

df.to_csv('data/hotel_bookings.csv', index=False)
print(f"Generated {n} records")
print(df.head())

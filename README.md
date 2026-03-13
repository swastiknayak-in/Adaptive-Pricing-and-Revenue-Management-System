# 🏨 Grand Azure — Hotel Adaptive Pricing & Revenue Management

A full-stack AI-powered hotel pricing simulation built with **Python**, **Scikit-learn**, **Streamlit**, and **Plotly**.

## 🚀 Live Demo
Deploy free on [Streamlit Cloud](https://streamlit.io/cloud) — see deployment steps below.

---

## ✨ Features

### Customer Portal
- 🛏️ View all room types with AI-predicted dynamic prices
- 💡 Smart room recommendations based on guests/stay/travel type
- 🏷️ Automatic discounts: advance booking, long stay, loyal guest
- 🎟️ Coupon applied for bookings > ₹5,000
- 📅 Booking stored to CSV

### Manager Dashboard
- 📊 KPI cards: revenue, bookings, avg rate, avg stay
- 📅 Booking demand by month (bar chart)
- 💰 Revenue by room type (donut chart)
- 📈 Revenue trend over time (area chart)
- ⏳ Lead time distribution (histogram)
- 🏆 Room popularity vs avg revenue (dual-axis)
- 👥 Guest segmentation
- 🎛️ Interactive pricing simulator with demand gauge

---

## 🤖 Machine Learning Models

| Model | Algorithm | Target | RMSE |
|-------|-----------|--------|------|
| Pricing | RandomForestRegressor (120 trees, depth=12) | `adr` (average daily rate) | ~₹269 |
| Occupancy | GradientBoostingRegressor | `occupancy_rate` | ~0.082 |

### Auto-training Architecture
Models are **not stored in Git** (too large). They are trained automatically on first run:

```python
if not os.path.exists("models/pricing_model.pkl"):
    train_models()
```

---

## 📁 Project Structure

```
hotel-adaptive-pricing/
├── data/
│   └── hotel_bookings.csv        # 5,000 synthetic bookings
├── models/
│   └── (auto-generated .pkl)     # Not in Git
├── core/
│   ├── feature_engineering.py    # Feature derivation
│   ├── model_training.py         # Train + save models
│   ├── pricing_engine.py         # Discounts, room data
│   └── demand_engine.py          # Demand score + dynamic pricing
├── app/
│   ├── main_app.py               # ← Streamlit entry point
│   ├── login_page.py
│   ├── customer_interface.py
│   └── manager_dashboard.py
├── storage/
│   └── bookings.csv              # Written at runtime
├── requirements.txt
└── README.md
```

---

## 🛠️ Local Setup

```bash
git clone https://github.com/YOUR_USERNAME/hotel-adaptive-pricing
cd hotel-adaptive-pricing
pip install -r requirements.txt
streamlit run app/main_app.py
```

Models train automatically on first launch (~30 seconds).

---

## ☁️ Deploy on Streamlit Cloud (Free)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select repo: `hotel-adaptive-pricing`
5. Set **Main file path**: `app/main_app.py`
6. Click **Deploy** ✅

> ⚠️ Models are excluded from Git via `.gitignore`. They will be retrained on first Streamlit Cloud boot.

---

## 💰 Dynamic Pricing Formula

```
demand_score = (0.4 × lead_time_factor) + (0.3 × month_factor) + (0.3 × room_demand_factor)
dynamic_price = predicted_price × (1 + demand_score)
final_price   = clamp(dynamic_price, predicted×0.85, predicted×1.40)
```

## 🏷️ Discount Rules

| Condition | Discount |
|-----------|----------|
| lead_time > 60 days | 10% off |
| stay ≥ 5 nights | 8% off |
| Repeat guest | 5% off |
| Total > ₹5,000 | ₹500 coupon |
| Minimum floor | 80% of predicted |

---

## 📦 Dependencies

```
streamlit, pandas, numpy, scikit-learn, plotly, joblib
```

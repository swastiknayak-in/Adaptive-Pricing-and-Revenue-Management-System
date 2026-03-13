import os
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_squared_error

from core.feature_engineering import engineer_features, NUMERIC_FEATURES, CATEGORICAL_FEATURES, ALL_FEATURES

MODEL_DIR = "models"
PRICING_MODEL_PATH = os.path.join(MODEL_DIR, "pricing_model.pkl")
OCCUPANCY_MODEL_PATH = os.path.join(MODEL_DIR, "occupancy_model.pkl")
DATA_PATH = "data/hotel_bookings.csv"


def build_preprocessor():
    numeric_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    categorical_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])
    return ColumnTransformer([
        ('num', numeric_pipeline, NUMERIC_FEATURES),
        ('cat', categorical_pipeline, CATEGORICAL_FEATURES)
    ])


def train_pricing_model(df: pd.DataFrame):
    df = engineer_features(df)
    X = df[ALL_FEATURES]
    y = df['adr']

    preprocessor = build_preprocessor()
    model = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(
            n_estimators=120,
            max_depth=12,
            min_samples_split=4,
            random_state=42,
            n_jobs=-1
        ))
    ])
    model.fit(X, y)

    preds = model.predict(X)
    rmse = np.sqrt(mean_squared_error(y, preds))
    print(f"[Pricing Model] Train RMSE: {rmse:.2f}")

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, PRICING_MODEL_PATH)
    print(f"Pricing model saved → {PRICING_MODEL_PATH}")
    return model


def train_occupancy_model(df: pd.DataFrame):
    df = engineer_features(df)
    X = df[ALL_FEATURES]
    y = df['occupancy_rate']

    preprocessor = build_preprocessor()
    model = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', GradientBoostingRegressor(
            n_estimators=100,
            max_depth=5,
            random_state=42
        ))
    ])
    model.fit(X, y)

    preds = model.predict(X)
    rmse = np.sqrt(mean_squared_error(y, preds))
    print(f"[Occupancy Model] Train RMSE: {rmse:.4f}")

    joblib.dump(model, OCCUPANCY_MODEL_PATH)
    print(f"Occupancy model saved → {OCCUPANCY_MODEL_PATH}")
    return model


def train_models():
    print("Training models from scratch...")
    df = pd.read_csv(DATA_PATH)
    pricing_model = train_pricing_model(df)
    occupancy_model = train_occupancy_model(df)
    return pricing_model, occupancy_model


def load_or_train_models():
    if os.path.exists(PRICING_MODEL_PATH) and os.path.exists(OCCUPANCY_MODEL_PATH):
        print("Loading existing models...")
        pricing_model = joblib.load(PRICING_MODEL_PATH)
        occupancy_model = joblib.load(OCCUPANCY_MODEL_PATH)
    else:
        pricing_model, occupancy_model = train_models()
    return pricing_model, occupancy_model

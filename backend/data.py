"""
data.py - Mock manufacturing datasets
Provides realistic sample data for the scheduling system.
"""

from datetime import datetime, timedelta

# Reference base time (hours from now = 0)
BASE_TIME = datetime.now()

# ─────────────────────────────────────────────
#  MACHINES  (3 machines with different capacities)
# ─────────────────────────────────────────────
MACHINES = [
    {
        "id": "M1",
        "name": "CNC Lathe",
        "capacity_per_hour": 2,      # units/hour
        "available": True,
        "maintenance_window": None,  # or (start_hr, end_hr)
    },
    {
        "id": "M2",
        "name": "Milling Center",
        "capacity_per_hour": 3,
        "available": True,
        "maintenance_window": None,
    },
    {
        "id": "M3",
        "name": "Assembly Station",
        "capacity_per_hour": 4,
        "available": True,
        "maintenance_window": None,
    },
]

# ─────────────────────────────────────────────
#  ORDERS  (10 customer orders)
# ─────────────────────────────────────────────
ORDERS = [
    {"id": "O1",  "product": "Shaft A",    "quantity": 10, "due_date": BASE_TIME + timedelta(hours=8),  "priority": 1},
    {"id": "O2",  "product": "Gear B",     "quantity": 5,  "due_date": BASE_TIME + timedelta(hours=12), "priority": 2},
    {"id": "O3",  "product": "Bracket C",  "quantity": 8,  "due_date": BASE_TIME + timedelta(hours=6),  "priority": 1},
    {"id": "O4",  "product": "Flange D",   "quantity": 3,  "due_date": BASE_TIME + timedelta(hours=16), "priority": 3},
    {"id": "O5",  "product": "Valve E",    "quantity": 6,  "due_date": BASE_TIME + timedelta(hours=10), "priority": 2},
    {"id": "O6",  "product": "Pipe F",     "quantity": 12, "due_date": BASE_TIME + timedelta(hours=20), "priority": 3},
    {"id": "O7",  "product": "Pump G",     "quantity": 4,  "due_date": BASE_TIME + timedelta(hours=14), "priority": 1},
    {"id": "O8",  "product": "Nozzle H",   "quantity": 7,  "due_date": BASE_TIME + timedelta(hours=9),  "priority": 2},
    {"id": "O9",  "product": "Housing I",  "quantity": 2,  "due_date": BASE_TIME + timedelta(hours=24), "priority": 3},
    {"id": "O10", "product": "Coupler J",  "quantity": 9,  "due_date": BASE_TIME + timedelta(hours=18), "priority": 2},
]

# ─────────────────────────────────────────────
#  JOBS  (one job per order; processing_time in hours)
# ─────────────────────────────────────────────
JOBS = [
    {"id": "J1",  "order_id": "O1",  "processing_time": 3, "machine_required": "M1"},
    {"id": "J2",  "order_id": "O2",  "processing_time": 2, "machine_required": "M2"},
    {"id": "J3",  "order_id": "O3",  "processing_time": 1, "machine_required": "M1"},
    {"id": "J4",  "order_id": "O4",  "processing_time": 4, "machine_required": "M3"},
    {"id": "J5",  "order_id": "O5",  "processing_time": 2, "machine_required": "M2"},
    {"id": "J6",  "order_id": "O6",  "processing_time": 5, "machine_required": "M3"},
    {"id": "J7",  "order_id": "O7",  "processing_time": 3, "machine_required": "M1"},
    {"id": "J8",  "order_id": "O8",  "processing_time": 2, "machine_required": "M2"},
    {"id": "J9",  "order_id": "O9",  "processing_time": 6, "machine_required": "M3"},
    {"id": "J10", "order_id": "O10", "processing_time": 4, "machine_required": "M2"},
]

# ─────────────────────────────────────────────
#  INVENTORY  (material stock levels)
# ─────────────────────────────────────────────
INVENTORY = [
    {"material": "Steel Rod",    "stock": 100, "unit": "kg",    "reorder_level": 20},
    {"material": "Aluminum Bar", "stock": 50,  "unit": "kg",    "reorder_level": 10},
    {"material": "Rubber Seal",  "stock": 200, "unit": "pcs",   "reorder_level": 50},
    {"material": "Copper Wire",  "stock": 30,  "unit": "m",     "reorder_level": 10},
    {"material": "Lubricant",    "stock": 15,  "unit": "liters","reorder_level": 5},
]

# ─────────────────────────────────────────────
#  DEMAND FORECAST  (moving average over 5 periods)
# ─────────────────────────────────────────────
HISTORICAL_DEMAND = {
    "Shaft A":   [8, 10, 9, 11, 10],
    "Gear B":    [4,  5, 5,  6,  5],
    "Bracket C": [7,  8, 9,  8,  8],
    "Flange D":  [2,  3, 3,  4,  3],
    "Valve E":   [5,  6, 6,  7,  6],
}

def get_demand_forecast():
    """Simple moving average forecast for the next period."""
    forecasts = {}
    for product, history in HISTORICAL_DEMAND.items():
        avg = sum(history) / len(history)
        forecasts[product] = round(avg, 1)
    return forecasts


def get_mock_data():
    """Return all mock data as a single dict (for easy passing)."""
    return {
        "machines": MACHINES,
        "orders": ORDERS,
        "jobs": JOBS,
        "inventory": INVENTORY,
        "forecast": get_demand_forecast(),
    }

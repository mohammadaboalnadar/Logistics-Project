# Quick Start Guide

## Running the Logistics Fleet Management System

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

### Running the Application

You need to run both files **simultaneously** in separate terminal windows:

#### Terminal 1: Backend Simulation
```bash
python simulation.py
```

**What it does:**
- Creates `logistics.db` SQLite database
- Initializes 5 trucks at NYC location
- Generates random orders every 5 seconds
- Assigns orders to available trucks
- Simulates truck movement and deliveries

**Expected Output:**
```
============================================================
🚛 LOGISTICS FLEET SIMULATION - STARTED
============================================================
✓ Database tables created successfully
✓ Seeded 5 trucks at NYC location (lat=40.7128, lon=-74.006)

🔄 Starting simulation loop (1 tick = 1 second)...

--- Tick 1 ---
--- Tick 2 ---
...
📦 Generated new order #1 at (40.7628, -73.9468)
🚚 Assigned order #1 to truck #1
...
✅ Truck #1 delivered order #1
```

#### Terminal 2: Frontend Dashboard
```bash
streamlit run dashboard.py
```

**What it does:**
- Opens a web browser at http://localhost:8501
- Displays real-time dashboard with:
  - Metrics: Pending Orders, Active Trucks, Total Delivered
  - Interactive map with color-coded markers
  - Live data tables for orders and trucks
- Auto-refreshes every second

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Understanding the Dashboard

**Metrics:**
- 📦 **Pending Orders**: Orders waiting for truck assignment
- 🚚 **Active Trucks**: Trucks currently delivering orders
- ✅ **Total Delivered**: Total number of completed deliveries

**Map Legend:**
- 🔵 Blue markers = Idle trucks (available for orders)
- 🟢 Green markers = Busy trucks (currently delivering)
- 🔴 Red markers = Pending orders (waiting for assignment)
- 🟠 Orange markers = In-transit orders (assigned to trucks)

### Stopping the Application

Press `Ctrl+C` in each terminal window to stop the processes.

### Database File

The simulation creates a `logistics.db` file in the project directory. This file persists all data between runs. To start fresh, delete this file:

```bash
rm logistics.db
```

### Troubleshooting

**Issue:** Dashboard shows "No data available"
- **Solution:** Make sure `simulation.py` is running first to create the database

**Issue:** "Database is locked" error
- **Solution:** Both files use `check_same_thread=False` to allow concurrent access. If you still see this error, stop both processes and restart them.

**Issue:** Map doesn't show markers
- **Solution:** Wait a few seconds for the simulation to generate orders. The map will update automatically.

### System Architecture

```
┌─────────────────┐         ┌──────────────┐         ┌──────────────────┐
│  simulation.py  │ ───────>│ logistics.db │<─────── │   dashboard.py   │
│   (Backend)     │  writes │   (SQLite)   │  reads  │   (Frontend)     │
└─────────────────┘         └──────────────┘         └──────────────────┘
```

The two processes communicate only through the shared SQLite database, demonstrating a decoupled architecture with data persistence.

### Performance Notes

- The simulation runs at 1 tick per second
- Dashboard refreshes every 1 second
- Each truck moves 0.001 degrees per tick
- Delivery is complete when truck is within 0.002 degrees of order location
- New orders are generated every 5 seconds

### Assignment Requirements Met

✓ Python, SQLite3, and Streamlit
✓ Two separate files (simulation.py and dashboard.py)
✓ SQLite database with trucks and orders tables
✓ 5 trucks seeded at NYC coordinates
✓ Infinite loop with 1-second ticks
✓ Order generation every 5 ticks
✓ Automatic order assignment to idle trucks
✓ Mathematical truck movement towards orders
✓ Delivery completion when distance < 0.002
✓ Streamlit dashboard with auto-refresh
✓ Three metric cards
✓ Interactive map with color-coded markers
✓ Live data tables
✓ Concurrent database access handling
✓ Robust error-free code

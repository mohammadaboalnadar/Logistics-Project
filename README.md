# Logistics Fleet Management System

A real-time logistics fleet simulation system built with Python, SQLite, and Streamlit for a college database assignment.

## Project Overview

This project simulates a logistics fleet management system with:
- **Backend Simulation Engine** (`simulation.py`): Manages truck movements, order generation, and delivery logic
- **Frontend Dashboard** (`dashboard.py`): Real-time visualization using Streamlit

## Features

### Simulation Engine (`simulation.py`)
- Creates and manages SQLite database with trucks and orders
- Seeds 5 trucks starting at NYC coordinates (lat=40.7128, lon=-74.0060)
- Generates random orders every 5 seconds
- Automatically assigns pending orders to idle trucks
- Simulates truck movement towards delivery locations
- Completes deliveries when trucks reach their destinations

### Dashboard (`dashboard.py`)
- Auto-refreshes every second to show live data
- Displays key metrics:
  - Pending Orders count
  - Active Trucks count
  - Total Delivered orders count
- Interactive map showing:
  - Blue markers for idle trucks
  - Green markers for busy trucks
  - Red markers for pending orders
  - Orange markers for in-transit orders
- Live data tables for orders and trucks

## Installation

1. Clone the repository:
```bash
git clone https://github.com/mohammadaboalnadar/Logistics-Project.git
cd Logistics-Project
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

You need to run both files simultaneously in separate terminal windows:

### Terminal 1: Start the Simulation Engine
```bash
python simulation.py
```

This will:
- Create the `logistics.db` SQLite database
- Initialize 5 trucks at NYC location
- Start the simulation loop
- Generate orders and manage deliveries

### Terminal 2: Start the Dashboard
```bash
streamlit run dashboard.py
```

This will:
- Open a web browser at `http://localhost:8501`
- Display the real-time dashboard
- Auto-refresh every second

## Database Schema

### Trucks Table
- `id` (INTEGER): Primary key
- `status` (TEXT): 'IDLE' or 'BUSY'
- `lat` (REAL): Current latitude
- `lon` (REAL): Current longitude
- `current_order_id` (INTEGER): Foreign key to orders table (nullable)

### Orders Table
- `id` (INTEGER): Primary key
- `status` (TEXT): 'PENDING', 'IN_TRANSIT', or 'DELIVERED'
- `lat` (REAL): Delivery latitude
- `lon` (REAL): Delivery longitude

## Technical Details

- **Database**: SQLite3 with `check_same_thread=False` for concurrent access
- **Simulation Loop**: 1 tick per second with `time.sleep(1)`
- **Order Generation**: Every 5 ticks (5 seconds)
- **Movement**: Trucks move 0.001 degrees per tick towards their target
- **Delivery Threshold**: Distance < 0.002 degrees for completion
- **Auto-refresh**: Dashboard polls database every 1 second using `@st.fragment(run_every=1)`

## Project Structure

```
Logistics-Project/
├── simulation.py          # Backend simulation engine
├── dashboard.py           # Streamlit frontend dashboard
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── Technical Design Document.md  # Detailed design specification
└── .gitignore            # Git ignore rules
```

## Requirements

- Python 3.9+
- streamlit >= 1.28.0
- pandas >= 2.0.0
- sqlite3 (included in Python standard library)

## Notes

- The database file (`logistics.db`) is automatically created on first run
- The simulation will run indefinitely until stopped with Ctrl+C
- All data is persisted in the SQLite database
- The dashboard is read-only and does not modify the database

## Author

Mohammad Aboalnadar

## License

This project is created for educational purposes as a college database assignment.

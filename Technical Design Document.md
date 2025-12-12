# Technical Design Document: Logistics Database System

**Project Title:** SwiftLogistics Fleet Management System
**Tech Stack:** Python 3.9+, SQLite3, Streamlit, Pandas
**Architecture Type:** Decoupled Simulation (Backend Logic + Frontend View)

## 1. System Architecture
The system consists of two independent processes communicating solely through a shared SQL database. This demonstrates **Concurrency** and **Data Persistence**.

* **Process A (The Simulation Engine):** Runs in the background. It acts as the "World." It handles data generation, truck movement logic, and order assignment.
* **Process B (The Dashboard):** A Read-Only interface for the user. It polls the database to visualize the current state of the fleet.
* **The Database:** A relational SQLite file (`logistics.db`) acting as the single source of truth.

## 2. Database Schema (ERD Specification)
The database must be normalized to **3NF** (Third Normal Form).

### Table 1: `warehouses`
* `id` (INTEGER, PK): Unique identifier.
* `name` (TEXT): e.g., "North Distribution Center".
* `lat` (FLOAT): Latitude.
* `lon` (FLOAT): Longitude.

### Table 2: `trucks`
* `id` (INTEGER, PK): Unique identifier.
* `status` (TEXT): Enum ['IDLE', 'BUSY'].
* `lat` (FLOAT): Current latitude.
* `lon` (FLOAT): Current longitude.
* `current_order_id` (INTEGER, FK): Foreign key referencing `orders.id`. Nullable if IDLE.

### Table 3: `orders`
* `id` (INTEGER, PK): Unique identifier.
* `customer_name` (TEXT).
* `status` (TEXT): Enum ['PENDING', 'IN_TRANSIT', 'DELIVERED'].
* `lat` (FLOAT): Delivery latitude.
* `lon` (FLOAT): Delivery longitude.
* `created_at` (TIMESTAMP): Default current timestamp.

## 3. Component Logic

### A. The Simulation Script (`simulation.py`)
This script must run an infinite loop (1 tick per second).
1.  **Initialization:** On startup, create tables if they don't exist. Create 1 Warehouse and 5 Trucks at default locations.
2.  **Order Generation:** Every 5 seconds, insert a new row into `orders` with random coordinates within a 0.1 degree radius of the warehouse. Status = 'PENDING'.
3.  **The "Solver" (Assignment Logic):**
    * Query for `trucks` where `status` = 'IDLE'.
    * Query for `orders` where `status` = 'PENDING'.
    * If matches found: UPDATE `trucks` SET `status`='BUSY', `current_order_id`=order_id. UPDATE `orders` SET `status`='IN_TRANSIT'.
4.  **Movement Physics:**
    * For every BUSY truck: Calculate vector to the linked `order` coordinates.
    * Update truck `lat`/`lon` by a small step factor.
    * **Delivery Check:** If distance to target < 0.001, UPDATE `orders` SET `status`='DELIVERED', UPDATE `trucks` SET `status`='IDLE'.

### B. The Dashboard (`dashboard.py`)
1.  **Auto-Refresh:** Use `st.fragment` (run_every=1) to poll the DB.
2.  **Data Fetching:** Use `pd.read_sql` to fetch active Trucks and pending Orders.
3.  **Visualization:**
    * **Map:** `st.map` showing Trucks (Blue) and Orders (Red).
    * **Metrics:** Real-time counters for "Pending Orders" and "Fleet Utilization %".
    * **Data Grid:** A raw view of the `orders` table to prove database updates are happening.
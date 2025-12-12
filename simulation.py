"""
Logistics Fleet Simulation Backend
This script simulates a logistics fleet management system using SQLite.
"""

import sqlite3
import time
import random
import math

# Database configuration
DB_PATH = "logistics.db"

# Constants
NYC_LAT = 40.7128
NYC_LON = -74.0060
NUM_TRUCKS = 5  # Number of trucks to create
ORDER_RADIUS = 0.1  # Degrees around NYC for order generation
MOVE_STEP = 0.001  # Movement step per tick
DELIVERY_THRESHOLD = 0.002  # Distance threshold for delivery completion
ORDER_GENERATION_INTERVAL = 5  # Generate order every N ticks


def get_db_connection():
    """Create and return a database connection with thread safety disabled."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def setup_database():
    """Initialize database tables if they don't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create trucks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trucks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            status TEXT NOT NULL DEFAULT 'IDLE',
            lat REAL NOT NULL,
            lon REAL NOT NULL,
            current_order_id INTEGER,
            FOREIGN KEY (current_order_id) REFERENCES orders(id)
        )
    """)
    
    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            status TEXT NOT NULL DEFAULT 'PENDING',
            lat REAL NOT NULL,
            lon REAL NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()
    print("✓ Database tables created successfully")


def seed_trucks():
    """Create initial 5 trucks at NYC location if trucks table is empty."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if trucks already exist
    cursor.execute("SELECT COUNT(*) as count FROM trucks")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # Create NUM_TRUCKS trucks at NYC location
        for i in range(NUM_TRUCKS):
            cursor.execute("""
                INSERT INTO trucks (status, lat, lon, current_order_id)
                VALUES ('IDLE', ?, ?, NULL)
            """, (NYC_LAT, NYC_LON))
        
        conn.commit()
        print(f"✓ Seeded {NUM_TRUCKS} trucks at NYC location (lat={NYC_LAT}, lon={NYC_LON})")
    else:
        print(f"✓ Trucks already exist ({count} trucks)")
    
    conn.close()


def generate_random_order():
    """Generate a new random order near NYC location."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate random coordinates within ORDER_RADIUS of NYC
    lat = NYC_LAT + random.uniform(-ORDER_RADIUS, ORDER_RADIUS)
    lon = NYC_LON + random.uniform(-ORDER_RADIUS, ORDER_RADIUS)
    
    cursor.execute("""
        INSERT INTO orders (status, lat, lon)
        VALUES ('PENDING', ?, ?)
    """, (lat, lon))
    
    conn.commit()
    order_id = cursor.lastrowid
    conn.close()
    
    print(f"📦 Generated new order #{order_id} at ({lat:.4f}, {lon:.4f})")
    return order_id


def assign_orders_to_trucks():
    """Assign PENDING orders to IDLE trucks."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Find idle trucks
    cursor.execute("SELECT id FROM trucks WHERE status = 'IDLE'")
    idle_trucks = cursor.fetchall()
    
    # Find pending orders
    cursor.execute("SELECT id FROM orders WHERE status = 'PENDING'")
    pending_orders = cursor.fetchall()
    
    # Assign orders to trucks
    assignments = 0
    for truck, order in zip(idle_trucks, pending_orders):
        truck_id = truck[0]
        order_id = order[0]
        
        # Update truck status and assign order
        cursor.execute("""
            UPDATE trucks
            SET status = 'BUSY', current_order_id = ?
            WHERE id = ?
        """, (order_id, truck_id))
        
        # Update order status
        cursor.execute("""
            UPDATE orders
            SET status = 'IN_TRANSIT'
            WHERE id = ?
        """, (order_id,))
        
        assignments += 1
        print(f"🚚 Assigned order #{order_id} to truck #{truck_id}")
    
    conn.commit()
    conn.close()
    
    return assignments


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate Euclidean distance between two coordinates."""
    return math.sqrt((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2)


def move_trucks():
    """Move BUSY trucks towards their assigned orders."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all busy trucks with their assigned orders
    cursor.execute("""
        SELECT t.id, t.lat, t.lon, t.current_order_id, o.lat, o.lon
        FROM trucks t
        JOIN orders o ON t.current_order_id = o.id
        WHERE t.status = 'BUSY'
    """)
    
    busy_trucks = cursor.fetchall()
    
    for truck in busy_trucks:
        truck_id, truck_lat, truck_lon, order_id, order_lat, order_lon = truck
        
        # Calculate distance to order
        distance = calculate_distance(truck_lat, truck_lon, order_lat, order_lon)
        
        if distance < DELIVERY_THRESHOLD:
            # Delivery complete
            cursor.execute("""
                UPDATE orders
                SET status = 'DELIVERED'
                WHERE id = ?
            """, (order_id,))
            
            cursor.execute("""
                UPDATE trucks
                SET status = 'IDLE', current_order_id = NULL
                WHERE id = ?
            """, (truck_id,))
            
            print(f"✅ Truck #{truck_id} delivered order #{order_id}")
        else:
            # Move truck towards order
            # Calculate direction vector
            delta_lat = order_lat - truck_lat
            delta_lon = order_lon - truck_lon
            
            # Normalize and scale by MOVE_STEP
            if distance > 0:
                new_lat = truck_lat + (delta_lat / distance) * MOVE_STEP
                new_lon = truck_lon + (delta_lon / distance) * MOVE_STEP
                
                cursor.execute("""
                    UPDATE trucks
                    SET lat = ?, lon = ?
                    WHERE id = ?
                """, (new_lat, new_lon, truck_id))
    
    conn.commit()
    conn.close()


def print_status():
    """Print current system status."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM trucks WHERE status = 'IDLE'")
    idle_trucks = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM trucks WHERE status = 'BUSY'")
    busy_trucks = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'PENDING'")
    pending_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'IN_TRANSIT'")
    in_transit_orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'DELIVERED'")
    delivered_orders = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"\n📊 Status: Trucks [{idle_trucks} idle, {busy_trucks} busy] | "
          f"Orders [{pending_orders} pending, {in_transit_orders} in-transit, {delivered_orders} delivered]\n")


def main():
    """Main simulation loop."""
    print("=" * 60)
    print("🚛 LOGISTICS FLEET SIMULATION - STARTED")
    print("=" * 60)
    
    # Setup database and seed initial data
    setup_database()
    seed_trucks()
    
    print("\n🔄 Starting simulation loop (1 tick = 1 second)...\n")
    
    tick = 0
    
    try:
        while True:
            tick += 1
            print(f"--- Tick {tick} ---")
            
            # Task A: Generate order every 5 ticks
            if tick % ORDER_GENERATION_INTERVAL == 0:
                generate_random_order()
            
            # Task B: Assign orders to trucks
            assign_orders_to_trucks()
            
            # Task C: Move trucks towards orders
            move_trucks()
            
            # Task D is handled within move_trucks() when distance threshold is met
            
            # Print status every 10 ticks
            if tick % 10 == 0:
                print_status()
            
            # Sleep for 1 second
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Simulation stopped by user")
        print("=" * 60)


if __name__ == "__main__":
    main()

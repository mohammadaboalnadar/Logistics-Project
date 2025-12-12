"""
Logistics Fleet Dashboard Frontend
This Streamlit app visualizes the real-time state of the logistics fleet.
"""

import streamlit as st
import pandas as pd
import sqlite3

# Database configuration
DB_PATH = "logistics.db"


def get_db_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn


@st.fragment(run_every=1)
def auto_refresh_dashboard():
    """Auto-refresh dashboard every second."""
    try:
        conn = get_db_connection()
        
        # Fetch metrics
        pending_orders = pd.read_sql("SELECT COUNT(*) as count FROM orders WHERE status = 'PENDING'", conn)['count'][0]
        active_trucks = pd.read_sql("SELECT COUNT(*) as count FROM trucks WHERE status = 'BUSY'", conn)['count'][0]
        total_delivered = pd.read_sql("SELECT COUNT(*) as count FROM orders WHERE status = 'DELIVERED'", conn)['count'][0]
        
        # Display metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📦 Pending Orders", pending_orders)
        with col2:
            st.metric("🚚 Active Trucks", active_trucks)
        with col3:
            st.metric("✅ Total Delivered", total_delivered)
        
        # Fetch data for map
        trucks_df = pd.read_sql("""
            SELECT id, status, lat, lon, 'truck' as type
            FROM trucks
        """, conn)
        
        orders_df = pd.read_sql("""
            SELECT id, status, lat, lon, 'order' as type
            FROM orders
            WHERE status IN ('PENDING', 'IN_TRANSIT')
        """, conn)
        
        # Create map visualization
        st.subheader("🗺️ Live Fleet Map")
        
        if not trucks_df.empty or not orders_df.empty:
            # Combine trucks and orders into one DataFrame with color column
            map_data = []
            
            # Add trucks (blue)
            for _, truck in trucks_df.iterrows():
                map_data.append({
                    'lat': truck['lat'],
                    'lon': truck['lon'],
                    'color': '#0000FF' if truck['status'] == 'IDLE' else '#00FF00'  # Blue for IDLE, Green for BUSY
                })
            
            # Add orders (red for PENDING, orange for IN_TRANSIT)
            for _, order in orders_df.iterrows():
                map_data.append({
                    'lat': order['lat'],
                    'lon': order['lon'],
                    'color': '#FF0000' if order['status'] == 'PENDING' else '#FFA500'
                })
            
            map_df = pd.DataFrame(map_data)
            
            if not map_df.empty:
                st.map(map_df, color='color')
            else:
                st.info("No trucks or orders to display on map")
        else:
            st.info("No data available yet. Make sure simulation.py is running.")
        
        # Display legend
        st.markdown("""
        **Legend:**
        - 🔵 Blue = Idle Truck
        - 🟢 Green = Busy Truck
        - 🔴 Red = Pending Order
        - 🟠 Orange = In-Transit Order
        """)
        
        # Display orders table
        st.subheader("📋 Live Orders Table")
        orders_table = pd.read_sql("""
            SELECT id, status, lat, lon
            FROM orders
            ORDER BY id DESC
        """, conn)
        
        if not orders_table.empty:
            st.dataframe(orders_table, use_container_width=True, hide_index=True)
        else:
            st.info("No orders yet. Waiting for simulation to generate orders...")
        
        # Display trucks table
        st.subheader("🚛 Live Trucks Table")
        trucks_table = pd.read_sql("""
            SELECT id, status, lat, lon, current_order_id
            FROM trucks
            ORDER BY id
        """, conn)
        
        if not trucks_table.empty:
            st.dataframe(trucks_table, use_container_width=True, hide_index=True)
        else:
            st.info("No trucks yet. Waiting for simulation to initialize...")
        
        conn.close()
        
    except sqlite3.OperationalError as e:
        st.error(f"Database error: {e}")
        st.info("Make sure simulation.py is running to create the database.")
    except Exception as e:
        st.error(f"Error: {e}")


def main():
    """Main dashboard function."""
    st.set_page_config(
        page_title="Logistics Fleet Dashboard",
        page_icon="🚛",
        layout="wide"
    )
    
    st.title("🚛 Logistics Fleet Management Dashboard")
    st.markdown("Real-time visualization of the logistics fleet simulation")
    st.markdown("---")
    
    # Auto-refresh dashboard
    auto_refresh_dashboard()


if __name__ == "__main__":
    main()

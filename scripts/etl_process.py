import json
import psycopg2
import os
from datetime import datetime

# Database connection params
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'analytics_db')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASS = os.getenv('DB_PASSWORD', 'postgres')

def load_data(file_path):
    print(f"Connecting to database {DB_NAME} at {DB_HOST}...")
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        cur = conn.cursor()
    except Exception as e:
        print(f"Failed to connect to DB: {e}")
        return

    print(f"Loading data from {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        events = json.load(f)

    for event in events:
        user = event['user']
        # 1. Insert Dimension: Users
        cur.execute("""
            INSERT INTO analytics.dim_users (user_id, name, registration_date, country, device_type)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (user_id) DO NOTHING;
        """, (user['user_id'], user['name'], user['registration_date'], user['country'], user['device_type']))

        # 2. Insert Dimension: Time
        ts = datetime.fromisoformat(event['timestamp'])
        cur.execute("""
            INSERT INTO analytics.dim_time (event_timestamp, event_date, event_hour, day_of_week, is_weekend)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (event_timestamp) DO NOTHING
            RETURNING time_id;
        """, (ts, ts.date(), ts.hour, ts.weekday(), ts.weekday() >= 5))
        
        result = cur.fetchone()
        if result:
            time_id = result[0]
        else:
            # If timestamp exists, fetch its ID
            cur.execute("SELECT time_id FROM analytics.dim_time WHERE event_timestamp = %s", (ts,))
            time_id = cur.fetchone()[0]

        # 3. Insert Fact: Event
        cur.execute("""
            INSERT INTO analytics.fct_user_events (event_id, user_id, service_id, time_id, event_type, revenue, session_duration_seconds)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (event_id) DO NOTHING;
        """, (event['event_id'], user['user_id'], event['service_id'], time_id, event['event_type'], event['revenue'], event['session_duration_seconds']))

    conn.commit()
    cur.close()
    conn.close()
    print("ETL Process completed successfully! Included records in Star Schema.")

if __name__ == "__main__":
    load_data('data/raw_events.json')

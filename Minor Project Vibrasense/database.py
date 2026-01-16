import sqlite3
import datetime
import os

# Updated to V2 to ensure schema changes apply cleanly
DB_NAME = 'c:/Antigravitty/Minor Project Vibrasense/vibrasense_v2.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Added vibration and temperature columns for graphing
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  timestamp TEXT,
                  type TEXT, 
                  result TEXT, 
                  details TEXT,
                  vibration REAL,
                  temperature REAL)''')
    conn.commit()
    conn.close()

def add_log(scan_type, result, details, vib=None, temp=None):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO history (timestamp, type, result, details, vibration, temperature) VALUES (?, ?, ?, ?, ?, ?)",
              (timestamp, scan_type, result, details, vib, temp))
    conn.commit()
    conn.close()

def get_logs():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM history ORDER BY id DESC LIMIT 50")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_stats():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Counts
    c.execute("SELECT COUNT(*) FROM history")
    total = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM history WHERE result LIKE '%FAULT%' OR result LIKE '%RUSTY%'")
    faults = c.fetchone()[0]
    
    conn.close()
    return {
        'total': total,
        'faults': faults,
        'healthy': total - faults
    }

def get_sensor_history(limit=50):
    """Fetch the last N sensor readings for graphing"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    # Only fetch entries where type is SENSOR
    c.execute("SELECT vibration, temperature, timestamp FROM history WHERE type='SENSOR' ORDER BY id ASC")
    rows = c.fetchall()
    conn.close()
    
    # If we have too many, slice the end (most recent X)
    # But usually we want the tail. 
    # If we ordered by ASC, we get oldest first. 
    # Let's take the last 'limit' items.
    data = [dict(row) for row in rows]
    return data[-limit:]

"""
Simple example of using the Wyld API client.
"""

from wyld_api import WyldAPIClient
from wyld_api.schemas import TemperatureSensorPayload
import time

def main():
    # Initialize the client
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    # Calculate timestamps for the last 24 hours
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    # Example 1: Get raw data
    print("Fetching raw data...")
    raw_data = client.get_device_data(
        dev_id="device_123",
        start_ts=start_ts,
        end_ts=end_ts
    )
    print(f"Received {len(raw_data) if isinstance(raw_data, list) else 1} records")
    
    # Example 2: Get typed data with schema validation
    print("\nFetching validated temperature data...")
    try:
        temperature_data = client.get_device_data(
            dev_id="temp_sensor_456",
            start_ts=start_ts,
            end_ts=end_ts,
            payload_schema=TemperatureSensorPayload,
            validate=True
        )
        
        for reading in temperature_data:
            print(f"Temperature: {reading.temperature}°C")
            if reading.humidity:
                print(f"  Humidity: {reading.humidity}%")
            if reading.battery:
                print(f"  Battery: {reading.battery}%")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

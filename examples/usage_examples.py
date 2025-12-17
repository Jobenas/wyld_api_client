"""
Example usage of WyldAPIClient with custom payload schemas.

This demonstrates how to use the schema validation feature for different
device types with varying codec implementations.
"""

from wyld_api import WyldAPIClient
from wyld_api.schemas import BasePayload, TemperatureSensorPayload, GPSTrackerPayload
from pydantic import Field
from typing import Optional
import time


# Define custom payload schemas for your specific device codecs

class WaterLevelSensorPayload(BasePayload):
    """Custom schema for water level sensor."""
    water_level_cm: float = Field(..., description="Water level in centimeters")
    pressure_kpa: float = Field(..., description="Pressure in kPa")
    battery_voltage: Optional[float] = None


class AssetTrackerPayload(BasePayload):
    """Custom schema for asset tracker with motion detection."""
    latitude: float
    longitude: float
    motion_detected: bool
    battery_percent: int
    last_movement_time: Optional[str] = None


# Example 1: Fetch data without schema validation (raw response)
def example_raw_data():
    """Get raw unvalidated data from the API."""
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    # Calculate timestamps (last 24 hours)
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    # Get raw data without schema
    raw_data = client.get_device_data(
        dev_id="device_123",
        start_ts=start_ts,
        end_ts=end_ts
    )
    
    print("Raw data:", raw_data)
    return raw_data


# Example 2: Fetch data with temperature sensor schema
def example_temperature_sensor():
    """Get validated temperature sensor data."""
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    # Get validated data with temperature sensor schema
    temperature_data = client.get_device_data(
        dev_id="temp_sensor_456",
        start_ts=start_ts,
        end_ts=end_ts,
        payload_schema=TemperatureSensorPayload,
        validate=True
    )
    
    # Now you get typed objects with auto-completion
    for reading in temperature_data:
        print(f"Temperature: {reading.temperature}°C")
        if reading.humidity:
            print(f"Humidity: {reading.humidity}%")
        if reading.battery:
            print(f"Battery: {reading.battery}%")
    
    return temperature_data


# Example 3: Fetch data with GPS tracker schema
def example_gps_tracker():
    """Get validated GPS tracker data."""
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    # Get validated data with GPS tracker schema
    gps_data = client.get_device_data(
        dev_id="gps_tracker_789",
        start_ts=start_ts,
        end_ts=end_ts,
        payload_schema=GPSTrackerPayload,
        validate=True
    )
    
    # Typed objects with validation
    for location in gps_data:
        print(f"Location: ({location.latitude}, {location.longitude})")
        if location.altitude:
            print(f"Altitude: {location.altitude}m")
        if location.speed:
            print(f"Speed: {location.speed} km/h")
    
    return gps_data


# Example 4: Custom device codec with validation
def example_custom_water_sensor():
    """Get validated water level sensor data with custom schema."""
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    # Use your custom schema for specific device codec
    water_data = client.get_device_data(
        dev_id="water_sensor_321",
        start_ts=start_ts,
        end_ts=end_ts,
        payload_schema=WaterLevelSensorPayload,
        validate=True
    )
    
    for reading in water_data:
        print(f"Water Level: {reading.water_level_cm} cm")
        print(f"Pressure: {reading.pressure_kpa} kPa")
        if reading.battery_voltage:
            print(f"Battery: {reading.battery_voltage}V")
    
    return water_data


# Example 5: Error handling with schema validation
def example_with_error_handling():
    """Handle validation errors gracefully."""
    from pydantic import ValidationError
    
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    try:
        # Try to get data with schema validation
        data = client.get_device_data(
            dev_id="device_123",
            start_ts=start_ts,
            end_ts=end_ts,
            payload_schema=TemperatureSensorPayload,
            validate=True
        )
        
        for reading in data:
            print(f"Temperature: {reading.temperature}°C")
            
    except ValidationError as e:
        print(f"Data validation failed: {e}")
        # Fall back to raw data if validation fails
        raw_data = client.get_device_data(
            dev_id="device_123",
            start_ts=start_ts,
            end_ts=end_ts,
            payload_schema=None  # No validation
        )
        print("Falling back to raw data:", raw_data)


# Example 6: Dynamic schema selection based on device type
def example_dynamic_schema_selection():
    """Select schema dynamically based on device type."""
    
    # Map device types to their payload schemas
    DEVICE_SCHEMAS = {
        "temperature": TemperatureSensorPayload,
        "gps": GPSTrackerPayload,
        "water_level": WaterLevelSensorPayload,
        "asset_tracker": AssetTrackerPayload,
    }
    
    client = WyldAPIClient(
        org_id="your_org_id",
        api_token="your_api_token"
    )
    
    # Device info (this could come from a database or config)
    devices = [
        {"id": "device_001", "type": "temperature"},
        {"id": "device_002", "type": "gps"},
        {"id": "device_003", "type": "water_level"},
    ]
    
    end_ts = int(time.time() * 1000)
    start_ts = end_ts - (24 * 60 * 60 * 1000)
    
    for device in devices:
        schema = DEVICE_SCHEMAS.get(device["type"])
        
        data = client.get_device_data(
            dev_id=device["id"],
            start_ts=start_ts,
            end_ts=end_ts,
            payload_schema=schema,
            validate=True if schema else False
        )
        
        print(f"Device {device['id']} ({device['type']}): {len(data)} records")


if __name__ == "__main__":
    print("WyldAPI Client Examples")
    print("=" * 50)
    
    # Uncomment the example you want to run
    # example_raw_data()
    # example_temperature_sensor()
    # example_gps_tracker()
    # example_custom_water_sensor()
    # example_with_error_handling()
    # example_dynamic_schema_selection()

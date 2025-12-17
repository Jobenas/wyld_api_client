from pydantic import BaseModel, Field
from typing import Optional, Any, List
from datetime import datetime


class BasePayload(BaseModel):
    """Base class for all payload schemas. Users should inherit from this."""
    
    class Config:
        extra = "allow"  # Allow extra fields not defined in schema


class Measurement(BaseModel):
    """Base measurement structure."""
    date: str
    value: Optional[Any] = None
    
    class Config:
        extra = "allow"


class DataArray(BaseModel):
    """Base data array structure."""
    measurements: List[Measurement]
    
    class Config:
        extra = "allow"


class DeviceData(BaseModel):
    """Base device data structure."""
    data_array: List[DataArray]
    
    class Config:
        extra = "allow"


class ObjectJSON(BaseModel):
    """Base objectJSON structure."""
    data: DeviceData
    
    class Config:
        extra = "allow"


class DeviceRecord(BaseModel):
    """Base device record structure."""
    objectJSON: ObjectJSON
    
    class Config:
        extra = "allow"


# Example custom payload schemas for different device types
class TemperatureSensorPayload(BasePayload):
    """Example schema for temperature sensor codec."""
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: Optional[float] = Field(None, description="Humidity percentage")
    battery: Optional[int] = Field(None, description="Battery level")


class GPSTrackerPayload(BasePayload):
    """Example schema for GPS tracker codec."""
    latitude: float
    longitude: float
    altitude: Optional[float] = None
    speed: Optional[float] = None
    satellites: Optional[int] = None

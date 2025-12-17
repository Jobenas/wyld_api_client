"""
Basic tests for the Wyld API client.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import json
from wyld_api import WyldAPIClient, BasePayload
from wyld_api.schemas import TemperatureSensorPayload, GPSTrackerPayload
from pydantic import Field, ValidationError


# Mock API response data
MOCK_RAW_RESPONSE = {
    "records": [
        {
            "objectJSON": {
                "payload": {
                    "temperature": 23.5,
                    "humidity": 65.0,
                    "battery": 90
                }
            }
        },
        {
            "objectJSON": {
                "payload": {
                    "temperature": 24.1,
                    "humidity": 63.5,
                    "battery": 88
                }
            }
        }
    ]
}

MOCK_GPS_RESPONSE = {
    "data": [
        {
            "payload": {
                "latitude": 51.5074,
                "longitude": -0.1278,
                "altitude": 10.5,
                "speed": 5.0,
                "satellites": 8
            }
        }
    ]
}

MOCK_LIST_RESPONSE = [
    {
        "objectJSON": {
            "decoded_payload": {
                "temperature": 22.3,
                "humidity": 70.0
            }
        }
    }
]


class TestWyldAPIClient:
    """Test cases for WyldAPIClient."""
    
    def test_client_initialization(self):
        """Test that client can be initialized."""
        client = WyldAPIClient(
            org_id="test_org",
            api_token="test_token"
        )
        assert client.org_id == "test_org"
        assert client.api_token == "test_token"
    
    def test_generate_url(self):
        """Test URL generation."""
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        url = client.generate_url("device_123", 1000, 2000)
        
        expected = "https://groundlink.wyldnetworks.com/api/devicedata/test_org/device/device_123/from/1000/to/2000"
        assert url == expected
    
    def test_custom_payload_schema(self):
        """Test that custom payload schemas can be defined."""
        
        class CustomPayload(BasePayload):
            value: float = Field(..., description="Test value")
            status: str = "active"
        
        # Test instantiation
        payload = CustomPayload(value=42.5)
        assert payload.value == 42.5
        assert payload.status == "active"
    
    def test_generate_headers(self):
        """Test header generation."""
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        headers = client.generate_headers("device_123", 1000, 2000)
        
        # Check that required headers are present
        assert "authorization" in headers
        assert "credential" in headers
        assert "signature" in headers
        assert "signedheaders" in headers
        assert "x-wtl-ts" in headers
        
        # Check values
        assert headers["authorization"] == "WTL1-HMAC-SHA256"
        assert headers["credential"] == "test_org/get"
        assert headers["signedheaders"] == "credential;x-wtl-ts"
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_raw(self, mock_get):
        """Test getting raw device data without schema validation."""
        # Setup mock
        mock_response = Mock()
        mock_response.json.return_value = MOCK_RAW_RESPONSE
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        data = client.get_device_data("device_123", 1000, 2000)
        
        # Verify
        assert data == MOCK_RAW_RESPONSE
        assert "records" in data
        assert len(data["records"]) == 2
        mock_get.assert_called_once()
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_with_schema(self, mock_get):
        """Test getting device data with schema validation."""
        # Setup mock
        mock_response = Mock()
        mock_response.json.return_value = MOCK_RAW_RESPONSE
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        data = client.get_device_data(
            "device_123", 1000, 2000,
            payload_schema=TemperatureSensorPayload,
            validate=True
        )
        
        # Verify
        assert isinstance(data, list)
        assert len(data) == 2
        assert all(isinstance(item, TemperatureSensorPayload) for item in data)
        assert data[0].temperature == 23.5
        assert data[0].humidity == 65.0
        assert data[0].battery == 90
        assert data[1].temperature == 24.1
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_gps_schema(self, mock_get):
        """Test getting GPS data with GPS schema."""
        # Setup mock
        mock_response = Mock()
        mock_response.json.return_value = MOCK_GPS_RESPONSE
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        data = client.get_device_data(
            "gps_tracker", 1000, 2000,
            payload_schema=GPSTrackerPayload,
            validate=True
        )
        
        # Verify
        assert isinstance(data, list)
        assert len(data) == 1
        assert isinstance(data[0], GPSTrackerPayload)
        assert data[0].latitude == 51.5074
        assert data[0].longitude == -0.1278
        assert data[0].altitude == 10.5
        assert data[0].speed == 5.0
        assert data[0].satellites == 8
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_list_response(self, mock_get):
        """Test handling list response format."""
        # Setup mock
        mock_response = Mock()
        mock_response.json.return_value = MOCK_LIST_RESPONSE
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        data = client.get_device_data(
            "device_456", 1000, 2000,
            payload_schema=TemperatureSensorPayload,
            validate=True
        )
        
        # Verify
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0].temperature == 22.3
        assert data[0].humidity == 70.0
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_validation_error(self, mock_get):
        """Test handling validation errors."""
        # Setup mock with invalid data
        invalid_response = {
            "records": [
                {
                    "objectJSON": {
                        "payload": {
                            "invalid_field": "not a temperature"
                        }
                    }
                }
            ]
        }
        mock_response = Mock()
        mock_response.json.return_value = invalid_response
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute and verify exception
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        with pytest.raises(ValidationError):
            client.get_device_data(
                "device_789", 1000, 2000,
                payload_schema=TemperatureSensorPayload,
                validate=True
            )
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_http_error(self, mock_get):
        """Test handling HTTP errors."""
        # Setup mock to raise HTTP error
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("404 Not Found")
        mock_get.return_value = mock_response
        
        # Execute and verify exception
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        with pytest.raises(Exception):
            client.get_device_data("device_999", 1000, 2000)
    
    @patch('wyld_api.client.requests.get')
    def test_get_device_data_no_validation(self, mock_get):
        """Test getting data with schema but validation disabled."""
        # Setup mock
        mock_response = Mock()
        mock_response.json.return_value = MOCK_RAW_RESPONSE
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        data = client.get_device_data(
            "device_123", 1000, 2000,
            payload_schema=TemperatureSensorPayload,
            validate=False
        )
        
        # Verify - should return raw data even with schema
        assert data == MOCK_RAW_RESPONSE
        assert not isinstance(data, list) or not isinstance(data[0], TemperatureSensorPayload)
    
    def test_extract_payload_data_objectjson_payload(self):
        """Test payload extraction from objectJSON.payload."""
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        record = {
            "objectJSON": {
                "payload": {"temperature": 25.0}
            }
        }
        result = client._extract_payload_data(record)
        assert result == {"temperature": 25.0}
    
    def test_extract_payload_data_decoded_payload(self):
        """Test payload extraction from decoded_payload."""
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        record = {
            "objectJSON": {
                "decoded_payload": {"temperature": 26.0}
            }
        }
        result = client._extract_payload_data(record)
        assert result == {"temperature": 26.0}
    
    def test_extract_payload_data_root_level(self):
        """Test payload extraction from root level."""
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        record = {
            "payload": {"temperature": 27.0}
        }
        result = client._extract_payload_data(record)
        assert result == {"temperature": 27.0}
    
    def test_extract_payload_data_fallback(self):
        """Test payload extraction fallback to whole record."""
        client = WyldAPIClient(org_id="test_org", api_token="test_token")
        record = {
            "temperature": 28.0,
            "custom_field": "value"
        }
        result = client._extract_payload_data(record)
        assert result == record


class TestSchemas:
    """Test cases for schema classes."""
    
    def test_base_payload(self):
        """Test BasePayload allows extra fields."""
        payload = BasePayload(extra_field="value", another_field=123)  # type: ignore
        assert payload.model_extra is not None
        assert payload.model_extra.get("extra_field") == "value"
        assert payload.model_extra.get("another_field") == 123
    
    def test_temperature_sensor_payload(self):
        """Test TemperatureSensorPayload validation."""
        payload = TemperatureSensorPayload(
            temperature=25.5,
            humidity=60.0,
            battery=85
        )
        
        assert payload.temperature == 25.5
        assert payload.humidity == 60.0
        assert payload.battery == 85
    
    def test_temperature_sensor_payload_optional_fields(self):
        """Test TemperatureSensorPayload with optional fields."""
        payload = TemperatureSensorPayload(temperature=25.5, humidity=None, battery=None)
        assert payload.temperature == 25.5
        assert payload.humidity is None
        assert payload.battery is None
    
    def test_temperature_sensor_payload_extra_fields(self):
        """Test TemperatureSensorPayload allows extra fields."""
        payload = TemperatureSensorPayload(
            temperature=25.5,
            humidity=None,
            battery=None,
            custom_sensor="CO2",  # type: ignore[call-arg]
            co2_level=400  # type: ignore[call-arg]
        )
        assert payload.temperature == 25.5
        assert payload.model_extra is not None
        assert payload.model_extra.get("custom_sensor") == "CO2"
        assert payload.model_extra.get("co2_level") == 400
    
    def test_gps_tracker_payload(self):
        """Test GPSTrackerPayload validation."""
        payload = GPSTrackerPayload(
            latitude=51.5074,
            longitude=-0.1278,
            altitude=10.5,
            speed=5.0
        )
        
        assert payload.latitude == 51.5074
        assert payload.longitude == -0.1278
        assert payload.altitude == 10.5
        assert payload.speed == 5.0
    
    def test_gps_tracker_payload_required_only(self):
        """Test GPSTrackerPayload with only required fields."""
        payload = GPSTrackerPayload(
            latitude=51.5074,
            longitude=-0.1278
        )
        assert payload.latitude == 51.5074
        assert payload.longitude == -0.1278
        assert payload.altitude is None
        assert payload.speed is None
        assert payload.satellites is None
    
    def test_custom_schema_validation(self):
        """Test creating and validating custom schema."""
        class WaterLevelPayload(BasePayload):
            water_level_cm: float
            pressure_kpa: float
            battery_voltage: float = Field(ge=0, le=5)
        
        payload = WaterLevelPayload(
            water_level_cm=150.5,
            pressure_kpa=101.3,
            battery_voltage=3.7
        )
        
        assert payload.water_level_cm == 150.5
        assert payload.pressure_kpa == 101.3
        assert payload.battery_voltage == 3.7
        
        # Test validation error
        with pytest.raises(ValidationError):
            WaterLevelPayload(
                water_level_cm=150.5,
                pressure_kpa=101.3,
                battery_voltage=10.0  # Invalid: > 5
            )


class TestIntegration:
    """Integration tests combining multiple components."""
    
    @patch('wyld_api.client.requests.get')
    def test_end_to_end_temperature_flow(self, mock_get):
        """Test complete flow from API call to typed object."""
        # Setup
        mock_response = Mock()
        mock_response.json.return_value = {
            "records": [
                {
                    "objectJSON": {
                        "payload": {
                            "temperature": 21.5,
                            "humidity": 55.0,
                            "battery": 95,
                            "extra_sensor": "value"
                        }
                    }
                }
            ]
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Execute
        client = WyldAPIClient(org_id="my_org", api_token="secret_token")
        data = client.get_device_data(
            "temp_sensor_001",
            1000000,
            2000000,
            payload_schema=TemperatureSensorPayload,
            validate=True
        )
        
        # Verify
        assert len(data) == 1
        reading = data[0]
        assert isinstance(reading, TemperatureSensorPayload)
        assert reading.temperature == 21.5
        assert reading.humidity == 55.0
        assert reading.battery == 95
        # Extra fields should be preserved
        assert reading.model_extra is not None
        assert reading.model_extra.get("extra_sensor") == "value"
        
        # Verify API was called correctly
        call_args = mock_get.call_args
        url = call_args[0][0]
        assert "my_org" in url
        assert "temp_sensor_001" in url
        assert "1000000" in url
        assert "2000000" in url


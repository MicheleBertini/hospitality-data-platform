import json
from unittest.mock import patch, Mock

import pandas as pd
import pytest
import requests

from src.ingestion.weather import (
    extract_weather_data,
    transform_weather_data,
    validate_weather_data,
    save_raw_data,
    save_processed_data
)


# ==========================================
# 1. TEST FIXTURES
# ==========================================

@pytest.fixture
def valid_weather_df():
    """Create a valid synthetic weather dataset."""

    return pd.DataFrame({
        "date": pd.to_datetime([
            "2025-01-01",
            "2025-01-02"
        ]),
        "temperature_max": [8.0, 7.7],
        "temperature_min": [-2.1, 1.5],
        "precipitation_mm": [0.0, 0.7]
    })


# ==========================================
# 2. DATA TRANSFORMATION TESTS
# ==========================================

def test_transform_weather_data():
    """Verify the transformation of raw weather data."""

    raw_data = {
        "daily": {
            "time": ["2025-01-01", "2025-01-02"],
            "temperature_2m_max": [8.0, 7.7],
            "temperature_2m_min": [-2.1, 1.5],
            "precipitation_sum": [0.0, 0.7]
        }
    }

    df = transform_weather_data(raw_data)

    assert isinstance(df, pd.DataFrame)

    assert len(df) == 2

    assert list(df.columns) == [
        "date",
        "temperature_max",
        "temperature_min",
        "precipitation_mm"
    ]

    assert pd.api.types.is_datetime64_any_dtype(df["date"])

    assert df.loc[0, "temperature_max"] == 8.0


# ==========================================
# 3. DATA QUALITY TESTS
# ==========================================

def test_valid_weather_data(valid_weather_df):
    """Valid data should pass all quality checks."""

    validate_weather_data(valid_weather_df)


def test_empty_dataset(valid_weather_df):
    """An empty dataset should raise a ValueError."""

    df = valid_weather_df.iloc[0:0].copy()

    with pytest.raises(ValueError, match="The dataset is empty"):
        validate_weather_data(df)


def test_missing_values(valid_weather_df):
    """Missing values should raise a ValueError."""

    valid_weather_df.loc[0, "temperature_max"] = float("nan")

    with pytest.raises(ValueError, match="Missing values detected"):
        validate_weather_data(valid_weather_df)


def test_duplicate_dates(valid_weather_df):
    """Duplicate dates should raise a ValueError."""

    valid_weather_df.loc[1, "date"] = valid_weather_df.loc[0, "date"]

    with pytest.raises(ValueError, match="Duplicate dates detected"):
        validate_weather_data(valid_weather_df)


def test_invalid_temperature(valid_weather_df):
    """Maximum temperature below minimum should raise a ValueError."""

    valid_weather_df.loc[0, "temperature_max"] = -10.0

    with pytest.raises(ValueError, match="Invalid temperature values"):
        validate_weather_data(valid_weather_df)


def test_negative_precipitation(valid_weather_df):
    """Negative precipitation should raise a ValueError."""

    valid_weather_df.loc[0, "precipitation_mm"] = -5.0

    with pytest.raises(ValueError, match="Negative precipitation values"):
        validate_weather_data(valid_weather_df)


# ==========================================
# 4. API EXTRACTION TESTS
# ==========================================

def test_extract_weather_data():
    """Test API extraction using a mocked HTTP response."""

    expected_data = {
        "daily": {
            "time": ["2025-01-01", "2025-01-02"],
            "temperature_2m_max": [8.0, 7.7],
            "temperature_2m_min": [-2.1, 1.5],
            "precipitation_sum": [0.0, 0.7]
        }
    }

    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": 45.45,
        "longitude": 8.62
    }

    mock_response = Mock()

    mock_response.status_code = 200

    mock_response.json.return_value = expected_data

    with patch(
        "src.ingestion.weather.requests.get",
        return_value=mock_response
    ) as mock_get:

        result = extract_weather_data(url, params)

        assert result == expected_data

        mock_get.assert_called_once_with(
            url,
            params=params,
            timeout=30
        )

        mock_response.raise_for_status.assert_called_once()

        mock_response.json.assert_called_once()


# ==========================================
# 5. API ERROR HANDLING TESTS
# ==========================================

def test_api_server_error():
    """An HTTP 500 response should raise an HTTPError."""

    mock_response = Mock()

    mock_response.status_code = 500

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("500 Server Error")
    )

    with patch(
        "src.ingestion.weather.requests.get",
        return_value=mock_response
    ):

        with pytest.raises(
            requests.exceptions.HTTPError,
            match="500 Server Error"
        ):
            extract_weather_data("https://example.com", {})

        mock_response.json.assert_not_called()


def test_api_bad_request():
    """An HTTP 400 response should raise an HTTPError."""

    mock_response = Mock()

    mock_response.status_code = 400

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("400 Bad Request")
    )

    with patch(
        "src.ingestion.weather.requests.get",
        return_value=mock_response
    ):

        with pytest.raises(
            requests.exceptions.HTTPError,
            match="400 Bad Request"
        ):
            extract_weather_data("https://example.com", {})

        mock_response.json.assert_not_called()


def test_api_timeout():
    """An API timeout should raise a Timeout exception."""

    with patch(
        "src.ingestion.weather.requests.get",
        side_effect=requests.exceptions.Timeout(
            "API request timed out"
        )
    ):

        with pytest.raises(
            requests.exceptions.Timeout,
            match="API request timed out"
        ):
            extract_weather_data("https://example.com", {})


def test_api_connection_error():
    """A connection failure should raise a ConnectionError."""

    with patch(
        "src.ingestion.weather.requests.get",
        side_effect=requests.exceptions.ConnectionError(
            "Unable to connect to API"
        )
    ):

        with pytest.raises(
            requests.exceptions.ConnectionError,
            match="Unable to connect to API"
        ):
            extract_weather_data("https://example.com", {})


# ==========================================
# 6. DATA STORAGE TESTS
# ==========================================

def test_save_raw_data(tmp_path):
    """Verify that raw weather data is correctly saved as JSON."""

    # Arrange
    raw_data = {
        "daily": {
            "time": ["2025-01-01", "2025-01-02"],
            "temperature_2m_max": [8.0, 7.7],
            "temperature_2m_min": [-2.1, 1.5],
            "precipitation_sum": [0.0, 0.7]
        }
    }

    output_path = tmp_path / "raw" / "weather.json"

    # Act
    save_raw_data(raw_data, output_path)

    # Assert: verify that the file exists
    assert output_path.exists()
    assert output_path.is_file()

    # Read the saved JSON
    with open(output_path, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    # Verify that no information was lost
    assert saved_data == raw_data


def test_save_processed_data(valid_weather_df, tmp_path):
    """Verify that processed weather data is correctly saved as CSV."""

    # Arrange
    output_path = tmp_path / "processed" / "weather.csv"

    # Act
    save_processed_data(valid_weather_df, output_path)

    # Assert: verify that the file exists
    assert output_path.exists()
    assert output_path.is_file()

    # Read the saved CSV
    saved_df = pd.read_csv(
        output_path,
        parse_dates=["date"]
    )

    # Verify that the saved data matches the original DataFrame
    pd.testing.assert_frame_equal(
        saved_df,
        valid_weather_df
    )
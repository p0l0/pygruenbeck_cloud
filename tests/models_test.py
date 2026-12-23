"""Tests for the pygruenbeck_cloud models."""

import json

import pytest

from pygruenbeck_cloud.models import DailyUsageEntry, Device

from tests.conftest import FakeApi

ERROR = {
    "isResolved": False,
    "message": "Maintenance due!",
    "description": "",
    "type": "warning",
    "errorCode": 1,
}


@pytest.fixture(name="response")
def response_fixture(fake_api: FakeApi) -> dict:
    """Return the device information of a SE device."""
    return json.loads(fake_api.get_device_infos_se_response())


@pytest.mark.parametrize("attribute", ["salt", "water"])
def test_update_from_dict_keeps_measurements(response: dict, attribute: str):
    """Updating the device must work after measurements have been loaded."""
    entries = DailyUsageEntry.schema().load(
        [
            {"date": "2025-01-01", "value": 123},
            {"date": "2025-01-02", "value": 0},
        ],
        many=True,
    )
    device = Device.from_dict(response)
    setattr(device, attribute, entries)

    device = device.update_from_dict(response)

    assert getattr(device, attribute) == entries


@pytest.mark.parametrize(
    ("key", "attribute", "value"),
    [
        ("errors", "errors", [ERROR | {"date": "2025-11-18T08:15:30.123"}]),
        ("timeZone", "time_zone", "+02:00"),
        ("lastService", "last_service", "2025-11-18"),
    ],
)
def test_update_from_dict_keeps_values_missing_in_response(
    response: dict, key: str, attribute: str, value
):
    """A value the response leaves out stays as it was."""
    device = Device.from_dict(response | {key: value})
    expected = getattr(device, attribute)
    assert expected is not None

    response.pop(key, None)
    device = device.update_from_dict(response)

    assert getattr(device, attribute) == expected

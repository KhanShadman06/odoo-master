from pydantic import BaseModel, Field, IPvAnyAddress, validator
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


def _normalize_ip_value(value, *, field_name: str, required: bool, allow_empty: bool) -> Optional[str]:
    """Strip whitespace, optionally allow empty values, and validate IP syntax."""
    if value is None:
        if required:
            raise ValueError(f"{field_name.replace('_', ' ')} is required")
        return value

    if isinstance(value, str):
        value = value.strip()
        if not value:
            if allow_empty:
                return None
            raise ValueError(f"{field_name.replace('_', ' ')} cannot be empty")

    try:
        IPvAnyAddress(value)
    except ValueError as exc:
        raise ValueError(f"Invalid {field_name.replace('_', ' ')}: {value}") from exc

    return str(value)


class DeviceBase(BaseModel):
    """Base device schema"""
    hostname: str = Field(..., min_length=1, max_length=255)
    ip_address: str
    management_ip: Optional[str] = None
    device_type: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    os_version: Optional[str] = None
    serial_number: Optional[str] = None
    location: Optional[str] = None
    site_id: Optional[UUID] = None
    credentials_id: Optional[UUID] = None
    custom_attributes: Optional[Dict[str, Any]] = None

    @validator("ip_address", pre=True)
    def validate_required_ip(cls, value):
        return _normalize_ip_value(
            value,
            field_name="ip_address",
            required=True,
            allow_empty=False
        )

    @validator("management_ip", pre=True)
    def validate_optional_ip(cls, value):
        return _normalize_ip_value(
            value,
            field_name="management_ip",
            required=False,
            allow_empty=True
        )


class DeviceCreate(DeviceBase):
    """Schema for creating a device"""
    pass


class DeviceUpdate(BaseModel):
    """Schema for updating a device"""
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    management_ip: Optional[str] = None
    device_type: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    os_version: Optional[str] = None
    serial_number: Optional[str] = None
    location: Optional[str] = None
    site_id: Optional[UUID] = None
    status: Optional[str] = None
    credentials_id: Optional[UUID] = None
    custom_attributes: Optional[Dict[str, Any]] = None

    @validator("ip_address", pre=True)
    def validate_optional_ip_address(cls, value):
        return _normalize_ip_value(
            value,
            field_name="ip_address",
            required=False,
            allow_empty=False
        )

    @validator("management_ip", pre=True)
    def validate_optional_management_ip(cls, value):
        return _normalize_ip_value(
            value,
            field_name="management_ip",
            required=False,
            allow_empty=True
        )


class DeviceResponse(DeviceBase):
    """Schema for device response"""
    id: UUID
    status: str
    last_discovered: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DeviceListResponse(BaseModel):
    """Schema for device list response"""
    devices: List[DeviceResponse]
    total: int
    skip: int
    limit: int


class DeviceWithNeighbors(DeviceResponse):
    """Schema for device with neighbor information"""
    neighbors: List[DeviceResponse] = []


class InterfaceBase(BaseModel):
    """Base interface schema"""
    name: str
    description: Optional[str] = None
    mac_address: Optional[str] = None
    ip_addresses: Optional[List[str]] = None
    speed: Optional[int] = None
    mtu: Optional[int] = None
    status: Optional[str] = None
    duplex: Optional[str] = None
    vlan_id: Optional[int] = None
    interface_type: Optional[str] = None


class InterfaceResponse(InterfaceBase):
    """Schema for interface response"""
    id: UUID
    device_id: UUID
    last_change: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

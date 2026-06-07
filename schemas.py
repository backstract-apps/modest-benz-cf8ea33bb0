from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DistrictStatusSnapshots(BaseModel):
    district: str
    safety_status: str
    active_alert_id: Optional[Union[int, float]]=None
    flood_risk_level: Optional[str]=None
    dengue_risk_level: Optional[str]=None
    rain_status: Optional[str]=None
    snapshotted_at_dt: Any


class ReadDistrictStatusSnapshots(BaseModel):
    district: str
    safety_status: str
    active_alert_id: Optional[Union[int, float]]=None
    flood_risk_level: Optional[str]=None
    dengue_risk_level: Optional[str]=None
    rain_status: Optional[str]=None
    snapshotted_at_dt: Any
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    risk_alert_id: Optional[Union[int, float]]=None
    sos_event_id: Optional[Union[int, float]]=None
    title: str
    body: str
    district: Optional[str]=None
    notification_type: str
    is_read: int
    sent_at_dt: Any


class ReadNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    risk_alert_id: Optional[Union[int, float]]=None
    sos_event_id: Optional[Union[int, float]]=None
    title: str
    body: str
    district: Optional[str]=None
    notification_type: str
    is_read: int
    sent_at_dt: Any
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    phone_number: Optional[str]=None
    district: Optional[str]=None
    village: Optional[str]=None
    role: str


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    phone_number: Optional[str]=None
    district: Optional[str]=None
    village: Optional[str]=None
    role: str
    class Config:
        from_attributes = True


class RiskAlerts(BaseModel):
    sensor_reading_id: Optional[Union[int, float]]=None
    alert_type: str
    district: str
    risk_level: str
    status: str
    triggered_at_dt: Any
    resolved_at_dt: Optional[Any]=None


class ReadRiskAlerts(BaseModel):
    sensor_reading_id: Optional[Union[int, float]]=None
    alert_type: str
    district: str
    risk_level: str
    status: str
    triggered_at_dt: Any
    resolved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SensorReadings(BaseModel):
    sensor_type: str
    district: str
    location_village: Optional[str]=None
    water_level_percent: Optional[float]=None
    mosquito_count: Optional[Union[int, float]]=None
    temperature_celsius: Optional[float]=None
    humidity_percent: Optional[float]=None
    river_condition: Optional[str]=None
    recorded_at_dt: Any


class ReadSensorReadings(BaseModel):
    sensor_type: str
    district: str
    location_village: Optional[str]=None
    water_level_percent: Optional[float]=None
    mosquito_count: Optional[Union[int, float]]=None
    temperature_celsius: Optional[float]=None
    humidity_percent: Optional[float]=None
    river_condition: Optional[str]=None
    recorded_at_dt: Any
    class Config:
        from_attributes = True


class SosEvents(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    location_label: Optional[str]=None
    status: str
    acknowledged_by: Optional[Union[int, float]]=None
    created_at_dt: Any
    acknowledged_at_dt: Optional[Any]=None


class ReadSosEvents(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    location_label: Optional[str]=None
    status: str
    acknowledged_by: Optional[Union[int, float]]=None
    created_at_dt: Any
    acknowledged_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSensorReadings(BaseModel):
    sensor_type: str = Field(..., max_length=20)
    district: str = Field(..., max_length=100)
    location_village: Optional[str]=None
    water_level_percent: Optional[Any]=None
    mosquito_count: Optional[int]=None
    temperature_celsius: Optional[Any]=None
    humidity_percent: Optional[Any]=None
    river_condition: Optional[str]=None
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutSensorReadingsId(BaseModel):
    id: str = Field(..., max_length=100)
    sensor_type: str = Field(..., max_length=20)
    district: str = Field(..., max_length=100)
    location_village: Optional[str]=None
    water_level_percent: Optional[Any]=None
    mosquito_count: Optional[int]=None
    temperature_celsius: Optional[Any]=None
    humidity_percent: Optional[Any]=None
    river_condition: Optional[str]=None
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    district: Optional[str]=None
    village: Optional[str]=None
    role: str = Field(..., max_length=20)

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    district: Optional[str]=None
    village: Optional[str]=None
    role: str = Field(..., max_length=20)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRiskAlerts(BaseModel):
    sensor_reading_id: Optional[Union[int, float]]=None
    alert_type: str = Field(..., max_length=20)
    district: str = Field(..., max_length=100)
    risk_level: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    triggered_at_dt: str = Field(..., max_length=100)
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRiskAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    sensor_reading_id: Optional[Union[int, float]]=None
    alert_type: str = Field(..., max_length=20)
    district: str = Field(..., max_length=100)
    risk_level: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    triggered_at_dt: str = Field(..., max_length=100)
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSosEvents(BaseModel):
    user_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    location_label: Optional[str]=None
    status: str = Field(..., max_length=20)
    acknowledged_by: Optional[Union[int, float]]=None
    created_at_dt: str = Field(..., max_length=100)
    acknowledged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSosEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    location_label: Optional[str]=None
    status: str = Field(..., max_length=20)
    acknowledged_by: Optional[Union[int, float]]=None
    created_at_dt: str = Field(..., max_length=100)
    acknowledged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDistrictStatusSnapshots(BaseModel):
    district: str = Field(..., max_length=100)
    safety_status: str = Field(..., max_length=20)
    active_alert_id: Optional[Union[int, float]]=None
    flood_risk_level: Optional[str]=None
    dengue_risk_level: Optional[str]=None
    rain_status: Optional[str]=None
    snapshotted_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDistrictStatusSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    district: str = Field(..., max_length=100)
    safety_status: str = Field(..., max_length=20)
    active_alert_id: Optional[Union[int, float]]=None
    flood_risk_level: Optional[str]=None
    dengue_risk_level: Optional[str]=None
    rain_status: Optional[str]=None
    snapshotted_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    risk_alert_id: Optional[Union[int, float]]=None
    sos_event_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    district: Optional[str]=None
    notification_type: str = Field(..., max_length=30)
    is_read: Union[int, float] = Field(...)
    sent_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    risk_alert_id: Optional[Union[int, float]]=None
    sos_event_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    district: Optional[str]=None
    notification_type: str = Field(..., max_length=30)
    is_read: Union[int, float] = Field(...)
    sent_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSensorReadingsIdQueryParams(BaseModel):
    """Query parameter validation for get_sensor_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSensorReadingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sensor_readings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRiskAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_risk_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRiskAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_risk_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDistrictStatusSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_district_status_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDistrictStatusSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_district_status_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

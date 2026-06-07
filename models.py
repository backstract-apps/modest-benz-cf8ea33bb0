from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class DistrictStatusSnapshots(Base):
    __tablename__ = "district_status_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    district = Column(String)
    safety_status = Column(String)
    active_alert_id = Column(Integer, nullable=True)
    flood_risk_level = Column(String, nullable=True)
    dengue_risk_level = Column(String, nullable=True)
    rain_status = Column(String, nullable=True)
    snapshotted_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    risk_alert_id = Column(Integer, nullable=True)
    sos_event_id = Column(Integer, nullable=True)
    title = Column(String)
    body = Column(String)
    district = Column(String, nullable=True)
    notification_type = Column(String)
    is_read = Column(Integer)
    sent_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    phone_number = Column(String, nullable=True)
    district = Column(String, nullable=True)
    village = Column(String, nullable=True)
    role = Column(String)


class RiskAlerts(Base):
    __tablename__ = "risk_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sensor_reading_id = Column(Integer, nullable=True)
    alert_type = Column(String)
    district = Column(String)
    risk_level = Column(String)
    status = Column(String)
    triggered_at_dt = Column(DateTime, server_default=text_sql("now()"))
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SensorReadings(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sensor_type = Column(String)
    district = Column(String)
    location_village = Column(String, nullable=True)
    water_level_percent = Column(Float, nullable=True)
    mosquito_count = Column(Integer, nullable=True)
    temperature_celsius = Column(Float, nullable=True)
    humidity_percent = Column(Float, nullable=True)
    river_condition = Column(String, nullable=True)
    recorded_at_dt = Column(DateTime, server_default=text_sql("now()"))


class SosEvents(Base):
    __tablename__ = "sos_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    latitude = Column(Float)
    longitude = Column(Float)
    location_label = Column(String, nullable=True)
    status = Column(String)
    acknowledged_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))
    acknowledged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



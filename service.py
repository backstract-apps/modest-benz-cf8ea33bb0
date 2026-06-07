from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtYXJ1Zm11bnNoaWJsb2dzcG9ydEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJjMTQ1Y2VhZmI3ZjA0OTRjYWM1MjMxNDI1YTc0ZmI1OSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTE0IiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJNYXJ1Zk11bnNoaSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTQ0NzEwNiwgImV4cGlyeV90aW1lIjogMTc4MTQ0NzEwNn0uEkdL_lQv19NHOwkbogVA_7dcDo0spd8w05jC-zqVg9XoGE99e2CHXHTyaYkM6RJiv7AGeV_BQU-K0Vsol18E",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c9b8a1b5e2974b58a74bc5efaeb638ef",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dToETN7bE4h5vVd1f1_juGGjf61e3MY0sCrlUD9gdbo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_district_status_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.DistrictStatusSnapshots)

    district_status_snapshots_all = query.all()
    district_status_snapshots_all = (
        [new_data.to_dict() for new_data in district_status_snapshots_all]
        if district_status_snapshots_all
        else district_status_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"district_status_snapshots_all": district_status_snapshots_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_sensor_readings(
    request: Request,
    db: Session,
):

    query = db.query(models.SensorReadings)

    sensor_readings_all = query.all()
    sensor_readings_all = (
        [new_data.to_dict() for new_data in sensor_readings_all]
        if sensor_readings_all
        else sensor_readings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sensor_readings_all": sensor_readings_all},
    }
    return res


async def get_sensor_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SensorReadings)
    query = query.filter(and_(models.SensorReadings.id == id))

    sensor_readings_one = query.first()

    sensor_readings_one = (
        (
            sensor_readings_one.to_dict()
            if hasattr(sensor_readings_one, "to_dict")
            else vars(sensor_readings_one)
        )
        if sensor_readings_one
        else sensor_readings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sensor_readings_one": sensor_readings_one},
    }
    return res


async def post_sensor_readings(
    request: Request,
    db: Session,
    raw_data: schemas.PostSensorReadings,
):
    sensor_type: str = raw_data.sensor_type
    district: str = raw_data.district
    location_village: str = raw_data.location_village
    water_level_percent: float = raw_data.water_level_percent
    mosquito_count: Union[int, float] = raw_data.mosquito_count
    temperature_celsius: float = raw_data.temperature_celsius
    humidity_percent: float = raw_data.humidity_percent
    river_condition: str = raw_data.river_condition
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "district": district,
        "sensor_type": sensor_type,
        "mosquito_count": mosquito_count,
        "recorded_at_dt": recorded_at_dt,
        "river_condition": river_condition,
        "humidity_percent": humidity_percent,
        "location_village": location_village,
        "temperature_celsius": temperature_celsius,
        "water_level_percent": water_level_percent,
    }
    new_sensor_readings = models.SensorReadings(**record_to_be_added)
    db.add(new_sensor_readings)
    db.commit()
    db.refresh(new_sensor_readings)
    sensor_readings_inserted_record = new_sensor_readings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sensor_readings_inserted_record": sensor_readings_inserted_record},
    }
    return res


async def put_sensor_readings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSensorReadingsId,
):
    id: str = raw_data.id
    sensor_type: str = raw_data.sensor_type
    district: str = raw_data.district
    location_village: str = raw_data.location_village
    water_level_percent: float = raw_data.water_level_percent
    mosquito_count: Union[int, float] = raw_data.mosquito_count
    temperature_celsius: float = raw_data.temperature_celsius
    humidity_percent: float = raw_data.humidity_percent
    river_condition: str = raw_data.river_condition
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.SensorReadings)
    query = query.filter(and_(models.SensorReadings.id == id))
    sensor_readings_edited_record = query.first()

    if sensor_readings_edited_record:
        for key, value in {
            "id": id,
            "district": district,
            "sensor_type": sensor_type,
            "mosquito_count": mosquito_count,
            "recorded_at_dt": recorded_at_dt,
            "river_condition": river_condition,
            "humidity_percent": humidity_percent,
            "location_village": location_village,
            "temperature_celsius": temperature_celsius,
            "water_level_percent": water_level_percent,
        }.items():
            setattr(sensor_readings_edited_record, key, value)

        db.commit()

        db.refresh(sensor_readings_edited_record)

        sensor_readings_edited_record = (
            sensor_readings_edited_record.to_dict()
            if hasattr(sensor_readings_edited_record, "to_dict")
            else vars(sensor_readings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sensor_readings_edited_record": sensor_readings_edited_record},
    }
    return res


async def get_sos_events(
    request: Request,
    db: Session,
):

    query = db.query(models.SosEvents)

    sos_events_all = query.all()
    sos_events_all = (
        [new_data.to_dict() for new_data in sos_events_all]
        if sos_events_all
        else sos_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_all": sos_events_all},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    district: str = raw_data.district
    village: str = raw_data.village
    role: str = raw_data.role

    record_to_be_added = {
        "name": name,
        "role": role,
        "user_id": user_id,
        "village": village,
        "district": district,
        "phone_number": phone_number,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    district: str = raw_data.district
    village: str = raw_data.village
    role: str = raw_data.role

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "role": role,
            "user_id": user_id,
            "village": village,
            "district": district,
            "phone_number": phone_number,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def delete_sensor_readings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SensorReadings)
    query = query.filter(and_(models.SensorReadings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sensor_readings_deleted = record_to_delete.to_dict()
    else:
        sensor_readings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sensor_readings_deleted": sensor_readings_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_risk_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.RiskAlerts)

    risk_alerts_all = query.all()
    risk_alerts_all = (
        [new_data.to_dict() for new_data in risk_alerts_all]
        if risk_alerts_all
        else risk_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risk_alerts_all": risk_alerts_all},
    }
    return res


async def get_risk_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RiskAlerts)
    query = query.filter(and_(models.RiskAlerts.id == id))

    risk_alerts_one = query.first()

    risk_alerts_one = (
        (
            risk_alerts_one.to_dict()
            if hasattr(risk_alerts_one, "to_dict")
            else vars(risk_alerts_one)
        )
        if risk_alerts_one
        else risk_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risk_alerts_one": risk_alerts_one},
    }
    return res


async def post_risk_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostRiskAlerts,
):
    sensor_reading_id: Union[int, float] = raw_data.sensor_reading_id
    alert_type: str = raw_data.alert_type
    district: str = raw_data.district
    risk_level: str = raw_data.risk_level
    status: str = raw_data.status
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    record_to_be_added = {
        "status": status,
        "district": district,
        "alert_type": alert_type,
        "risk_level": risk_level,
        "resolved_at_dt": resolved_at_dt,
        "triggered_at_dt": triggered_at_dt,
        "sensor_reading_id": sensor_reading_id,
    }
    new_risk_alerts = models.RiskAlerts(**record_to_be_added)
    db.add(new_risk_alerts)
    db.commit()
    db.refresh(new_risk_alerts)
    risk_alerts_inserted_record = new_risk_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risk_alerts_inserted_record": risk_alerts_inserted_record},
    }
    return res


async def put_risk_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRiskAlertsId,
):
    id: str = raw_data.id
    sensor_reading_id: Union[int, float] = raw_data.sensor_reading_id
    alert_type: str = raw_data.alert_type
    district: str = raw_data.district
    risk_level: str = raw_data.risk_level
    status: str = raw_data.status
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    query = db.query(models.RiskAlerts)
    query = query.filter(and_(models.RiskAlerts.id == id))
    risk_alerts_edited_record = query.first()

    if risk_alerts_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "district": district,
            "alert_type": alert_type,
            "risk_level": risk_level,
            "resolved_at_dt": resolved_at_dt,
            "triggered_at_dt": triggered_at_dt,
            "sensor_reading_id": sensor_reading_id,
        }.items():
            setattr(risk_alerts_edited_record, key, value)

        db.commit()

        db.refresh(risk_alerts_edited_record)

        risk_alerts_edited_record = (
            risk_alerts_edited_record.to_dict()
            if hasattr(risk_alerts_edited_record, "to_dict")
            else vars(risk_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risk_alerts_edited_record": risk_alerts_edited_record},
    }
    return res


async def delete_risk_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RiskAlerts)
    query = query.filter(and_(models.RiskAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        risk_alerts_deleted = record_to_delete.to_dict()
    else:
        risk_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"risk_alerts_deleted": risk_alerts_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dToETN7bE4h5vVd1f1_juGGjf61e3MY0sCrlUD9gdbo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """dToETN7bE4h5vVd1f1_juGGjf61e3MY0sCrlUD9gdbo=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    sos_events_one = query.first()

    sos_events_one = (
        (
            sos_events_one.to_dict()
            if hasattr(sos_events_one, "to_dict")
            else vars(sos_events_one)
        )
        if sos_events_one
        else sos_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_one": sos_events_one},
    }
    return res


async def post_sos_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostSosEvents,
):
    user_id: Union[int, float] = raw_data.user_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    location_label: str = raw_data.location_label
    status: str = raw_data.status
    acknowledged_by: Union[int, float] = raw_data.acknowledged_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "latitude": latitude,
        "longitude": longitude,
        "created_at_dt": created_at_dt,
        "location_label": location_label,
        "acknowledged_by": acknowledged_by,
        "acknowledged_at_dt": acknowledged_at_dt,
    }
    new_sos_events = models.SosEvents(**record_to_be_added)
    db.add(new_sos_events)
    db.commit()
    db.refresh(new_sos_events)
    sos_events_inserted_record = new_sos_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_inserted_record": sos_events_inserted_record},
    }
    return res


async def put_sos_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSosEventsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    location_label: str = raw_data.location_label
    status: str = raw_data.status
    acknowledged_by: Union[int, float] = raw_data.acknowledged_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))
    sos_events_edited_record = query.first()

    if sos_events_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "latitude": latitude,
            "longitude": longitude,
            "created_at_dt": created_at_dt,
            "location_label": location_label,
            "acknowledged_by": acknowledged_by,
            "acknowledged_at_dt": acknowledged_at_dt,
        }.items():
            setattr(sos_events_edited_record, key, value)

        db.commit()

        db.refresh(sos_events_edited_record)

        sos_events_edited_record = (
            sos_events_edited_record.to_dict()
            if hasattr(sos_events_edited_record, "to_dict")
            else vars(sos_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_edited_record": sos_events_edited_record},
    }
    return res


async def delete_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sos_events_deleted = record_to_delete.to_dict()
    else:
        sos_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_deleted": sos_events_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_district_status_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DistrictStatusSnapshots)
    query = query.filter(and_(models.DistrictStatusSnapshots.id == id))

    district_status_snapshots_one = query.first()

    district_status_snapshots_one = (
        (
            district_status_snapshots_one.to_dict()
            if hasattr(district_status_snapshots_one, "to_dict")
            else vars(district_status_snapshots_one)
        )
        if district_status_snapshots_one
        else district_status_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"district_status_snapshots_one": district_status_snapshots_one},
    }
    return res


async def post_district_status_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostDistrictStatusSnapshots,
):
    district: str = raw_data.district
    safety_status: str = raw_data.safety_status
    active_alert_id: Union[int, float] = raw_data.active_alert_id
    flood_risk_level: str = raw_data.flood_risk_level
    dengue_risk_level: str = raw_data.dengue_risk_level
    rain_status: str = raw_data.rain_status
    snapshotted_at_dt: str = convert_to_datetime(raw_data.snapshotted_at_dt)

    record_to_be_added = {
        "district": district,
        "rain_status": rain_status,
        "safety_status": safety_status,
        "active_alert_id": active_alert_id,
        "flood_risk_level": flood_risk_level,
        "dengue_risk_level": dengue_risk_level,
        "snapshotted_at_dt": snapshotted_at_dt,
    }
    new_district_status_snapshots = models.DistrictStatusSnapshots(**record_to_be_added)
    db.add(new_district_status_snapshots)
    db.commit()
    db.refresh(new_district_status_snapshots)
    district_status_snapshots_inserted_record = new_district_status_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "district_status_snapshots_inserted_record": district_status_snapshots_inserted_record
        },
    }
    return res


async def put_district_status_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDistrictStatusSnapshotsId,
):
    id: str = raw_data.id
    district: str = raw_data.district
    safety_status: str = raw_data.safety_status
    active_alert_id: Union[int, float] = raw_data.active_alert_id
    flood_risk_level: str = raw_data.flood_risk_level
    dengue_risk_level: str = raw_data.dengue_risk_level
    rain_status: str = raw_data.rain_status
    snapshotted_at_dt: str = convert_to_datetime(raw_data.snapshotted_at_dt)

    query = db.query(models.DistrictStatusSnapshots)
    query = query.filter(and_(models.DistrictStatusSnapshots.id == id))
    district_status_snapshots_edited_record = query.first()

    if district_status_snapshots_edited_record:
        for key, value in {
            "id": id,
            "district": district,
            "rain_status": rain_status,
            "safety_status": safety_status,
            "active_alert_id": active_alert_id,
            "flood_risk_level": flood_risk_level,
            "dengue_risk_level": dengue_risk_level,
            "snapshotted_at_dt": snapshotted_at_dt,
        }.items():
            setattr(district_status_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(district_status_snapshots_edited_record)

        district_status_snapshots_edited_record = (
            district_status_snapshots_edited_record.to_dict()
            if hasattr(district_status_snapshots_edited_record, "to_dict")
            else vars(district_status_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "district_status_snapshots_edited_record": district_status_snapshots_edited_record
        },
    }
    return res


async def delete_district_status_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DistrictStatusSnapshots)
    query = query.filter(and_(models.DistrictStatusSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        district_status_snapshots_deleted = record_to_delete.to_dict()
    else:
        district_status_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "district_status_snapshots_deleted": district_status_snapshots_deleted
        },
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    risk_alert_id: Union[int, float] = raw_data.risk_alert_id
    sos_event_id: Union[int, float] = raw_data.sos_event_id
    title: str = raw_data.title
    body: str = raw_data.body
    district: str = raw_data.district
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "district": district,
        "sent_at_dt": sent_at_dt,
        "sos_event_id": sos_event_id,
        "risk_alert_id": risk_alert_id,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    risk_alert_id: Union[int, float] = raw_data.risk_alert_id
    sos_event_id: Union[int, float] = raw_data.sos_event_id
    title: str = raw_data.title
    body: str = raw_data.body
    district: str = raw_data.district
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "district": district,
            "sent_at_dt": sent_at_dt,
            "sos_event_id": sos_event_id,
            "risk_alert_id": risk_alert_id,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res

from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from jinja2 import Template, Environment, FileSystemLoader, select_autoescape
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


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


async def get_college(request: Request, db: Session):

    query = db.query(models.College)

    college_all = query.all()
    college_all = (
        [new_data.to_dict() for new_data in college_all] if college_all else college_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"college_all": college_all},
    }
    return res


async def get_college_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.College)
    query = query.filter(and_(models.College.id == id))

    college_one = query.first()

    college_one = (
        (
            college_one.to_dict()
            if hasattr(college_one, "to_dict")
            else vars(college_one)
        )
        if college_one
        else college_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"college_one": college_one},
    }
    return res


async def post_college(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollege,
):
    clgname: str = raw_data.clgname
    collegeid: Union[int, float] = raw_data.collegeid

    record_to_be_added = {"clgname": clgname, "collegeid": collegeid}
    new_college = models.College(**record_to_be_added)
    db.add(new_college)
    db.commit()
    db.refresh(new_college)
    college_inserted_record = new_college.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"college_inserted_record": college_inserted_record},
    }
    return res


async def put_college_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollegeId,
):
    id: Union[int, float] = raw_data.id
    clgname: str = raw_data.clgname
    collegeid: Union[int, float] = raw_data.collegeid

    query = db.query(models.College)
    query = query.filter(and_(models.College.id == id))
    college_edited_record = query.first()

    if college_edited_record:
        for key, value in {
            "id": id,
            "clgname": clgname,
            "collegeid": collegeid,
        }.items():
            setattr(college_edited_record, key, value)

        db.commit()

        db.refresh(college_edited_record)

        college_edited_record = (
            college_edited_record.to_dict()
            if hasattr(college_edited_record, "to_dict")
            else vars(college_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"college_edited_record": college_edited_record},
    }
    return res


async def delete_college_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.College)
    query = query.filter(and_(models.College.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        college_deleted = record_to_delete.to_dict()
    else:
        college_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"college_deleted": college_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_2fa_email_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuth2faEmailLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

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

    random_otp = random.randint(int(100000), int(999999))

    record_to_be_added = {"otp": random_otp, "email": email}
    new_mayson_platform_auth_otp = models.MaysonPlatformAuthOtp(**record_to_be_added)
    db.add(new_mayson_platform_auth_otp)
    db.commit()
    db.refresh(new_mayson_platform_auth_otp)
    post_user_otp = new_mayson_platform_auth_otp.to_dict()

    random_string = str(random_otp)

    email_body = "dear_user_code" + " " + random_string + " " + "end_user_code"

    msg = MIMEMultipart()
    msg["From"] = "abhigyan.pal@backstract.io"
    msg["To"] = raw_data.email
    msg["Subject"] = "Mayson User Registeration"
    jinja_env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = jinja_env.get_template("otp.html")
    body = template.render(otp=random_string)
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP("smtp.gmail.com", "587")
    server.starttls()
    server.login("abhigyan.pal@backstract.io", "oxwdkgqzafxcxmuw")
    server.sendmail("abhigyan.pal@backstract.io", raw_data.email, msg.as_string())
    server.quit()

    login_status = "OTP sent to email. Please verify login by going to /verify"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"login_status": login_status},
    }
    return res


async def post_platform_auth_package_mayson_auth_2fa_email_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuth2faEmailRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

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
    new_mayson_platform_auth = models.MaysonPlatformAuth(**record_to_be_added)
    db.add(new_mayson_platform_auth)
    db.commit()
    db.refresh(new_mayson_platform_auth)
    post_user_record = new_mayson_platform_auth.to_dict()

    random_otp = random.randint(int(100000), int(999999))

    record_to_be_added = {"otp": random_otp, "email": email}
    new_mayson_platform_auth_otp = models.MaysonPlatformAuthOtp(**record_to_be_added)
    db.add(new_mayson_platform_auth_otp)
    db.commit()
    db.refresh(new_mayson_platform_auth_otp)
    post_user_otp = new_mayson_platform_auth_otp.to_dict()

    random_string = str(random_otp)

    email_body = "dear_user_code" + " " + random_string + " " + "end_user_code"

    msg = MIMEMultipart()
    msg["From"] = "abhigyan.pal@backstract.io"
    msg["To"] = raw_data.email
    msg["Subject"] = "Mayson User Registeration"
    jinja_env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = jinja_env.get_template("otp.html")
    body = template.render(otp=random_string)
    msg.attach(MIMEText(body, "html"))
    server = smtplib.SMTP("smtp.gmail.com", "587")
    server.starttls()
    server.login("abhigyan.pal@backstract.io", "oxwdkgqzafxcxmuw")
    server.sendmail("abhigyan.pal@backstract.io", raw_data.email, msg.as_string())
    server.quit()

    res = {
        "status": 200,
        "message": "User registered successfully",
        "data": {
            "message": "OTP sent to email. Please visit /verify to confirm your login."
        },
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhaXNod2luZGVyOTBAeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICJkOWZlOTlmODQxM2I0YTM5YjUwNTYwNTZmNTk0ZjIxNSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJjeXZ2dnV2dXUiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3NzY3NTUxNjEsICJleHBpcnlfdGltZSI6IDE3NzY3NTUxNjF9onv2orK_MBMlIZwjPv91zxcssIv5GW-n6FmuroMKh587XVd5M3EX2tnZWUeyBA4_Eap2PBgFNUuX7LRHNC_0CA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_4359a272ed0749dd8b72e9bc2b786c7f",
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
    request: Request, db: Session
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

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_mayson_platform_auth = models.MaysonPlatformAuth(**record_to_be_added)
        db.add(new_mayson_platform_auth)
        db.commit()
        db.refresh(new_mayson_platform_auth)
        post_user_record = new_mayson_platform_auth.to_dict()

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == user_identity))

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

    secret_key = """ jhgvjghcghchjvnvghcghch """
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 1440),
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


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header, """ jhgvjghcghchjvnvghcghch """, algorithms=["HS256"]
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


async def post_platform_auth_package_mayson_auth_2fa_email_verify(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuth2faEmailVerify,
):
    email: str = raw_data.email
    otp: str = raw_data.otp

    query = db.query(models.MaysonPlatformAuth)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    latest_user = {}  # Creating new dict

    # update latest user

    try:
        latest_user = (
            db.query(models.MaysonPlatformAuthOtp)
            .order_by(models.MaysonPlatformAuthOtp.created_at.desc())
            .limit(1)
            .first()
        )

        latest_user = latest_user.to_dict() if latest_user else None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    # http exception if otp not match

    try:
        if latest_user["otp"] != otp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Unauthorized. OTP Verification failed for user.",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.MaysonPlatformAuth)
    query = query.filter(and_(models.MaysonPlatformAuth.email == email))

    user_otp = query.first()

    user_otp = (
        (user_otp.to_dict() if hasattr(user_otp, "to_dict") else vars(user_otp))
        if user_otp
        else user_otp
    )

    import jwt
    from datetime import timezone

    secret_key = """ jhgvjghcghchjvnvghcghch """
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 1440),
        "data": latest_user,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {"status": 200, "message": "Login successful", "data": {"jwt": generated_jwt}}
    return res

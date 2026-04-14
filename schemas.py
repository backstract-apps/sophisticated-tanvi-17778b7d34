from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class MaysonPlatformAuth(BaseModel):
    email: str
    password: str
    is_verified: Optional[str]=None
    created_at: datetime.time


class ReadMaysonPlatformAuth(BaseModel):
    email: str
    password: str
    is_verified: Optional[str]=None
    created_at: datetime.time
    class Config:
        from_attributes = True


class MaysonPlatformAuthOtp(BaseModel):
    email: str
    otp: str
    validity: Optional[str]=None
    created_at: datetime.time


class ReadMaysonPlatformAuthOtp(BaseModel):
    email: str
    otp: str
    validity: Optional[str]=None
    created_at: datetime.time
    class Config:
        from_attributes = True


class College(BaseModel):
    clgname: Optional[str]=None
    collegeid: Optional[Union[int, float]]=None


class ReadCollege(BaseModel):
    clgname: Optional[str]=None
    collegeid: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True




class PostCollege(BaseModel):
    clgname: Optional[str]=None
    collegeid: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutCollegeId(BaseModel):
    id: Union[int, float] = Field(...)
    clgname: Optional[str]=None
    collegeid: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuth2faEmailLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuth2faEmailRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuth2faEmailVerify(BaseModel):
    email: str = Field(..., max_length=100)
    otp: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCollegeIdQueryParams(BaseModel):
    """Query parameter validation for get_college_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollegeIdQueryParams(BaseModel):
    """Query parameter validation for delete_college_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

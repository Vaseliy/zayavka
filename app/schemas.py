import re
from datetime import datetime
from typing import Literal

import phonenumbers
from phonenumbers import NumberParseException
from pydantic import BaseModel, ConfigDict, Field, field_validator


class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    region: str = Field(default="RU", min_length=2, max_length=2)
    contact_type: Literal["phone", "email"] = "phone"
    phone: str | None = Field(default=None, max_length=40)
    email: str | None = Field(default=None, max_length=120)
    service: str = Field(min_length=1, max_length=120)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not re.fullmatch(r"[A-Za-zА-Яа-яЁё\s\-]+", v):
            raise ValueError("только буквы, пробелы и дефисы")
        if len(v) < 2:
            raise ValueError("слишком короткое имя")
        return v

    @field_validator("region")
    @classmethod
    def validate_region(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in phonenumbers.SUPPORTED_REGIONS:
            raise ValueError("неизвестный код страны")
        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str | None, info) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if not v:
            return None

        region = info.data.get("region", "RU")
        try:
            parsed = phonenumbers.parse(v, region)
        except NumberParseException:
            raise ValueError("некорректный номер для выбранной страны") from None

        if not phonenumbers.is_valid_number(parsed):
            raise ValueError("номер не существует или неверного формата")

        actual_region = phonenumbers.region_code_for_number(parsed)
        if actual_region != region:
            raise ValueError(f"номер не принадлежит выбранной стране ({region})")

        return phonenumbers.format_number(
            parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL
        )

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if not v:
            return None
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v):
            raise ValueError("некорректный email")
        return v

    def model_post_init(self, __context) -> None:
        if self.contact_type == "phone" and not self.phone:
            raise ValueError("укажите телефон или выберите email")
        if self.contact_type == "email" and not self.email:
            raise ValueError("укажите email или выберите телефон")


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str | None
    email: str | None
    contact_type: str
    service: str
    status: str
    created_at: datetime

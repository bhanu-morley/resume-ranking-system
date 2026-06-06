"""
Application Data Models
=======================

Purpose:
--------
Defines structured schema for applicant data using Pydantic.

Need:
-----
- Ensures consistent data validation
- Prevents invalid data from entering database
- Makes backend scalable
- Ready for FastAPI integration
"""



from pydantic import BaseModel, Field


class Applicant(BaseModel):

    full_name: str
    email: EmailStr
    mobile: str
    gender: str
    experience_level: str
    role: str

    tenth_percent: float = Field(ge=0, le=100)
    twelfth_percent: float = Field(ge=0, le=100)
    btech_cgpa: float = Field(ge=0, le=10)
    passing_year: str

    resume_text: str
    flagged: bool = False
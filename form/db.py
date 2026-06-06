"""
Database Configuration Module
=============================

Purpose:
--------
Establishes MongoDB connection and exposes collections
used throughout the application.

Used By:
--------
- application_form.service
- application_form.app
- evaluator_app
- JD manager
- Flagging system

Design Principles:
------------------
- Load credentials securely from .env
- Fail fast if credentials missing
- Create shared database client
- Keep file minimal and clean
"""


# Imports
import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Read MongoDB Credentials

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")


# Validate Credentials
if not MONGO_URI or not DB_NAME:
    raise ValueError("MongoDB credentials not found in .env file")


# Create MongoDB Client
client = MongoClient(MONGO_URI)

# Select Database
db = client[DB_NAME]


# Define Collections
# These are shared across the entire project.

applications_collection = db["applications"]
jd_collection = db["job_descriptions"]
evaluations_collection = db["evaluations"]


print("✅ MongoDB connected successfully")
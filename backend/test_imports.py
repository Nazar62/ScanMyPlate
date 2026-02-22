import sys
import os

print(f"Python version: {sys.version}")
print(f"Current working directory: {os.getcwd()}")

try:
    import fastapi
    print("✅ fastapi imported")
except ImportError as e:
    print(f"❌ fastapi import failed: {e}")

try:
    import sqlalchemy
    print("✅ sqlalchemy imported")
except ImportError as e:
    print(f"❌ sqlalchemy import failed: {e}")

try:
    import google.generativeai
    print("✅ google-generativeai imported")
except ImportError as e:
    print(f"❌ google-generativeai import failed: {e}")

try:
    import psycopg2
    print("✅ psycopg2 imported")
except ImportError as e:
    print(f"❌ psycopg2 import failed: {e}")

try:
    from core.config import settings
    print("✅ core.config imported")
except Exception as e:
    print(f"❌ core.config import failed: {e}")

try:
    from models.user import User
    print("✅ models.user imported")
except Exception as e:
    print(f"❌ models.user import failed: {e}")

# -*- coding: utf-8 -*-
import os

# Chemins
BASE_DIR = r"C:\Users\mohar\Desktop\JOB CONCIERGE"
USERS_DIR = os.path.join(BASE_DIR, "users")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
BACKUPS_DIR = os.path.join(BASE_DIR, "backups")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# Email
JOBS_EMAIL = "mielconsulting55@gmail.com"
SENDER_EMAIL = "mielconsulting55@gmail.com"
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993

# OpenAI
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# Horaires
DAILY_CUTOFF_HOUR = 18   # 6 PM - arrêt réception
DAILY_SEND_HOUR = 19     # 7 PM - envoi emails
WEEKLY_SEND_DAY = 5      # Samedi

# Marque
BRAND_NAME = "Job Concierge"
BRAND_TEAL = "#14B8A6"
BRAND_ORANGE = "#F97316"
BRAND_NAVY = "#003366"

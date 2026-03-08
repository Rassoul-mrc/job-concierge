# -*- coding: utf-8 -*-

PLANS = {
    "trial": {
        "name": "Essai Gratuit",
        "price_monthly": 0,
        "packets_per_day": 3,
        "duration_days": 7,
        "features": {
            "tailored_resume": True,
            "cover_letter": True,
            "linkedin_messages": False,
            "interview_prep": False,
            "thank_you_message": False,
            "weekly_summary": False,
            "company_research": False,
        },
        "interview_questions": {"behavioral": 10, "technical": 5},
        "cv_updates_per_month": 1,
        "support_hours": 48,
    },
    "basic": {
        "name": "Basic",
        "price_monthly": 149,
        "packets_per_day": 5,
        "features": {
            "tailored_resume": True,
            "cover_letter": True,
            "linkedin_messages": False,
            "interview_prep": False,
            "thank_you_message": False,
            "weekly_summary": False,
            "company_research": False,
        },
        "interview_questions": {"behavioral": 10, "technical": 5},
        "cv_updates_per_month": 1,
        "support_hours": 48,
    },
    "pro": {
        "name": "Pro",
        "price_monthly": 249,
        "packets_per_day": 10,
        "features": {
            "tailored_resume": True,
            "cover_letter": True,
            "linkedin_messages": True,
            "interview_prep": False,
            "thank_you_message": False,
            "weekly_summary": True,
            "company_research": False,
        },
        "interview_questions": {"behavioral": 15, "technical": 8},
        "cv_updates_per_month": 2,
        "support_hours": 48,
    },
    "elite": {
        "name": "Elite",
        "price_monthly": 399,
        "packets_per_day": 15,
        "is_popular": True,
        "features": {
            "tailored_resume": True,
            "cover_letter": True,
            "linkedin_messages": True,
            "interview_prep": True,
            "thank_you_message": True,
            "weekly_summary": True,
            "company_research": True,
        },
        "interview_questions": {"behavioral": 18, "technical": 10},
        "cv_updates_per_month": -1,  # illimité
        "support_hours": 24,
    },
    "vip": {
        "name": "VIP",
        "price_monthly": 599,
        "packets_per_day": 20,
        "features": {
            "tailored_resume": True,
            "cover_letter": True,
            "linkedin_messages": True,
            "interview_prep": True,
            "thank_you_message": True,
            "weekly_summary": True,
            "company_research": True,
        },
        "interview_questions": {"behavioral": 20, "technical": 10},
        "cv_updates_per_month": -1,  # illimité
        "support_hours": 0,  # même jour
    },
}

FREE_TRIAL = {
    "duration_days": 7,
    "packets_per_day": 3,
}

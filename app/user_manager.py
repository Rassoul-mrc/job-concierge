# -*- coding: utf-8 -*-
import os
import json
from datetime import datetime, timedelta
from config.settings import USERS_DIR
from config.plans import PLANS, FREE_TRIAL
from app.utils import generate_user_id, load_json, save_json, get_timestamp, ensure_dirs, logger


def create_user(name, email, plan="trial", phone=None):
    """Crée un nouvel utilisateur."""
    ensure_dirs(USERS_DIR)

    # Vérifier si email déjà utilisé
    existing = find_user_by_email(email)
    if existing:
        logger.warning(f"Email déjà utilisé: {email}")
        return None, "Email déjà enregistré"

    user_id = generate_user_id()
    user_dir = os.path.join(USERS_DIR, user_id)
    ensure_dirs(user_dir, os.path.join(user_dir, "packets"))

    now = datetime.now()
    trial_end = now + timedelta(days=FREE_TRIAL["duration_days"]) if plan == "trial" else None

    profile = {
        "user_id": user_id,
        "name": name,
        "email": email.lower().strip(),
        "phone": phone,
        "plan": plan,
        "status": "active",
        "created_at": get_timestamp(),
        "trial_end": trial_end.isoformat() if trial_end else None,
        "packets_today": 0,
        "packets_today_date": datetime.now().strftime("%Y-%m-%d"),
        "total_packets": 0,
        "pending_jobs": [],
    }

    if save_json(os.path.join(user_dir, "profile.json"), profile):
        logger.info(f"✅ Utilisateur créé: {name} ({user_id}) - Plan: {plan}")
        return user_id, profile
    return None, "Erreur création utilisateur"


def find_user_by_email(email):
    """Trouve un utilisateur par email."""
    email = email.lower().strip()
    if not os.path.exists(USERS_DIR):
        return None
    for user_id in os.listdir(USERS_DIR):
        profile_path = os.path.join(USERS_DIR, user_id, "profile.json")
        profile = load_json(profile_path)
        if profile and profile.get("email") == email:
            return profile
    return None


def find_user_by_id(user_id):
    """Trouve un utilisateur par ID."""
    profile_path = os.path.join(USERS_DIR, user_id, "profile.json")
    return load_json(profile_path)


def update_user(user_id, updates):
    """Met à jour le profil d'un utilisateur."""
    profile_path = os.path.join(USERS_DIR, user_id, "profile.json")
    profile = load_json(profile_path)
    if not profile:
        return False
    profile.update(updates)
    profile["updated_at"] = get_timestamp()
    return save_json(profile_path, profile)


def save_master_resume(user_id, resume_data):
    """Sauvegarde le CV master d'un utilisateur."""
    resume_path = os.path.join(USERS_DIR, user_id, "master_resume.json")
    if save_json(resume_path, resume_data):
        logger.info(f"📄 CV master sauvegardé pour {user_id}")
        return True
    return False


def get_master_resume(user_id):
    """Récupère le CV master d'un utilisateur."""
    resume_path = os.path.join(USERS_DIR, user_id, "master_resume.json")
    return load_json(resume_path)


def get_all_users():
    """Retourne tous les utilisateurs."""
    users = []
    if not os.path.exists(USERS_DIR):
        return users
    for user_id in os.listdir(USERS_DIR):
        profile = find_user_by_id(user_id)
        if profile:
            users.append(profile)
    return users


def get_active_users():
    """Retourne les utilisateurs actifs."""
    return [u for u in get_all_users() if u.get("status") == "active"]


def check_user_quota(user_id):
    """Vérifie si l'utilisateur peut recevoir un autre packet aujourd'hui."""
    profile = find_user_by_id(user_id)
    if not profile:
        return False, "Utilisateur non trouvé"

    # Vérifier statut
    if profile.get("status") != "active":
        return False, f"Compte {profile.get('status')}"

    # Vérifier période d'essai expirée
    if profile.get("plan") == "trial" and profile.get("trial_end"):
        trial_end = datetime.fromisoformat(profile["trial_end"])
        if datetime.now() > trial_end:
            update_user(user_id, {"status": "expired"})
            return False, "Période d'essai expirée"

    # Réinitialiser compteur quotidien si nouveau jour
    today = datetime.now().strftime("%Y-%m-%d")
    if profile.get("packets_today_date") != today:
        update_user(user_id, {"packets_today": 0, "packets_today_date": today})
        profile["packets_today"] = 0

    # Vérifier quota quotidien
    plan_key = profile.get("plan", "trial")
    if plan_key == "trial":
        max_packets = FREE_TRIAL["packets_per_day"]
    else:
        max_packets = PLANS.get(plan_key, {}).get("packets_per_day", 3)

    if profile.get("packets_today", 0) >= max_packets:
        return False, f"Quota quotidien atteint ({max_packets} dossiers/jour)"

    return True, "OK"


def increment_packet_count(user_id):
    """Incrémente le compteur de packets d'un utilisateur."""
    profile = find_user_by_id(user_id)
    if not profile:
        return False
    today = datetime.now().strftime("%Y-%m-%d")
    if profile.get("packets_today_date") != today:
        profile["packets_today"] = 0
        profile["packets_today_date"] = today
    profile["packets_today"] = profile.get("packets_today", 0) + 1
    profile["total_packets"] = profile.get("total_packets", 0) + 1
    return update_user(user_id, {
        "packets_today": profile["packets_today"],
        "packets_today_date": today,
        "total_packets": profile["total_packets"],
    })


def add_pending_job(user_id, job_data):
    """Ajoute une offre en attente pour l'utilisateur."""
    profile = find_user_by_id(user_id)
    if not profile:
        return False
    pending = profile.get("pending_jobs", [])
    pending.append(job_data)
    return update_user(user_id, {"pending_jobs": pending})


def clear_pending_jobs(user_id):
    """Vide la file d'attente des offres."""
    return update_user(user_id, {"pending_jobs": []})


def get_user_plan_features(user_id):
    """Retourne les fonctionnalités du plan d'un utilisateur."""
    profile = find_user_by_id(user_id)
    if not profile:
        return {}
    plan_key = profile.get("plan", "trial")
    if plan_key == "trial":
        return PLANS["trial"]["features"]
    return PLANS.get(plan_key, PLANS["basic"])["features"]


def get_stats():
    """Retourne les statistiques globales."""
    users = get_all_users()
    now = datetime.now()
    stats = {
        "total_users": len(users),
        "active_users": sum(1 for u in users if u.get("status") == "active"),
        "trial_users": sum(1 for u in users if u.get("plan") == "trial" and u.get("status") == "active"),
        "paid_users": sum(1 for u in users if u.get("plan") not in ("trial",) and u.get("status") == "active"),
        "total_packets": sum(u.get("total_packets", 0) for u in users),
        "plan_distribution": {},
    }
    for plan in ["trial", "basic", "pro", "elite", "vip"]:
        stats["plan_distribution"][plan] = sum(1 for u in users if u.get("plan") == plan)
    return stats

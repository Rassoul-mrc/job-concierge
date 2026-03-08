# -*- coding: utf-8 -*-
import os
import json
import uuid
import logging
import hashlib
from datetime import datetime
from config.settings import LOGS_DIR, BASE_DIR


def setup_logger(name="job_concierge"):
    """Configure le logger principal."""
    os.makedirs(LOGS_DIR, exist_ok=True)
    log_file = os.path.join(LOGS_DIR, f"{datetime.now().strftime('%Y-%m-%d')}.log")

    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setLevel(logging.INFO)
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        fh.setFormatter(fmt)
        ch.setFormatter(fmt)
        logger.addHandler(fh)
        logger.addHandler(ch)
    return logger


logger = setup_logger()


def generate_user_id():
    """Génère un ID utilisateur unique."""
    return str(uuid.uuid4())[:8].upper()


def generate_job_id(company, title):
    """Génère un ID unique pour une offre."""
    raw = f"{company}_{title}_{datetime.now().isoformat()}"
    return hashlib.md5(raw.encode()).hexdigest()[:8].upper()


def load_json(filepath):
    """Charge un fichier JSON."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Erreur chargement JSON {filepath}: {e}")
        return None


def save_json(filepath, data):
    """Sauvegarde un fichier JSON."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"Erreur sauvegarde JSON {filepath}: {e}")
        return False


def get_today_str():
    """Retourne la date du jour au format YYYY-MM-DD."""
    return datetime.now().strftime("%Y-%m-%d")


def get_timestamp():
    """Retourne un timestamp ISO."""
    return datetime.now().isoformat()


def sanitize_filename(name):
    """Nettoie un nom pour l'utiliser comme nom de fichier."""
    chars = r'\/:*?"<>|'
    for c in chars:
        name = name.replace(c, "_")
    return name.strip()[:50]


def ensure_dirs(*paths):
    """Crée les dossiers s'ils n'existent pas."""
    for path in paths:
        os.makedirs(path, exist_ok=True)


def get_motivational_quote():
    """Retourne une citation motivationnelle aléatoire."""
    import random
    quotes = [
        ("Le succès, c'est tomber sept fois et se relever huit.", "Proverbe japonais"),
        ("Chaque candidature est une porte vers une nouvelle opportunité.", "Job Concierge"),
        ("Votre prochaine grande opportunité est à un email de distance.", "Job Concierge"),
        ("La persévérance est la clé de toute réussite professionnelle.", "Anonymous"),
        ("Votre CV n'est pas juste un document, c'est votre histoire.", "Job Concierge"),
        ("La confiance commence par une candidature bien préparée.", "Job Concierge"),
        ("Chaque refus vous rapproche du 'oui' parfait.", "Anonymous"),
        ("Investir dans votre recherche d'emploi, c'est investir en vous-même.", "Job Concierge"),
    ]
    quote, author = random.choice(quotes)
    return quote, author

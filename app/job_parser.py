# -*- coding: utf-8 -*-
import json
import re
from openai import OpenAI
from config.settings import OPENAI_API_KEY
from app.utils import logger, generate_job_id, get_timestamp

client = OpenAI(api_key=OPENAI_API_KEY)


def parse_job_from_email(subject, body_text):
    """
    Utilise GPT-3.5-Turbo pour extraire les informations structurées d'une offre d'emploi.
    Retourne un dict JSON structuré.
    """
    prompt = f"""Analyse cette offre d'emploi et extrais les informations en JSON.

SUJET: {subject}

CONTENU:
{body_text[:4000]}

Retourne UNIQUEMENT un JSON valide avec ces champs (null si non trouvé):
{{
  "company": "Nom de l'entreprise",
  "title": "Titre du poste",
  "location": "Ville, Province/État, Pays",
  "industry": "Secteur d'activité",
  "employment_type": "Temps plein/Temps partiel/Contrat",
  "salary": "Salaire ou fourchette si mentionné",
  "required_skills": ["liste", "de", "compétences", "requises"],
  "nice_to_have_skills": ["compétences", "souhaitables"],
  "education": "Formation requise",
  "experience_years": "Années d'expérience requises",
  "languages": ["langues", "requises"],
  "responsibilities": ["principales", "responsabilités"],
  "benefits": ["avantages", "offerts"],
  "application_deadline": "Date limite si mentionnée",
  "company_description": "Court résumé de l'entreprise",
  "job_summary": "Résumé du poste en 2-3 phrases",
  "keywords": ["mots-clés", "importants", "pour", "ATS"],
  "remote": "oui/non/hybride"
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Tu es un expert en analyse d'offres d'emploi. Retourne uniquement du JSON valide, sans markdown ni explication."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=1500,
        )

        raw = response.choices[0].message.content.strip()
        # Nettoyer les blocs markdown si présents
        raw = re.sub(r"```json\s*", "", raw)
        raw = re.sub(r"```\s*", "", raw)

        job_data = json.loads(raw)

        # Ajouter métadonnées
        company = job_data.get("company") or "Entreprise"
        title = job_data.get("title") or "Poste"
        job_data["job_id"] = generate_job_id(company, title)
        job_data["parsed_at"] = get_timestamp()
        job_data["original_subject"] = subject

        logger.info(f"✅ Offre parsée: {title} @ {company}")
        return job_data

    except json.JSONDecodeError as e:
        logger.error(f"❌ JSON invalide du parser: {e}")
        return _fallback_parse(subject, body_text)
    except Exception as e:
        logger.error(f"❌ Erreur parsing offre: {e}")
        return _fallback_parse(subject, body_text)


def _fallback_parse(subject, body_text):
    """Parsing basique sans IA si l'API échoue."""
    logger.warning("⚠️ Utilisation du fallback parser")
    job_id = generate_job_id("Unknown", subject)
    return {
        "job_id": job_id,
        "company": "À déterminer",
        "title": subject or "Offre d'emploi",
        "location": None,
        "industry": None,
        "employment_type": "Temps plein",
        "salary": None,
        "required_skills": [],
        "nice_to_have_skills": [],
        "education": None,
        "experience_years": None,
        "languages": [],
        "responsibilities": [],
        "benefits": [],
        "application_deadline": None,
        "company_description": None,
        "job_summary": body_text[:500] if body_text else "Contenu non disponible",
        "keywords": [],
        "remote": None,
        "parsed_at": get_timestamp(),
        "original_subject": subject,
        "fallback": True,
    }


def extract_resume_from_text(cv_text):
    """
    Utilise GPT-4 pour extraire et structurer un CV en JSON.
    """
    prompt = f"""Analyse ce CV et extrais toutes les informations en JSON structuré.

CV:
{cv_text[:6000]}

Retourne UNIQUEMENT un JSON valide:
{{
  "full_name": "Prénom Nom",
  "email": "email@example.com",
  "phone": "+1 xxx-xxx-xxxx",
  "location": "Ville, Province/Pays",
  "linkedin": "URL LinkedIn si présent",
  "summary": "Résumé professionnel actuel",
  "work_experience": [
    {{
      "company": "Nom entreprise",
      "title": "Titre du poste",
      "start_date": "MM/YYYY",
      "end_date": "MM/YYYY ou Présent",
      "location": "Ville",
      "responsibilities": ["bullet 1", "bullet 2", "bullet 3"],
      "achievements": ["réalisation 1", "réalisation 2"]
    }}
  ],
  "education": [
    {{
      "institution": "École/Université",
      "degree": "Diplôme",
      "field": "Domaine d'études",
      "graduation_year": "YYYY",
      "gpa": null
    }}
  ],
  "skills": {{
    "technical": ["skill1", "skill2"],
    "soft": ["soft1", "soft2"],
    "languages": ["Français - Natif", "Anglais - Courant"],
    "tools": ["outil1", "outil2"]
  }},
  "certifications": ["Cert 1", "Cert 2"],
  "awards": [],
  "volunteer": []
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Tu es un expert en analyse de CV. Retourne uniquement du JSON valide, sans markdown."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=3000,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"```json\s*", "", raw)
        raw = re.sub(r"```\s*", "", raw)
        resume_data = json.loads(raw)
        logger.info(f"✅ CV extrait pour: {resume_data.get('full_name', 'Inconnu')}")
        return resume_data
    except Exception as e:
        logger.error(f"❌ Erreur extraction CV: {e}")
        return None

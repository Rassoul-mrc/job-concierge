# -*- coding: utf-8 -*-
import json
import re
from openai import OpenAI
from config.settings import OPENAI_API_KEY
from config.plans import PLANS
from app.utils import logger

client = OpenAI(api_key=OPENAI_API_KEY)


def tailor_resume_content(master_resume, job_data, plan="basic"):
    """
    Génère le contenu du CV adapté à l'offre d'emploi avec GPT-4.
    Retourne un dict avec le contenu personnalisé.
    """
    company = job_data.get("company", "l'entreprise")
    title = job_data.get("title", "le poste")
    skills = ", ".join(job_data.get("required_skills", [])[:15])
    keywords = ", ".join(job_data.get("keywords", [])[:20])
    job_summary = job_data.get("job_summary", "")

    prompt = f"""Tu es un expert en rédaction de CV pour le marché canadien/québécois.
Adapte ce CV pour le poste de "{title}" chez "{company}".

OFFRE D'EMPLOI:
- Poste: {title}
- Entreprise: {company}
- Compétences requises: {skills}
- Mots-clés ATS: {keywords}
- Résumé du poste: {job_summary}

CV MASTER:
{json.dumps(master_resume, ensure_ascii=False, indent=2)[:4000]}

Génère en JSON:
{{
  "professional_summary": "Résumé professionnel de 3-4 phrases percutantes, intégrant les mots-clés de l'offre, en première personne",
  "tailored_experience": [
    {{
      "company": "Nom entreprise",
      "title": "Titre",
      "start_date": "MM/YYYY",
      "end_date": "MM/YYYY ou Présent",
      "location": "Lieu",
      "bullets": [
        "• Bullet 1 amélioré avec impact mesurable et mots-clés",
        "• Bullet 2 avec verbe d'action fort",
        "• Bullet 3 avec résultat quantifiable si possible"
      ]
    }}
  ],
  "highlighted_skills": ["compétences", "les plus", "pertinentes", "pour", "l'offre"],
  "keywords_integrated": ["liste", "des", "mots-clés", "intégrés"]
}}

RÈGLES:
- Limiter à 15 ans d'expérience maximum
- Chaque bullet commence par un verbe d'action fort
- Intégrer les mots-clés naturellement
- Format ATS-friendly (pas de tableaux ni symboles spéciaux)
- Ton professionnel, concis, orienté résultats"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Tu es un expert CV canadien. JSON uniquement, sans markdown."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            max_tokens=3000,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"```json\s*", "", raw)
        raw = re.sub(r"```\s*", "", raw)
        tailored = json.loads(raw)
        logger.info(f"✅ CV adapté généré pour {title} @ {company}")
        return tailored
    except Exception as e:
        logger.error(f"❌ Erreur adaptation CV: {e}")
        return None


def generate_cover_letter(master_resume, job_data, plan="basic"):
    """Génère une lettre de motivation personnalisée."""
    company = job_data.get("company", "votre entreprise")
    title = job_data.get("title", "ce poste")
    paragraphs = 4 if plan in ("elite", "vip") else 3
    name = master_resume.get("full_name", "Le candidat")
    location = master_resume.get("location", "")
    industry = job_data.get("industry", "")
    company_desc = job_data.get("company_description", "")
    skills = ", ".join(job_data.get("required_skills", [])[:8])

    prompt = f"""Rédige une lettre de motivation professionnelle de {paragraphs} paragraphes.

CANDIDAT: {name} ({location})
POSTE: {title} chez {company}
SECTEUR: {industry}
COMPÉTENCES REQUISES: {skills}
DESCRIPTION ENTREPRISE: {company_desc}
EXPÉRIENCE PERTINENTE: {json.dumps(master_resume.get('work_experience', [])[:2], ensure_ascii=False)[:1500]}

STRUCTURE ({paragraphs} paragraphes):
1. Introduction percutante - enthousiasme pour le poste et l'entreprise
2. Compétences et expériences clés en lien avec l'offre
3. Valeur ajoutée que tu apporterais à l'entreprise
{"4. Conclusion avec call-to-action et remerciement" if paragraphs == 4 else ""}

STYLE: Professionnel mais chaleureux, en français canadien, 250-350 mots total
Éviter les clichés. Être spécifique et authentique.

Retourne le texte de la lettre directement (pas de JSON), avec:
- En-tête: [Ville, Date]
- Objet: Candidature pour le poste de {title}
- Corps: {paragraphs} paragraphes
- Signature: {name}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Tu es un expert en rédaction de lettres de motivation pour le marché québécois/canadien."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_tokens=1000,
        )
        letter = response.choices[0].message.content.strip()
        logger.info(f"✅ Lettre de motivation générée pour {title}")
        return letter
    except Exception as e:
        logger.error(f"❌ Erreur génération lettre: {e}")
        return None


def generate_interview_questions(master_resume, job_data, plan="basic"):
    """Génère les questions d'entrevue avec réponses suggérées."""
    plan_config = PLANS.get(plan, PLANS["basic"])
    q_config = plan_config.get("interview_questions", {"behavioral": 10, "technical": 5})
    n_behavioral = q_config["behavioral"]
    n_technical = q_config["technical"]

    title = job_data.get("title", "le poste")
    company = job_data.get("company", "l'entreprise")
    skills = ", ".join(job_data.get("required_skills", [])[:10])
    experience = json.dumps(master_resume.get("work_experience", [])[:2], ensure_ascii=False)[:1500]

    prompt = f"""Génère des questions d'entrevue pour: {title} chez {company}
Compétences requises: {skills}
Expérience du candidat: {experience}

Crée {n_behavioral} questions comportementales et {n_technical} questions techniques.

JSON uniquement:
{{
  "behavioral": [
    {{
      "question": "Question comportementale (méthode STAR)",
      "suggested_answer": "Réponse suggérée de 3-5 phrases basée sur l'expérience du candidat",
      "tips": "Conseil pour cette question"
    }}
  ],
  "technical": [
    {{
      "question": "Question technique spécifique au poste",
      "suggested_answer": "Réponse technique concise et précise",
      "tips": "Points clés à mentionner"
    }}
  ]
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Tu es un coach en préparation d'entrevue. JSON uniquement."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=4000,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"```json\s*", "", raw)
        raw = re.sub(r"```\s*", "", raw)
        questions = json.loads(raw)
        logger.info(f"✅ {n_behavioral + n_technical} questions d'entrevue générées")
        return questions
    except Exception as e:
        logger.error(f"❌ Erreur génération questions: {e}")
        return None


def generate_linkedin_message(master_resume, job_data):
    """Génère un message LinkedIn pour contacter le recruteur."""
    name = master_resume.get("full_name", "")
    title = job_data.get("title", "votre offre d'emploi")
    company = job_data.get("company", "votre entreprise")
    skills = ", ".join(job_data.get("required_skills", [])[:5])

    prompt = f"""Rédige un message LinkedIn court et percutant (150-200 mots max) pour contacter un recruteur.

CANDIDAT: {name}
POSTE VISÉ: {title} chez {company}
COMPÉTENCES CLÉS: {skills}

Le message doit:
- Être personnalisé et professionnel
- Mentionner l'offre spécifique
- Mettre en avant 1-2 compétences clés
- Inclure un call-to-action clair
- Ton: professionnel mais humain

Retourne directement le texte du message (pas de JSON ni de markdown)."""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Expert en networking LinkedIn et recherche d'emploi."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.6,
            max_tokens=400,
        )
        msg = response.choices[0].message.content.strip()
        logger.info("✅ Message LinkedIn généré")
        return msg
    except Exception as e:
        logger.error(f"❌ Erreur génération LinkedIn: {e}")
        return None


def generate_thank_you_note(master_resume, job_data):
    """Génère une note de remerciement post-entrevue."""
    name = master_resume.get("full_name", "")
    title = job_data.get("title", "le poste")
    company = job_data.get("company", "l'entreprise")

    prompt = f"""Rédige une note de remerciement à envoyer après une entrevue.

CANDIDAT: {name}
POSTE: {title} chez {company}

Structure (150-200 mots):
1. Remerciement pour l'entrevue
2. Réaffirmer son intérêt pour le poste
3. Mentionner un point clé de l'entrevue (laisser [POINT CLÉ] comme placeholder)
4. Offrir de fournir plus d'informations
5. Signature professionnelle

Retourne directement le texte (pas de JSON)."""

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Expert en communication professionnelle."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=400,
        )
        note = response.choices[0].message.content.strip()
        logger.info("✅ Note de remerciement générée")
        return note
    except Exception as e:
        logger.error(f"❌ Erreur génération note remerciement: {e}")
        return None


def generate_full_packet(master_resume, job_data, plan="basic"):
    """
    Génère tout le contenu IA pour un dossier de candidature.
    Retourne un dict avec tous les éléments générés.
    """
    features = PLANS.get(plan, PLANS["basic"])["features"]
    packet = {"job_data": job_data}

    logger.info(f"🤖 Génération packet IA - Plan: {plan}")

    # CV adapté (toujours)
    packet["tailored_resume"] = tailor_resume_content(master_resume, job_data, plan)

    # Lettre de motivation (toujours)
    packet["cover_letter"] = generate_cover_letter(master_resume, job_data, plan)

    # Message LinkedIn (Pro+)
    if features.get("linkedin_messages"):
        packet["linkedin_message"] = generate_linkedin_message(master_resume, job_data)

    # Guide d'entrevue (Elite+)
    if features.get("interview_prep"):
        packet["interview_questions"] = generate_interview_questions(master_resume, job_data, plan)

    # Note de remerciement (Elite+)
    if features.get("thank_you_message"):
        packet["thank_you_note"] = generate_thank_you_note(master_resume, job_data)

    logger.info("✅ Packet IA complet généré")
    return packet

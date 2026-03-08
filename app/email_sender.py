# -*- coding: utf-8 -*-
import os
import smtplib
import zipfile
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from config.settings import (
    SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, EMAIL_PASSWORD, USERS_DIR
)
from app.utils import logger, get_motivational_quote, get_today_str


def _create_zip(files_list, zip_path):
    """Crée un fichier ZIP avec les documents du packet."""
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, filepath in files_list:
            if os.path.exists(filepath):
                zf.write(filepath, os.path.basename(filepath))
    return zip_path


def _send_email(to_email, subject, html_body, attachments=None):
    """Envoie un email via SMTP Gmail."""
    if not EMAIL_PASSWORD:
        logger.error("❌ EMAIL_PASSWORD non configuré")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = f"Job Concierge <{SENDER_EMAIL}>"
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(html_body, "html", "utf-8"))

        if attachments:
            for attachment_path in attachments:
                if os.path.exists(attachment_path):
                    msg_mixed = MIMEMultipart("mixed")
                    msg_mixed["From"] = msg["From"]
                    msg_mixed["To"] = msg["To"]
                    msg_mixed["Subject"] = msg["Subject"]
                    msg_mixed.attach(MIMEText(html_body, "html", "utf-8"))

                    with open(attachment_path, "rb") as f:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    filename = os.path.basename(attachment_path)
                    part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
                    msg_mixed.attach(part)
                    msg = msg_mixed
                    break

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, EMAIL_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()
        logger.info(f"✅ Email envoyé à {to_email}: {subject}")
        return True

    except Exception as e:
        logger.error(f"❌ Erreur envoi email à {to_email}: {e}")
        return False


def send_daily_packets(user_profile, packets_today, tracker_path=None):
    """
    Envoie l'email quotidien avec tous les dossiers du jour.
    """
    user_email = user_profile.get("email")
    user_name = user_profile.get("name", "").split()[0]
    today = get_today_str()
    n_packets = len(packets_today)

    if n_packets == 0:
        logger.info(f"Pas de packets à envoyer pour {user_email}")
        return False

    # Créer ZIP avec tous les documents
    all_files = []
    packet_summaries = []

    for packet_info in packets_today:
        job_data = packet_info.get("job_data", {})
        files = packet_info.get("files", [])
        all_files.extend(files)
        packet_summaries.append({
            "title": job_data.get("title", "Poste"),
            "company": job_data.get("company", "Entreprise"),
            "location": job_data.get("location", ""),
            "n_docs": len(files),
        })

    # Créer le ZIP
    zip_dir = os.path.join(USERS_DIR, user_profile["user_id"], "packets", today)
    os.makedirs(zip_dir, exist_ok=True)
    zip_path = os.path.join(zip_dir, f"Job_Concierge_{today}.zip")
    _create_zip(all_files, zip_path)

    # Ajouter tracker Excel si disponible
    if tracker_path and os.path.exists(tracker_path):
        with zipfile.ZipFile(zip_path, "a") as zf:
            zf.write(tracker_path, os.path.basename(tracker_path))

    # Générer le HTML de l'email
    quote, author = get_motivational_quote()
    html = _build_daily_email_html(user_name, packet_summaries, today, quote, author)

    subject = f"🎯 Job Concierge — {n_packets} dossier(s) prêt(s) pour {today}"
    return _send_email(user_email, subject, html, attachments=[zip_path])


def send_weekly_summary(user_profile, week_packets):
    """Envoie le résumé hebdomadaire (Samedi)."""
    user_email = user_profile.get("email")
    user_name = user_profile.get("name", "").split()[0]
    total = len(week_packets)

    html = _build_weekly_email_html(user_name, week_packets, total)
    subject = f"📊 Job Concierge — Résumé hebdomadaire: {total} candidatures cette semaine"
    return _send_email(user_email, subject, html)


def send_welcome_email(user_profile, plan_name):
    """Envoie l'email de bienvenue lors de l'inscription."""
    user_email = user_profile.get("email")
    user_name = user_profile.get("name", "").split()[0]

    html = _build_welcome_email_html(user_name, plan_name, user_profile.get("user_id"))
    subject = "🎉 Bienvenue sur Job Concierge — Votre assistant emploi est prêt!"
    return _send_email(user_email, subject, html)


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATES HTML
# ─────────────────────────────────────────────────────────────────────────────

def _build_daily_email_html(name, packets, date, quote, author):
    packets_html = ""
    for i, p in enumerate(packets, 1):
        packets_html += f"""
        <div style="background:#f8fffe;border-left:4px solid #14B8A6;padding:16px;margin:12px 0;border-radius:4px;">
            <div style="font-size:16px;font-weight:bold;color:#003366;">
                {i}. {p['title']}
            </div>
            <div style="color:#555;margin:6px 0;">🏢 {p['company']}
            {'&nbsp;&nbsp;📍 ' + p['location'] if p.get('location') else ''}</div>
            <div style="color:#14B8A6;font-size:13px;">📎 {p['n_docs']} document(s) inclus</div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Concierge — Dossiers du jour</title></head>
<body style="margin:0;padding:0;font-family:Arial,sans-serif;background:#f0f9ff;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f0f9ff;padding:30px 0;">
<tr><td align="center">
<table width="620" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">

  <!-- HEADER -->
  <tr><td style="background:linear-gradient(135deg,#003366,#14B8A6);padding:40px 40px 30px;text-align:center;">
    <div style="color:white;font-size:28px;font-weight:bold;letter-spacing:2px;">JOB CONCIERGE</div>
    <div style="color:rgba(255,255,255,0.85);font-size:14px;margin-top:6px;">Votre assistant emploi intelligent</div>
  </td></tr>

  <!-- BODY -->
  <tr><td style="padding:40px;">
    <h2 style="color:#003366;margin:0 0 8px;">Bonjour {name}! 👋</h2>
    <p style="color:#555;margin:0 0 24px;font-size:15px;">
      Voici vos <strong style="color:#14B8A6;">{len(packets)} dossier(s) de candidature</strong> du {date}.
      Tous vos documents sont dans le fichier ZIP ci-joint.
    </p>

    <h3 style="color:#003366;margin:0 0 12px;font-size:16px;">📁 DOSSIERS DU JOUR</h3>
    {packets_html}

    <div style="background:#fff8f0;border:1px solid #F97316;border-radius:8px;padding:20px;margin:28px 0;text-align:center;">
      <div style="font-size:13px;color:#F97316;font-weight:bold;margin-bottom:8px;">CITATION DU JOUR</div>
      <div style="font-style:italic;color:#555;font-size:15px;">"{quote}"</div>
      <div style="color:#999;font-size:12px;margin-top:6px;">— {author}</div>
    </div>

    <div style="background:#e6faf8;border-radius:8px;padding:20px;margin-top:20px;">
      <div style="font-size:14px;font-weight:bold;color:#003366;margin-bottom:10px;">💡 INSTRUCTIONS</div>
      <ul style="color:#555;font-size:13px;margin:0;padding-left:20px;line-height:2;">
        <li>Extrayez le fichier ZIP ci-joint</li>
        <li>Chaque dossier contient tous les documents pour une candidature</li>
        <li>Le tracker Excel est mis à jour avec vos nouvelles candidatures</li>
        <li>Personnalisez la date dans la note de remerciement après l'entrevue</li>
      </ul>
    </div>
  </td></tr>

  <!-- FOOTER -->
  <tr><td style="background:#f8f9fa;padding:24px 40px;text-align:center;border-top:1px solid #eee;">
    <div style="color:#999;font-size:12px;">
      Job Concierge — Votre succès est notre mission<br>
      <a href="mailto:mielconsulting55@gmail.com" style="color:#14B8A6;">mielconsulting55@gmail.com</a>
    </div>
  </td></tr>

</table>
</td></tr></table>
</body></html>"""


def _build_weekly_email_html(name, packets, total):
    company_list = "".join([
        f'<li style="padding:6px 0;color:#555;">'
        f'<strong>{p.get("title","")}</strong> @ {p.get("company","")}'
        f'</li>' for p in packets[:10]
    ])

    return f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;font-family:Arial,sans-serif;background:#f0f9ff;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f0f9ff;padding:30px 0;">
<tr><td align="center">
<table width="620" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">

  <tr><td style="background:linear-gradient(135deg,#003366,#F97316);padding:40px;text-align:center;">
    <div style="color:white;font-size:28px;font-weight:bold;">📊 RÉSUMÉ HEBDOMADAIRE</div>
    <div style="color:rgba(255,255,255,0.85);margin-top:8px;">Job Concierge</div>
  </td></tr>

  <tr><td style="padding:40px;">
    <h2 style="color:#003366;">Bravo {name}! 🎉</h2>
    <p style="color:#555;font-size:15px;">
      Cette semaine, vous avez soumis <strong style="color:#14B8A6;">{total} candidature(s)</strong>!
      Continuez sur cette lancée — votre prochain emploi est à portée de main.
    </p>

    <div style="background:#e6faf8;border-radius:8px;padding:24px;margin:20px 0;text-align:center;">
      <div style="font-size:48px;font-weight:bold;color:#14B8A6;">{total}</div>
      <div style="color:#003366;font-weight:bold;font-size:16px;">Candidatures cette semaine</div>
    </div>

    <h3 style="color:#003366;">Candidatures de la semaine:</h3>
    <ul style="padding-left:20px;">{company_list}</ul>

    <div style="background:#fff3cd;border-radius:8px;padding:20px;margin-top:20px;">
      <strong style="color:#856404;">📋 RAPPEL:</strong>
      <p style="color:#555;margin:8px 0 0;font-size:14px;">
        N'oubliez pas de faire un suivi sur vos candidatures en attente de réponse.
        Relancez après 5-7 jours sans nouvelles!
      </p>
    </div>
  </td></tr>

  <tr><td style="background:#f8f9fa;padding:24px 40px;text-align:center;border-top:1px solid #eee;">
    <div style="color:#999;font-size:12px;">Job Concierge — Votre succès est notre mission</div>
  </td></tr>

</table>
</td></tr></table>
</body></html>"""


def _build_welcome_email_html(name, plan_name, user_id):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;font-family:Arial,sans-serif;background:#f0f9ff;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f0f9ff;padding:30px 0;">
<tr><td align="center">
<table width="620" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">

  <tr><td style="background:linear-gradient(135deg,#003366,#14B8A6);padding:50px 40px;text-align:center;">
    <div style="color:white;font-size:32px;font-weight:bold;">🎉 BIENVENUE!</div>
    <div style="color:rgba(255,255,255,0.9);font-size:18px;margin-top:10px;">Job Concierge</div>
  </td></tr>

  <tr><td style="padding:40px;">
    <h2 style="color:#003366;">Bonjour {name}!</h2>
    <p style="color:#555;font-size:15px;line-height:1.7;">
      Votre compte Job Concierge est activé!
      Vous bénéficiez du plan <strong style="color:#14B8A6;">{plan_name}</strong>.
      Votre ID: <code style="background:#f0f0f0;padding:2px 6px;border-radius:3px;">{user_id}</code>
    </p>

    <div style="background:#e6faf8;border-radius:8px;padding:24px;margin:24px 0;">
      <h3 style="color:#003366;margin-top:0;">🚀 COMMENT COMMENCER:</h3>
      <ol style="color:#555;font-size:14px;line-height:2.2;padding-left:20px;">
        <li><strong>Configurez le transfert d'emails</strong> dans votre client mail</li>
        <li><strong>Transférez les offres</strong> vers <strong style="color:#14B8A6;">mielconsulting55@gmail.com</strong></li>
        <li><strong>Recevez vos dossiers</strong> chaque jour à 19h</li>
        <li><strong>Postulez</strong> avec confiance grâce à vos documents personnalisés!</li>
      </ol>
    </div>

    <div style="background:#fff3cd;border-radius:8px;padding:20px;">
      <strong style="color:#856404;">📧 CONFIGURATION EMAIL:</strong>
      <p style="color:#555;margin:8px 0 0;font-size:14px;">
        Ajoutez une règle dans votre messagerie pour transférer automatiquement
        les emails d'offres d'emploi vers <strong>mielconsulting55@gmail.com</strong>.
        Assurez-vous que votre adresse email d'envoi est <strong>{name}</strong>.
      </p>
    </div>
  </td></tr>

  <tr><td style="background:#f8f9fa;padding:24px 40px;text-align:center;border-top:1px solid #eee;">
    <div style="color:#999;font-size:12px;">Job Concierge — Votre succès est notre mission</div>
  </td></tr>

</table>
</td></tr></table>
</body></html>"""

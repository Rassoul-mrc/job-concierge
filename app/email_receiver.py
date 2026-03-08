# -*- coding: utf-8 -*-
import imaplib
import email
from email.header import decode_header
import re
from datetime import datetime
from config.settings import IMAP_SERVER, IMAP_PORT, JOBS_EMAIL, EMAIL_PASSWORD
from app.utils import logger, get_timestamp


def decode_mime_words(s):
    """Décode les en-têtes MIME encodés."""
    if not s:
        return ""
    decoded_parts = decode_header(s)
    result = []
    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            try:
                result.append(part.decode(encoding or "utf-8", errors="replace"))
            except Exception:
                result.append(part.decode("latin-1", errors="replace"))
        else:
            result.append(str(part))
    return " ".join(result)


def get_email_body(msg):
    """Extrait le corps d'un email (texte ou HTML)."""
    body_text = ""
    body_html = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))
            if "attachment" in content_disposition:
                continue
            try:
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    decoded = payload.decode(charset, errors="replace")
                    if content_type == "text/plain":
                        body_text += decoded
                    elif content_type == "text/html":
                        body_html += decoded
            except Exception:
                pass
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or "utf-8"
                decoded = payload.decode(charset, errors="replace")
                if msg.get_content_type() == "text/html":
                    body_html = decoded
                else:
                    body_text = decoded
        except Exception:
            pass

    return body_text or _html_to_text(body_html), body_html


def _html_to_text(html):
    """Conversion HTML basique en texte."""
    if not html:
        return ""
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<p[^>]*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</p>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_original_sender(msg, body_text):
    """Extrait l'email original de l'expéditeur (en cas de transfert)."""
    # Chercher dans le corps pour les patterns de transfert
    forward_patterns = [
        r"De\s*:\s*([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})",
        r"From\s*:\s*([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})",
        r"Expéditeur\s*:\s*([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})",
    ]
    for pattern in forward_patterns:
        match = re.search(pattern, body_text, re.IGNORECASE | re.MULTILINE)
        if match:
            found_email = match.group(1)
            if found_email.lower() != JOBS_EMAIL.lower():
                return found_email

    # Si pas de pattern de transfert, utiliser l'expéditeur direct
    from_header = decode_mime_words(msg.get("From", ""))
    email_match = re.search(r"([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})", from_header)
    if email_match:
        return email_match.group(1)
    return None


def fetch_new_emails():
    """
    Se connecte à Gmail via IMAP et récupère les emails non lus.
    Retourne une liste de dicts avec les infos de chaque email.
    """
    emails = []

    if not EMAIL_PASSWORD:
        logger.error("❌ EMAIL_PASSWORD non configuré")
        return emails

    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(JOBS_EMAIL, EMAIL_PASSWORD)
        mail.select("INBOX")
        logger.info("✅ Connexion IMAP Gmail réussie")

        _, message_ids = mail.search(None, "UNSEEN")
        ids = message_ids[0].split()
        logger.info(f"📬 {len(ids)} email(s) non lu(s) trouvé(s)")

        for msg_id in ids:
            try:
                _, msg_data = mail.fetch(msg_id, "(RFC822)")
                raw = msg_data[0][1]
                msg = email.message_from_bytes(raw)

                subject = decode_mime_words(msg.get("Subject", "(Sans sujet)"))
                date_str = msg.get("Date", "")
                body_text, body_html = get_email_body(msg)
                sender_email = extract_original_sender(msg, body_text)

                email_data = {
                    "msg_id": msg_id.decode(),
                    "subject": subject,
                    "date": date_str,
                    "body_text": body_text[:10000],  # limite 10k chars
                    "body_html": body_html[:20000],
                    "sender_email": sender_email,
                    "received_at": get_timestamp(),
                }
                emails.append(email_data)
                logger.info(f"📧 Email récupéré: '{subject}' de {sender_email}")

                # Marquer comme lu
                mail.store(msg_id, "+FLAGS", "\\Seen")

            except Exception as e:
                logger.error(f"Erreur traitement email {msg_id}: {e}")
                continue

        mail.logout()

    except imaplib.IMAP4.error as e:
        logger.error(f"❌ Erreur IMAP: {e}")
    except Exception as e:
        logger.error(f"❌ Erreur connexion email: {e}")

    return emails


def test_connection():
    """Teste la connexion IMAP."""
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(JOBS_EMAIL, EMAIL_PASSWORD)
        mail.logout()
        return True, "Connexion réussie"
    except Exception as e:
        return False, str(e)

# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║                     JOB CONCIERGE v1.0                           ║
║              Votre assistant emploi intelligent                   ║
║                                                                  ║
║  Automatise le processus de candidature d'emploi via IA         ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import argparse
import json
import zipfile
from datetime import datetime

# Ajouter le répertoire parent au path
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_PATH)

from config.settings import USERS_DIR, BASE_DIR
from config.plans import PLANS, FREE_TRIAL
from app.utils import (
    logger, setup_logger, ensure_dirs, get_today_str,
    get_timestamp, load_json, save_json
)
from app.user_manager import (
    create_user, find_user_by_email, find_user_by_id,
    get_all_users, get_active_users, get_stats,
    save_master_resume, get_master_resume,
    check_user_quota, increment_packet_count,
    add_pending_job, clear_pending_jobs,
    update_user, get_user_plan_features
)
from app.email_receiver import fetch_new_emails, test_connection
from app.job_parser import parse_job_from_email, extract_resume_from_text
from app.resume_tailor import generate_full_packet
from app.document_generator import generate_all_documents
from app.excel_tracker import create_or_update_tracker
from app.email_sender import (
    send_daily_packets, send_weekly_summary, send_welcome_email
)


# ─────────────────────────────────────────────────────────────────────────────
# ONBOARDING UTILISATEUR (Mode interactif)
# ─────────────────────────────────────────────────────────────────────────────

def interactive_add_user():
    """Ajoute un utilisateur manuellement via le terminal."""
    print("\n" + "="*60)
    print("  ➕  AJOUT D'UN NOUVEL UTILISATEUR")
    print("="*60)

    # Nom
    name = input("👤 Prénom et nom complet: ").strip()
    if not name:
        print("❌ Le nom est requis.")
        return

    # Email
    email = input("📧 Adresse email: ").strip().lower()
    if not email or "@" not in email:
        print("❌ Email invalide.")
        return

    if find_user_by_email(email):
        print(f"⚠️  Email déjà enregistré: {email}")
        return

    # Plan
    print("\n📦 Plans disponibles:")
    print("  trial  — Essai gratuit 7 jours (3 dossiers/jour)")
    print("  basic  — $149/mois (5 dossiers/jour)")
    print("  pro    — $249/mois (10 dossiers/jour)")
    print("  elite  — $399/mois (15 dossiers/jour) ⭐")
    print("  vip    — $599/mois (20 dossiers/jour)")
    plan = input("💳 Choisir un plan [trial]: ").strip().lower() or "trial"
    if plan not in PLANS:
        print(f"❌ Plan invalide. Choisir parmi: {list(PLANS.keys())}")
        return

    # Téléphone (optionnel)
    phone = input("📱 Téléphone (optionnel): ").strip() or None

    # Créer l'utilisateur
    user_id, result = create_user(name, email, plan, phone)
    if not user_id:
        print(f"❌ Erreur: {result}")
        return

    print(f"\n✅ Utilisateur créé avec succès!")
    print(f"   ID: {user_id}")
    print(f"   Nom: {name}")
    print(f"   Email: {email}")
    print(f"   Plan: {plan.upper()}")

    # CV
    add_cv = input("\n📄 Voulez-vous ajouter le CV maintenant? (o/n) [n]: ").strip().lower()
    if add_cv == "o":
        interactive_add_resume(user_id)

    # Email de bienvenue
    send_welcome = input("\n📨 Envoyer l'email de bienvenue? (o/n) [o]: ").strip().lower()
    if send_welcome != "n":
        try:
            profile = find_user_by_id(user_id)
            plan_name = PLANS.get(plan, {}).get("name", plan.upper())
            if send_welcome_email(profile, plan_name):
                print("✅ Email de bienvenue envoyé!")
            else:
                print("⚠️  Email non envoyé (vérifier la config email)")
        except Exception as e:
            print(f"⚠️  Erreur email: {e}")

    return user_id


def interactive_add_resume(user_id):
    """Ajoute le CV d'un utilisateur."""
    profile = find_user_by_id(user_id)
    if not profile:
        print("❌ Utilisateur non trouvé.")
        return

    print(f"\n📄 AJOUT DU CV pour {profile['name']}")
    print("Collez le texte du CV (terminez avec '---END---' sur une nouvelle ligne):")

    lines = []
    while True:
        line = input()
        if line.strip() == "---END---":
            break
        lines.append(line)

    cv_text = "\n".join(lines).strip()
    if not cv_text:
        print("❌ CV vide.")
        return

    print("\n🤖 Extraction du CV avec l'IA...")
    try:
        resume_data = extract_resume_from_text(cv_text)
        if resume_data:
            save_master_resume(user_id, resume_data)
            print(f"✅ CV extrait et sauvegardé pour {resume_data.get('full_name', profile['name'])}")
        else:
            # Sauvegarder le texte brut
            raw_resume = {"raw_text": cv_text, "full_name": profile["name"], "email": profile["email"]}
            save_master_resume(user_id, raw_resume)
            print("⚠️  Extraction partielle — texte brut sauvegardé")
    except Exception as e:
        print(f"❌ Erreur extraction: {e}")
        raw_resume = {"raw_text": cv_text, "full_name": profile["name"]}
        save_master_resume(user_id, raw_resume)


# ─────────────────────────────────────────────────────────────────────────────
# TRAITEMENT D'UNE OFFRE D'EMPLOI
# ─────────────────────────────────────────────────────────────────────────────

def process_single_job(user_id, email_data):
    """
    Traite une seule offre d'emploi pour un utilisateur.
    Génère les documents et met à jour le tracker.
    """
    profile = find_user_by_id(user_id)
    if not profile:
        logger.error(f"Utilisateur {user_id} non trouvé")
        return None

    plan = profile.get("plan", "trial")

    # Vérifier quota
    can_process, reason = check_user_quota(user_id)
    if not can_process:
        logger.warning(f"Quota atteint pour {user_id}: {reason}")
        return None

    # Parser l'offre d'emploi
    logger.info(f"📧 Traitement offre: {email_data.get('subject', 'Sans sujet')}")
    job_data = parse_job_from_email(
        email_data.get("subject", ""),
        email_data.get("body_text", "")
    )

    # Récupérer CV master
    master_resume = get_master_resume(user_id)
    if not master_resume:
        logger.warning(f"⚠️  Pas de CV master pour {user_id} — utilisation d'un profil minimal")
        master_resume = {
            "full_name": profile.get("name", ""),
            "email": profile.get("email", ""),
            "summary": "",
            "work_experience": [],
            "education": [],
            "skills": {},
        }

    # Générer le contenu IA
    logger.info("🤖 Génération du contenu IA...")
    packet_content = generate_full_packet(master_resume, job_data, plan)

    # Générer les documents Word
    logger.info("📝 Génération des documents Word...")
    packet_dir, generated_files = generate_all_documents(user_id, packet_content, master_resume, plan)

    # Incrémenter le compteur
    increment_packet_count(user_id)

    result = {
        "user_id": user_id,
        "job_data": job_data,
        "packet_dir": packet_dir,
        "files": generated_files,
        "generated_at": get_timestamp(),
    }

    company = job_data.get("company", "Entreprise")
    title = job_data.get("title", "Poste")
    logger.info(f"✅ Packet généré: {title} @ {company} ({len(generated_files)} docs)")
    return result


# ─────────────────────────────────────────────────────────────────────────────
# CYCLE QUOTIDIEN
# ─────────────────────────────────────────────────────────────────────────────

def run_daily_email_check():
    """
    Récupère les nouveaux emails et traite les offres d'emploi.
    """
    print("\n📬 Vérification des emails...")
    logger.info("=== VÉRIFICATION EMAILS ===")

    emails = fetch_new_emails()
    if not emails:
        print("📭 Aucun nouvel email.")
        return []

    print(f"📨 {len(emails)} email(s) récupéré(s)")
    processed = []

    for email_data in emails:
        sender = email_data.get("sender_email", "")
        if not sender:
            logger.warning(f"Email sans expéditeur identifiable: {email_data.get('subject')}")
            continue

        # Identifier l'utilisateur
        user = find_user_by_email(sender)
        if not user:
            logger.warning(f"Utilisateur non trouvé pour: {sender}")
            continue

        user_id = user["user_id"]
        logger.info(f"👤 Utilisateur identifié: {user['name']} ({sender})")

        # Ajouter à la file d'attente
        add_pending_job(user_id, email_data)
        processed.append((user_id, email_data))

    print(f"✅ {len(processed)} offre(s) ajoutée(s) à la file d'attente")
    return processed


def run_daily_processing():
    """
    Traite toutes les offres en attente et génère les documents.
    """
    print("\n⚙️  Traitement des offres en attente...")
    logger.info("=== TRAITEMENT OFFRES ===")

    users = get_active_users()
    total_packets = 0

    for user in users:
        user_id = user["user_id"]
        pending = user.get("pending_jobs", [])

        if not pending:
            continue

        logger.info(f"👤 Traitement {user['name']}: {len(pending)} offre(s)")
        user_packets = []

        for email_data in pending:
            result = process_single_job(user_id, email_data)
            if result:
                user_packets.append(result)
                total_packets += 1

        # Mettre à jour tracker Excel
        if user_packets:
            try:
                jobs_for_tracker = [p["job_data"] for p in user_packets]
                create_or_update_tracker(user_id, jobs_for_tracker)
            except Exception as e:
                logger.error(f"Erreur tracker {user_id}: {e}")

        # Vider la file d'attente
        clear_pending_jobs(user_id)

    print(f"✅ {total_packets} packet(s) générés au total")
    return total_packets


def run_daily_send():
    """
    Envoie les dossiers du jour à chaque utilisateur.
    """
    print("\n📤 Envoi des emails quotidiens...")
    logger.info("=== ENVOI EMAILS QUOTIDIENS ===")
    today = get_today_str()
    users = get_active_users()
    sent_count = 0

    for user in users:
        user_id = user["user_id"]
        packets_dir = os.path.join(USERS_DIR, user_id, "packets", today)

        if not os.path.exists(packets_dir):
            continue

        # Collecter les packets du jour
        packets_today = []
        tracker_path = os.path.join(USERS_DIR, user_id, "tracker.xlsx")

        for job_id in os.listdir(packets_dir):
            job_dir = os.path.join(packets_dir, job_id)
            if not os.path.isdir(job_dir):
                continue
            meta_file = os.path.join(job_dir, "metadata.json")
            meta = load_json(meta_file)
            if meta:
                packets_today.append(meta)

        if not packets_today:
            continue

        try:
            if send_daily_packets(user, packets_today, tracker_path):
                sent_count += 1
                logger.info(f"✅ Email envoyé à {user['name']} ({len(packets_today)} dossiers)")
            else:
                logger.error(f"❌ Échec envoi à {user['name']}")
        except Exception as e:
            logger.error(f"❌ Erreur envoi {user['name']}: {e}")

    print(f"✅ Emails envoyés à {sent_count} utilisateur(s)")
    return sent_count


def run_weekly_summary():
    """Envoie le résumé hebdomadaire (à exécuter le samedi)."""
    print("\n📊 Envoi des résumés hebdomadaires...")
    logger.info("=== RÉSUMÉS HEBDOMADAIRES ===")

    users = get_active_users()
    sent_count = 0

    for user in users:
        plan = user.get("plan", "trial")
        if plan not in ("pro", "elite", "vip"):
            continue

        user_id = user["user_id"]
        # Collecter les packets de la semaine
        week_packets = _get_week_packets(user_id)

        if not week_packets:
            continue

        try:
            if send_weekly_summary(user, week_packets):
                sent_count += 1
        except Exception as e:
            logger.error(f"Erreur résumé {user['name']}: {e}")

    print(f"✅ {sent_count} résumé(s) hebdomadaire(s) envoyé(s)")


def _get_week_packets(user_id):
    """Récupère les packets des 7 derniers jours."""
    from datetime import timedelta
    packets = []
    packets_base = os.path.join(USERS_DIR, user_id, "packets")
    if not os.path.exists(packets_base):
        return packets

    for i in range(7):
        day = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        day_dir = os.path.join(packets_base, day)
        if not os.path.exists(day_dir):
            continue
        for job_id in os.listdir(day_dir):
            meta_file = os.path.join(day_dir, job_id, "metadata.json")
            meta = load_json(meta_file)
            if meta:
                packets.append(meta.get("job_data", {}))
    return packets


# ─────────────────────────────────────────────────────────────────────────────
# MENU INTERACTIF
# ─────────────────────────────────────────────────────────────────────────────

def show_header():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║    ██╗ ██████╗ ██████╗      ██████╗ ██████╗ ███╗  ██╗          ║
║    ██║██╔═══██╗██╔══██╗    ██╔════╝██╔═══██╗████╗ ██║          ║
║    ██║██║   ██║██████╔╝    ██║     ██║   ██║██╔██╗██║          ║
║ ██ ██║██║   ██║██╔══██╗    ██║     ██║   ██║██║╚████║          ║
║ ╚████╔╝╚██████╔╝██████╔╝    ╚██████╗╚██████╔╝██║ ╚███║          ║
║  ╚═══╝  ╚═════╝ ╚═════╝      ╚═════╝ ╚═════╝ ╚═╝  ╚══╝          ║
║                                                                  ║
║           C O N C I E R G E   v1.0                               ║
║       Votre assistant emploi intelligent — Powered by GPT-4      ║
╚══════════════════════════════════════════════════════════════════╝
""")


def show_main_menu():
    stats = get_stats()
    print(f"""
┌──────────────────────────────────────────────────────────────────┐
│  📊 Stats: {stats['total_users']} utilisateurs | {stats['active_users']} actifs | {stats['total_packets']} dossiers générés
├──────────────────────────────────────────────────────────────────┤
│  MENU PRINCIPAL                                                  │
│                                                                  │
│  1. ➕ Ajouter un utilisateur                                    │
│  2. 📄 Ajouter/Mettre à jour un CV                               │
│  3. 📧 Vérifier les emails et traiter les offres                 │
│  4. 🎯 Créer un packet manuellement                              │
│  5. 📤 Envoyer les emails quotidiens maintenant                  │
│  6. 📊 Résumé hebdomadaire maintenant                            │
│  7. 👥 Voir tous les utilisateurs                                │
│  8. 🔧 Tester la connexion email                                 │
│  9. 🌐 Lancer les apps web                                       │
│  0. ❌ Quitter                                                   │
└──────────────────────────────────────────────────────────────────┘
""")


def list_users():
    users = get_all_users()
    if not users:
        print("📭 Aucun utilisateur.")
        return

    print(f"\n👥 UTILISATEURS ({len(users)}):")
    print("-" * 80)
    print(f"{'ID':<10} {'Nom':<25} {'Email':<30} {'Plan':<8} {'Statut':<10} {'Dossiers'}")
    print("-" * 80)
    for u in users:
        print(f"{u['user_id']:<10} {u['name'][:24]:<25} {u['email'][:29]:<30} {u.get('plan',''):<8} {u.get('status',''):<10} {u.get('total_packets', 0)}")
    print("-" * 80)


def create_manual_packet():
    """Crée un packet manuellement pour un utilisateur."""
    list_users()
    user_id = input("\n🆔 Entrez l'ID de l'utilisateur: ").strip().upper()
    profile = find_user_by_id(user_id)
    if not profile:
        print("❌ Utilisateur non trouvé.")
        return

    print(f"\n✅ Utilisateur: {profile['name']} ({profile['email']})")
    print("Collez le contenu de l'offre d'emploi (sujet + corps)")
    print("Terminez avec '---END---' sur une nouvelle ligne:")

    lines = []
    while True:
        line = input()
        if line.strip() == "---END---":
            break
        lines.append(line)

    content = "\n".join(lines)
    subject = input("📋 Sujet/titre de l'offre: ").strip()

    email_data = {
        "subject": subject,
        "body_text": content,
        "sender_email": profile["email"],
        "received_at": get_timestamp(),
    }

    print("\n⚙️  Génération du packet en cours...")
    result = process_single_job(user_id, email_data)

    if result:
        print(f"\n✅ Packet généré avec succès!")
        print(f"   Poste: {result['job_data'].get('title', '')}")
        print(f"   Entreprise: {result['job_data'].get('company', '')}")
        print(f"   Documents: {len(result['files'])}")
        print(f"   Dossier: {result['packet_dir']}")
    else:
        print("❌ Échec de la génération du packet.")


def launch_web_apps():
    """Lance les 3 applications Flask."""
    import subprocess
    print("\n🌐 Lancement des applications web...")
    print("  Admin:    http://localhost:5000")
    print("  Chatbot:  http://localhost:5001")
    print("  Site:     http://localhost:5002")
    print("\nAppuyez sur Ctrl+C pour arrêter.")

    procs = []
    try:
        admin_proc = subprocess.Popen(
            [sys.executable, os.path.join(BASE_PATH, "admin", "admin_app.py")],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        procs.append(admin_proc)

        chatbot_proc = subprocess.Popen(
            [sys.executable, os.path.join(BASE_PATH, "app", "chatbot.py")],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        procs.append(chatbot_proc)

        website_proc = subprocess.Popen(
            [sys.executable, os.path.join(BASE_PATH, "app", "website_app.py")],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        procs.append(website_proc)

        print("✅ Applications lancées! Ouvrez votre navigateur.")
        import webbrowser
        import time
        time.sleep(1.5)
        webbrowser.open("http://localhost:5002")

        input("\nAppuyez sur Entrée pour revenir au menu...")
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs:
            try:
                p.terminate()
            except Exception:
                pass


def interactive_menu():
    """Menu interactif principal."""
    show_header()

    while True:
        show_main_menu()
        choice = input("➤ Votre choix: ").strip()

        if choice == "1":
            interactive_add_user()
        elif choice == "2":
            list_users()
            user_id = input("\n🆔 ID utilisateur: ").strip().upper()
            interactive_add_resume(user_id)
        elif choice == "3":
            run_daily_email_check()
            run_daily_processing()
        elif choice == "4":
            create_manual_packet()
        elif choice == "5":
            run_daily_send()
        elif choice == "6":
            run_weekly_summary()
        elif choice == "7":
            list_users()
        elif choice == "8":
            print("\n🔧 Test de connexion email...")
            success, msg = test_connection()
            if success:
                print(f"✅ {msg}")
            else:
                print(f"❌ Erreur: {msg}")
        elif choice == "9":
            launch_web_apps()
        elif choice == "0":
            print("\n👋 Au revoir! Bonne recherche d'emploi!\n")
            sys.exit(0)
        else:
            print("⚠️  Choix invalide.")

        input("\n↩  Appuyez sur Entrée pour continuer...")


# ─────────────────────────────────────────────────────────────────────────────
# MODE AUTOMATISATION (--auto)
# ─────────────────────────────────────────────────────────────────────────────

def run_auto():
    """
    Mode automatisation: vérifier emails + traiter + envoyer.
    À appeler via un scheduler (cron, Task Scheduler).
    """
    now = datetime.now()
    logger.info(f"🚀 Mode auto démarré à {now.strftime('%H:%M')}")
    show_header()
    print(f"🕐 Démarrage mode automatique — {now.strftime('%Y-%m-%d %H:%M')}")

    # 1. Vérifier et récupérer les emails
    run_daily_email_check()

    # 2. Traiter les offres en attente
    run_daily_processing()

    # 3. Envoyer les dossiers quotidiens
    from config.settings import DAILY_SEND_HOUR, WEEKLY_SEND_DAY
    if now.hour >= DAILY_SEND_HOUR:
        run_daily_send()

    # 4. Résumé hebdomadaire (samedi)
    if now.weekday() == WEEKLY_SEND_DAY:
        run_weekly_summary()

    logger.info("✅ Mode auto terminé")
    print("\n✅ Automatisation terminée!")


# ─────────────────────────────────────────────────────────────────────────────
# POINT D'ENTRÉE
# ─────────────────────────────────────────────────────────────────────────────

def main():
    """Point d'entrée principal."""
    # Créer les dossiers nécessaires
    ensure_dirs(USERS_DIR)

    parser = argparse.ArgumentParser(
        description="Job Concierge — Automatisez vos candidatures d'emploi"
    )
    parser.add_argument(
        "--auto", action="store_true",
        help="Mode automatique: vérifier emails + générer packets + envoyer"
    )
    parser.add_argument(
        "--check-emails", action="store_true",
        help="Vérifier les nouveaux emails seulement"
    )
    parser.add_argument(
        "--process", action="store_true",
        help="Traiter les offres en attente seulement"
    )
    parser.add_argument(
        "--send", action="store_true",
        help="Envoyer les emails quotidiens seulement"
    )
    parser.add_argument(
        "--weekly", action="store_true",
        help="Envoyer les résumés hebdomadaires"
    )
    parser.add_argument(
        "--stats", action="store_true",
        help="Afficher les statistiques"
    )
    parser.add_argument(
        "--add-user", action="store_true",
        help="Ajouter un utilisateur en mode non-interactif"
    )

    args = parser.parse_args()

    if args.auto:
        run_auto()
    elif args.check_emails:
        show_header()
        run_daily_email_check()
    elif args.process:
        show_header()
        run_daily_processing()
    elif args.send:
        show_header()
        run_daily_send()
    elif args.weekly:
        show_header()
        run_weekly_summary()
    elif args.stats:
        show_header()
        stats = get_stats()
        print("\n📊 STATISTIQUES:")
        for key, val in stats.items():
            if key != "plan_distribution":
                print(f"  {key}: {val}")
        print("\n📦 Distribution des plans:")
        for plan, count in stats["plan_distribution"].items():
            print(f"  {plan}: {count}")
    else:
        # Mode interactif par défaut
        interactive_menu()


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
import os
from datetime import datetime
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from config.settings import USERS_DIR
from app.utils import logger, sanitize_filename, ensure_dirs

# Couleurs de marque
NAVY = RGBColor(0, 51, 102)       # #003366
DARK_GRAY = RGBColor(51, 51, 51)  # #333333
TEAL = RGBColor(20, 184, 166)     # #14B8A6
ORANGE = RGBColor(249, 115, 22)   # #F97316
LIGHT_GRAY = RGBColor(128, 128, 128)
WHITE = RGBColor(255, 255, 255)


def _set_font(run, name="Arial", size=11, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color


def _add_heading(doc, text, level=1, color=NAVY, size=14, space_before=12, space_after=4):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(space_before)
    para.paragraph_format.space_after = Pt(space_after)
    run = para.add_run(text.upper() if level == 1 else text)
    _set_font(run, size=size, bold=True, color=color)
    return para


def _add_divider(doc, color=NAVY):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(0)
    para.paragraph_format.space_after = Pt(4)
    pPr = para._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), f"{color.red:02X}{color.green:02X}{color.blue:02X}")
    pBdr.append(bottom)
    pPr.append(pBdr)


def _set_margins(doc, top=1.5, bottom=1.5, left=2.0, right=2.0):
    section = doc.sections[0]
    section.top_margin = Cm(top)
    section.bottom_margin = Cm(bottom)
    section.left_margin = Cm(left)
    section.right_margin = Cm(right)


# ─────────────────────────────────────────────────────────────────────────────
# CV PERSONNALISÉ
# ─────────────────────────────────────────────────────────────────────────────

def generate_resume_docx(master_resume, tailored_content, job_data, output_path):
    """Génère le CV Word personnalisé."""
    doc = Document()
    _set_margins(doc, 1.5, 1.5, 2.0, 2.0)

    # Style par défaut
    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(10.5)
    style.font.color.rgb = DARK_GRAY

    # ── EN-TÊTE ──────────────────────────────────────────────
    name = master_resume.get("full_name", "Votre Nom")
    header_para = doc.add_paragraph()
    header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_para.paragraph_format.space_after = Pt(2)
    run = header_para.add_run(name)
    _set_font(run, size=20, bold=True, color=NAVY)

    # Titre du poste ciblé
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_para.paragraph_format.space_after = Pt(4)
    run = title_para.add_run(job_data.get("title", ""))
    _set_font(run, size=11, italic=True, color=TEAL)

    # Contact
    contact_parts = []
    if master_resume.get("email"):
        contact_parts.append(master_resume["email"])
    if master_resume.get("phone"):
        contact_parts.append(master_resume["phone"])
    if master_resume.get("location"):
        contact_parts.append(master_resume["location"])
    if master_resume.get("linkedin"):
        contact_parts.append(master_resume["linkedin"])

    if contact_parts:
        contact_para = doc.add_paragraph()
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_para.paragraph_format.space_after = Pt(8)
        run = contact_para.add_run(" | ".join(contact_parts))
        _set_font(run, size=9, color=DARK_GRAY)

    _add_divider(doc, NAVY)

    # ── RÉSUMÉ PROFESSIONNEL ──────────────────────────────────
    _add_heading(doc, "Résumé Professionnel", level=1)
    _add_divider(doc)
    summary = ""
    if tailored_content and tailored_content.get("professional_summary"):
        summary = tailored_content["professional_summary"]
    elif master_resume.get("summary"):
        summary = master_resume["summary"]

    if summary:
        p = doc.add_paragraph(summary)
        p.paragraph_format.space_after = Pt(6)
        for run in p.runs:
            _set_font(run, size=10.5, color=DARK_GRAY)

    # ── COMPÉTENCES ──────────────────────────────────────────
    _add_heading(doc, "Compétences", level=1)
    _add_divider(doc)

    all_skills = set()
    if tailored_content and tailored_content.get("highlighted_skills"):
        all_skills.update(tailored_content["highlighted_skills"])
    skills_dict = master_resume.get("skills", {})
    for sk_list in skills_dict.values():
        if isinstance(sk_list, list):
            all_skills.update(sk_list[:5])

    if all_skills:
        skills_para = doc.add_paragraph()
        skills_para.paragraph_format.space_after = Pt(6)
        run = skills_para.add_run(" • ".join(list(all_skills)[:20]))
        _set_font(run, size=10, color=DARK_GRAY)

    # ── EXPÉRIENCE PROFESSIONNELLE ────────────────────────────
    _add_heading(doc, "Expérience Professionnelle", level=1)
    _add_divider(doc)

    # Préférer l'expérience tailorée, fallback sur master
    experiences = []
    if tailored_content and tailored_content.get("tailored_experience"):
        experiences = tailored_content["tailored_experience"]
    elif master_resume.get("work_experience"):
        for exp in master_resume["work_experience"]:
            exp_copy = dict(exp)
            bullets = exp.get("responsibilities", []) + exp.get("achievements", [])
            exp_copy["bullets"] = [f"• {b}" if not b.startswith("•") else b for b in bullets]
            experiences.append(exp_copy)

    for exp in experiences[:6]:  # Max 6 expériences
        # Ligne titre - entreprise
        exp_para = doc.add_paragraph()
        exp_para.paragraph_format.space_before = Pt(6)
        exp_para.paragraph_format.space_after = Pt(1)
        title_run = exp_para.add_run(exp.get("title", ""))
        _set_font(title_run, size=11, bold=True, color=NAVY)
        exp_para.add_run(" — ")
        company_run = exp_para.add_run(exp.get("company", ""))
        _set_font(company_run, size=11, bold=True, color=DARK_GRAY)

        # Ligne dates - lieu
        date_para = doc.add_paragraph()
        date_para.paragraph_format.space_after = Pt(3)
        date_str = f"{exp.get('start_date', '')} – {exp.get('end_date', 'Présent')}"
        loc = exp.get("location", "")
        date_run = date_para.add_run(f"{date_str}  |  {loc}" if loc else date_str)
        _set_font(date_run, size=9.5, italic=True, color=LIGHT_GRAY)

        # Bullets
        for bullet in exp.get("bullets", [])[:6]:
            b_para = doc.add_paragraph()
            b_para.paragraph_format.space_after = Pt(1)
            b_para.paragraph_format.left_indent = Cm(0.5)
            text = bullet.lstrip("•").strip()
            run = b_para.add_run(f"• {text}")
            _set_font(run, size=10, color=DARK_GRAY)

    # ── FORMATION ────────────────────────────────────────────
    _add_heading(doc, "Formation", level=1)
    _add_divider(doc)

    for edu in master_resume.get("education", []):
        edu_para = doc.add_paragraph()
        edu_para.paragraph_format.space_before = Pt(4)
        edu_para.paragraph_format.space_after = Pt(1)
        degree_run = edu_para.add_run(f"{edu.get('degree', '')} en {edu.get('field', '')}")
        _set_font(degree_run, size=11, bold=True, color=NAVY)

        inst_para = doc.add_paragraph()
        inst_para.paragraph_format.space_after = Pt(4)
        inst_run = inst_para.add_run(f"{edu.get('institution', '')}  |  {edu.get('graduation_year', '')}")
        _set_font(inst_run, size=10, italic=True, color=DARK_GRAY)

    # ── CERTIFICATIONS ────────────────────────────────────────
    certs = master_resume.get("certifications", [])
    if certs:
        _add_heading(doc, "Certifications", level=1)
        _add_divider(doc)
        for cert in certs:
            c_para = doc.add_paragraph()
            c_para.paragraph_format.space_after = Pt(2)
            run = c_para.add_run(f"• {cert}")
            _set_font(run, size=10, color=DARK_GRAY)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"📄 CV généré: {output_path}")
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# LETTRE DE MOTIVATION
# ─────────────────────────────────────────────────────────────────────────────

def generate_cover_letter_docx(cover_letter_text, master_resume, job_data, output_path):
    """Génère la lettre de motivation en Word."""
    doc = Document()
    _set_margins(doc, 2.5, 2.5, 3.0, 3.0)

    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(11)
    style.font.color.rgb = DARK_GRAY

    if cover_letter_text:
        for line in cover_letter_text.split("\n"):
            p = doc.add_paragraph(line)
            p.paragraph_format.space_after = Pt(6)
            if p.runs:
                _set_font(p.runs[0], size=11, color=DARK_GRAY)
    else:
        doc.add_paragraph("Lettre de motivation non générée.")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"📄 Lettre de motivation générée: {output_path}")
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# GUIDE D'ENTREVUE
# ─────────────────────────────────────────────────────────────────────────────

def generate_interview_prep_docx(questions_data, job_data, output_path):
    """Génère le guide de préparation d'entrevue."""
    doc = Document()
    _set_margins(doc, 2.0, 2.0, 2.5, 2.5)

    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(10.5)
    style.font.color.rgb = DARK_GRAY

    # Titre
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_para.paragraph_format.space_after = Pt(4)
    run = title_para.add_run("GUIDE DE PRÉPARATION D'ENTREVUE")
    _set_font(run, size=16, bold=True, color=NAVY)

    sub_para = doc.add_paragraph()
    sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_para.paragraph_format.space_after = Pt(16)
    run = sub_para.add_run(f"{job_data.get('title', '')} — {job_data.get('company', '')}")
    _set_font(run, size=12, italic=True, color=TEAL)

    if not questions_data:
        doc.add_paragraph("Guide non disponible pour ce plan.")
        doc.save(output_path)
        return output_path

    # Questions comportementales
    beh_questions = questions_data.get("behavioral", [])
    if beh_questions:
        beh_heading = doc.add_paragraph()
        beh_heading.paragraph_format.space_before = Pt(12)
        beh_heading.paragraph_format.space_after = Pt(8)
        run = beh_heading.add_run("QUESTIONS COMPORTEMENTALES")
        _set_font(run, size=13, bold=True, color=TEAL)
        _add_divider(doc, TEAL)

        for i, q in enumerate(beh_questions, 1):
            # Numéro + question
            q_para = doc.add_paragraph()
            q_para.paragraph_format.space_before = Pt(10)
            q_para.paragraph_format.space_after = Pt(3)
            num_run = q_para.add_run(f"Q{i}. ")
            _set_font(num_run, size=11, bold=True, color=TEAL)
            text_run = q_para.add_run(q.get("question", ""))
            _set_font(text_run, size=11, bold=True, color=DARK_GRAY)

            # Réponse suggérée
            if q.get("suggested_answer"):
                ans_para = doc.add_paragraph()
                ans_para.paragraph_format.space_after = Pt(2)
                ans_para.paragraph_format.left_indent = Cm(0.5)
                label_run = ans_para.add_run("Réponse suggérée: ")
                _set_font(label_run, size=10, bold=True, color=LIGHT_GRAY)
                ans_run = ans_para.add_run(q["suggested_answer"])
                _set_font(ans_run, size=10, color=DARK_GRAY)

            # Conseil
            if q.get("tips"):
                tip_para = doc.add_paragraph()
                tip_para.paragraph_format.space_after = Pt(4)
                tip_para.paragraph_format.left_indent = Cm(0.5)
                tip_run = tip_para.add_run(f"💡 {q['tips']}")
                _set_font(tip_run, size=9.5, italic=True, color=LIGHT_GRAY)

    # Questions techniques
    tech_questions = questions_data.get("technical", [])
    if tech_questions:
        tech_heading = doc.add_paragraph()
        tech_heading.paragraph_format.space_before = Pt(20)
        tech_heading.paragraph_format.space_after = Pt(8)
        run = tech_heading.add_run("QUESTIONS TECHNIQUES")
        _set_font(run, size=13, bold=True, color=ORANGE)
        _add_divider(doc, ORANGE)

        for i, q in enumerate(tech_questions, 1):
            q_para = doc.add_paragraph()
            q_para.paragraph_format.space_before = Pt(10)
            q_para.paragraph_format.space_after = Pt(3)
            num_run = q_para.add_run(f"Q{i}. ")
            _set_font(num_run, size=11, bold=True, color=ORANGE)
            text_run = q_para.add_run(q.get("question", ""))
            _set_font(text_run, size=11, bold=True, color=DARK_GRAY)

            if q.get("suggested_answer"):
                ans_para = doc.add_paragraph()
                ans_para.paragraph_format.space_after = Pt(2)
                ans_para.paragraph_format.left_indent = Cm(0.5)
                label_run = ans_para.add_run("Réponse: ")
                _set_font(label_run, size=10, bold=True, color=LIGHT_GRAY)
                ans_run = ans_para.add_run(q["suggested_answer"])
                _set_font(ans_run, size=10, color=DARK_GRAY)

            if q.get("tips"):
                tip_para = doc.add_paragraph()
                tip_para.paragraph_format.space_after = Pt(4)
                tip_para.paragraph_format.left_indent = Cm(0.5)
                tip_run = tip_para.add_run(f"💡 {q['tips']}")
                _set_font(tip_run, size=9.5, italic=True, color=LIGHT_GRAY)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"📄 Guide d'entrevue généré: {output_path}")
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# MESSAGE LINKEDIN & NOTE DE REMERCIEMENT
# ─────────────────────────────────────────────────────────────────────────────

def generate_linkedin_docx(linkedin_text, job_data, output_path):
    """Génère le fichier Word avec le message LinkedIn."""
    doc = Document()
    _set_margins(doc, 2.5, 2.5, 3.0, 3.0)

    title_para = doc.add_paragraph()
    title_para.paragraph_format.space_after = Pt(16)
    run = title_para.add_run("MESSAGE LINKEDIN — CONTACT RECRUTEUR")
    _set_font(run, size=14, bold=True, color=NAVY)
    _add_divider(doc)

    sub = doc.add_paragraph()
    sub.paragraph_format.space_after = Pt(12)
    run = sub.add_run(f"Pour: {job_data.get('title', '')} chez {job_data.get('company', '')}")
    _set_font(run, size=11, italic=True, color=TEAL)

    if linkedin_text:
        for line in linkedin_text.split("\n"):
            p = doc.add_paragraph(line)
            p.paragraph_format.space_after = Pt(6)
            if p.runs:
                _set_font(p.runs[0], size=11, color=DARK_GRAY)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"📄 Message LinkedIn généré")
    return output_path


def generate_thank_you_docx(thank_you_text, job_data, output_path):
    """Génère la note de remerciement post-entrevue."""
    doc = Document()
    _set_margins(doc, 2.5, 2.5, 3.0, 3.0)

    title_para = doc.add_paragraph()
    title_para.paragraph_format.space_after = Pt(16)
    run = title_para.add_run("NOTE DE REMERCIEMENT — POST-ENTREVUE")
    _set_font(run, size=14, bold=True, color=NAVY)
    _add_divider(doc)

    sub = doc.add_paragraph()
    sub.paragraph_format.space_after = Pt(12)
    run = sub.add_run(f"À envoyer après l'entrevue pour: {job_data.get('title', '')} chez {job_data.get('company', '')}")
    _set_font(run, size=11, italic=True, color=TEAL)

    if thank_you_text:
        for line in thank_you_text.split("\n"):
            p = doc.add_paragraph(line)
            p.paragraph_format.space_after = Pt(6)
            if p.runs:
                _set_font(p.runs[0], size=11, color=DARK_GRAY)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"📄 Note de remerciement générée")
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# GÉNÉRATION COMPLÈTE DU PACKET
# ─────────────────────────────────────────────────────────────────────────────

def generate_all_documents(user_id, packet_data, master_resume, plan="basic"):
    """
    Génère tous les documents Word pour un dossier de candidature.
    Retourne la liste des fichiers générés.
    """
    from config.plans import PLANS
    features = PLANS.get(plan, PLANS["basic"])["features"]
    job_data = packet_data.get("job_data", {})

    company = sanitize_filename(job_data.get("company", "Entreprise"))
    title = sanitize_filename(job_data.get("title", "Poste"))
    today = datetime.now().strftime("%Y-%m-%d")
    job_id = job_data.get("job_id", "JOB")

    packet_dir = os.path.join(USERS_DIR, user_id, "packets", today, job_id)
    ensure_dirs(packet_dir)

    generated_files = []

    # 1. CV
    if features.get("tailored_resume") and packet_data.get("tailored_resume"):
        cv_path = os.path.join(packet_dir, f"CV_{company}_{title}.docx")
        generate_resume_docx(master_resume, packet_data["tailored_resume"], job_data, cv_path)
        generated_files.append(("CV Personnalisé", cv_path))

    # 2. Lettre de motivation
    if features.get("cover_letter") and packet_data.get("cover_letter"):
        cl_path = os.path.join(packet_dir, f"Lettre_{company}_{title}.docx")
        generate_cover_letter_docx(packet_data["cover_letter"], master_resume, job_data, cl_path)
        generated_files.append(("Lettre de Motivation", cl_path))

    # 3. Message LinkedIn
    if features.get("linkedin_messages") and packet_data.get("linkedin_message"):
        li_path = os.path.join(packet_dir, f"LinkedIn_{company}_{title}.docx")
        generate_linkedin_docx(packet_data["linkedin_message"], job_data, li_path)
        generated_files.append(("Message LinkedIn", li_path))

    # 4. Guide d'entrevue
    if features.get("interview_prep") and packet_data.get("interview_questions"):
        ip_path = os.path.join(packet_dir, f"Entrevue_{company}_{title}.docx")
        generate_interview_prep_docx(packet_data["interview_questions"], job_data, ip_path)
        generated_files.append(("Guide d'Entrevue", ip_path))

    # 5. Note de remerciement
    if features.get("thank_you_message") and packet_data.get("thank_you_note"):
        ty_path = os.path.join(packet_dir, f"Remerciement_{company}_{title}.docx")
        generate_thank_you_docx(packet_data["thank_you_note"], job_data, ty_path)
        generated_files.append(("Note de Remerciement", ty_path))

    # Sauvegarder métadonnées JSON
    from app.utils import save_json, get_timestamp
    meta = {
        "user_id": user_id,
        "job_data": job_data,
        "plan": plan,
        "files": [{"name": n, "path": p} for n, p in generated_files],
        "generated_at": get_timestamp(),
    }
    save_json(os.path.join(packet_dir, "metadata.json"), meta)

    logger.info(f"✅ {len(generated_files)} documents générés pour {title} @ {company}")
    return packet_dir, generated_files

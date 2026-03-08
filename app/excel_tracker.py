# -*- coding: utf-8 -*-
import os
from datetime import datetime
import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from config.settings import USERS_DIR
from app.utils import logger, ensure_dirs

# Couleurs
TEAL_HEX = "FF14B8A6"
NAVY_HEX = "FF003366"
ORANGE_HEX = "FFF97316"
LIGHT_TEAL_HEX = "FFE6FAF8"
DARK_GRAY_HEX = "FF333333"
WHITE_HEX = "FFFFFFFF"
LIGHT_GRAY_HEX = "FFF5F5F5"
YELLOW_HEX = "FFFFF3CD"
GREEN_HEX = "FFD4EDDA"
RED_HEX = "FFF8D7DA"


def _fill(hex_color):
    return PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")


def _font(name="Calibri", size=11, bold=False, italic=False, color="FF000000"):
    return Font(name=name, size=size, bold=bold, italic=italic, color=color)


def _border(style="thin"):
    s = Side(style=style, color="FFCCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)


def _align(horizontal="left", vertical="center", wrap=False):
    return Alignment(horizontal=horizontal, vertical=vertical, wrap_text=wrap)


def create_or_update_tracker(user_id, new_jobs_today=None):
    """
    Crée ou met à jour le tracker Excel pour un utilisateur.
    Ajoute les nouvelles candidatures en mode cumulatif.
    """
    tracker_path = os.path.join(USERS_DIR, user_id, "tracker.xlsx")

    if os.path.exists(tracker_path):
        wb = openpyxl.load_workbook(tracker_path)
        ws = wb.active
        # Trouver la dernière ligne avec données
        last_row = ws.max_row
        while last_row > 6 and ws.cell(row=last_row, column=1).value is None:
            last_row -= 1
        start_row = last_row + 1
    else:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Suivi Candidatures"
        _setup_tracker_sheet(ws, wb)
        start_row = 7  # Données commencent à la ligne 7

    # Ajouter les nouvelles candidatures
    if new_jobs_today:
        for i, job in enumerate(new_jobs_today):
            row = start_row + i
            _add_job_row(ws, row, job)

    # Mettre à jour les formules du dashboard
    _update_dashboard_formulas(ws)

    wb.save(tracker_path)
    logger.info(f"📊 Tracker Excel mis à jour: {tracker_path}")
    return tracker_path


def _setup_tracker_sheet(ws, wb):
    """Configure la feuille principale du tracker."""
    # Largeurs des colonnes
    col_widths = {
        "A": 12,  # Date
        "B": 30,  # Poste
        "C": 25,  # Entreprise
        "D": 20,  # Lieu
        "E": 15,  # Statut
        "F": 12,  # Candidaturé
        "G": 12,  # Entrevue 1
        "H": 12,  # Entrevue 2
        "I": 12,  # Offre reçue
        "J": 20,  # Salaire
        "K": 15,  # Source
        "L": 40,  # Notes
    }
    for col, width in col_widths.items():
        ws.column_dimensions[col].width = width

    # Hauteurs des lignes
    ws.row_dimensions[1].height = 35
    ws.row_dimensions[2].height = 25
    ws.row_dimensions[3].height = 25
    ws.row_dimensions[4].height = 25
    ws.row_dimensions[5].height = 25
    ws.row_dimensions[6].height = 30

    # ── DASHBOARD (lignes 1-5) ────────────────────────────────

    # Titre principal
    ws.merge_cells("A1:L1")
    title_cell = ws["A1"]
    title_cell.value = "JOB CONCIERGE — SUIVI DE CANDIDATURES"
    title_cell.fill = _fill(NAVY_HEX)
    title_cell.font = _font(size=16, bold=True, color=WHITE_HEX)
    title_cell.alignment = _align("center")

    # Labels dashboard
    dashboard_labels = [
        ("A2", "Total candidatures"),
        ("C2", "En cours"),
        ("E2", "Entrevues"),
        ("G2", "Offres reçues"),
        ("I2", "Acceptées"),
        ("K2", "Taux de succès"),
    ]
    dashboard_values = [
        ("B2", '=COUNTA(A7:A1000)'),
        ("D2", '=COUNTIF(E7:E1000,"En cours")'),
        ("F2", '=COUNTIF(G7:G1000,"<>")'),
        ("H2", '=COUNTIF(E7:E1000,"Offre reçue")'),
        ("J2", '=COUNTIF(E7:E1000,"Accepté")'),
        ("L2", '=IF(COUNTA(A7:A1000)>0,ROUND(COUNTIF(E7:E1000,"Accepté")/COUNTA(A7:A1000)*100,1)&"%","0%")'),
    ]

    for cell_ref, label in dashboard_labels:
        c = ws[cell_ref]
        c.value = label
        c.fill = _fill(TEAL_HEX)
        c.font = _font(size=10, bold=True, color=WHITE_HEX)
        c.alignment = _align("center")

    for cell_ref, formula in dashboard_values:
        c = ws[cell_ref]
        c.value = formula
        c.fill = _fill(LIGHT_TEAL_HEX)
        c.font = _font(size=14, bold=True, color=NAVY_HEX)
        c.alignment = _align("center")

    # Fusionner les cellules de valeur
    for col_start, col_end in [("B", "B"), ("D", "D"), ("F", "F"), ("H", "H"), ("J", "J"), ("L", "L")]:
        pass  # Pas de fusion nécessaire ici

    # Ligne vide de séparation
    ws.merge_cells("A3:L3")
    ws["A3"].fill = _fill("FFEEEEEE")

    # Résumé par statut
    status_labels = ["A4", "C4", "E4", "G4", "I4", "K4"]
    status_values = ["B4", "D4", "F4", "H4", "J4", "L4"]
    statuses = ["Soumis", "Refusé", "Sans réponse", "Entrevue 1", "Entrevue 2", "Offre"]
    formulas = [
        '=COUNTIF(E7:E1000,"Soumis")',
        '=COUNTIF(E7:E1000,"Refusé")',
        '=COUNTIF(E7:E1000,"Sans réponse")',
        '=COUNTIF(G7:G1000,"<>")+"0"',
        '=COUNTIF(H7:H1000,"<>")+"0"',
        '=COUNTIF(E7:E1000,"Offre reçue")',
    ]
    for ref, label in zip(status_labels, statuses):
        c = ws[ref]
        c.value = label
        c.fill = _fill(ORANGE_HEX)
        c.font = _font(size=9, bold=True, color=WHITE_HEX)
        c.alignment = _align("center")

    for ref, formula in zip(status_values, formulas):
        c = ws[ref]
        c.value = formula
        c.fill = _fill(LIGHT_GRAY_HEX)
        c.font = _font(size=12, bold=True, color=DARK_GRAY_HEX)
        c.alignment = _align("center")

    ws.merge_cells("A5:L5")
    ws["A5"].fill = _fill("FFEEEEEE")

    # ── EN-TÊTES DES COLONNES (ligne 6) ──────────────────────
    headers = [
        "Date", "Poste", "Entreprise", "Lieu", "Statut",
        "Candidaturé", "Entrevue 1", "Entrevue 2", "Offre Reçue",
        "Salaire Offert", "Source", "Notes"
    ]
    for col, header in enumerate(headers, 1):
        c = ws.cell(row=6, column=col)
        c.value = header
        c.fill = _fill(TEAL_HEX)
        c.font = _font(size=11, bold=True, color=WHITE_HEX)
        c.alignment = _align("center")
        c.border = _border()

    # ── VALIDATIONS ───────────────────────────────────────────
    # Dropdown Statut
    dv_status = DataValidation(
        type="list",
        formula1='"En cours,Soumis,Sans réponse,Entrevue 1,Entrevue 2,Test technique,Offre reçue,Accepté,Refusé,Retiré"',
        allow_blank=True
    )
    dv_status.error = "Choisir un statut valide"
    dv_status.errorTitle = "Statut invalide"
    ws.add_data_validation(dv_status)
    dv_status.add("E7:E1000")

    # Dropdown Source
    dv_source = DataValidation(
        type="list",
        formula1='"Email transféré,LinkedIn,Indeed,Glassdoor,Site entreprise,Référence,Autre"',
        allow_blank=True
    )
    ws.add_data_validation(dv_source)
    dv_source.add("K7:K1000")

    # Dropdown Candidaturé
    dv_applied = DataValidation(type="list", formula1='"Oui,Non"', allow_blank=True)
    ws.add_data_validation(dv_applied)
    dv_applied.add("F7:F1000")

    # Figer les lignes 1-6
    ws.freeze_panes = "A7"


def _add_job_row(ws, row, job):
    """Ajoute une ligne de candidature."""
    today = datetime.now().strftime("%Y-%m-%d")

    values = [
        today,
        job.get("title", ""),
        job.get("company", ""),
        job.get("location", ""),
        "En cours",
        "Non",
        "",   # Entrevue 1
        "",   # Entrevue 2
        "",   # Offre reçue
        job.get("salary", ""),
        "Email transféré",
        job.get("job_summary", "")[:200] if job.get("job_summary") else "",
    ]

    # Couleurs alternées
    bg = LIGHT_TEAL_HEX if row % 2 == 0 else WHITE_HEX

    for col, value in enumerate(values, 1):
        c = ws.cell(row=row, column=col)
        c.value = value
        c.fill = _fill(bg)
        c.font = _font(size=10)
        c.border = _border()
        c.alignment = _align("left", wrap=(col == 12))


def _update_dashboard_formulas(ws):
    """Rien à faire, les formules se calculent automatiquement."""
    pass

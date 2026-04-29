
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
import os


def exporter_pdf(seances, titre="Fiche de Suivi Pédagogique", chemin=None):
    """Génère un PDF de la fiche de suivi pédagogique."""
    if not chemin:
        chemin = os.path.join(os.path.expanduser("~"), "Desktop", "fiche_suivi.pdf")

    doc = SimpleDocTemplate(chemin, pagesize=A4,
                             topMargin=2*cm, bottomMargin=2*cm,
                             leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()

    titre_style = ParagraphStyle("titre", parent=styles["Title"],
                                  fontSize=16,
                                  textColor=colors.HexColor("#1a3a5c"),
                                  alignment=TA_CENTER, spaceAfter=6)
    sous_titre_style = ParagraphStyle("sous_titre", parent=styles["Normal"],
                                       fontSize=10, textColor=colors.grey,
                                       alignment=TA_CENTER, spaceAfter=20)

    elements = []

    # En-tête
    elements.append(Paragraph("ESITEC - SUP DE CO DAKAR", titre_style))
    elements.append(Paragraph(titre,
                               ParagraphStyle("t2", parent=styles["Heading1"],
                                              fontSize=14, alignment=TA_CENTER,
                                              textColor=colors.HexColor("#2563eb"))))
    elements.append(Paragraph(
        f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}",
        sous_titre_style
    ))
    elements.append(Spacer(1, 0.5*cm))

    # Tableau
    en_tetes = ["#", "Date", "Cours", "Enseignant", "Heure", "Durée", "Statut"]
    data = [en_tetes]

    statut_map = {
        "VALIDEE":    "Validée",
        "REJETEE":    "Rejetée",
        "EN_ATTENTE": "En attente"
    }

    for i, s in enumerate(seances, 1):
        date_str  = s.date_seance.strftime("%d/%m/%Y") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)
        heure_str = str(s.heure_debut)[:5] if s.heure_debut else ""
        data.append([
            str(i),
            date_str,
            s.cours_intitule[:25] + "..." if len(s.cours_intitule) > 25 else s.cours_intitule,
            getattr(s, 'enseignant_nom', ''),
            heure_str,
            f"{s.duree} min",
            statut_map.get(s.statut, s.statut)
        ])

    col_widths = [0.8*cm, 2.5*cm, 4*cm, 3.5*cm, 1.8*cm, 2*cm, 2.5*cm]
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  colors.HexColor("#1a3a5c")),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  9),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("FONTSIZE",      (0, 1), (-1, -1), 8),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4f8")]),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 1*cm))

    # Résumé statistiques
    total   = len(seances)
    validees = sum(1 for s in seances if s.statut == "VALIDEE")
    total_h  = sum(s.duree for s in seances) // 60
    total_min = sum(s.duree for s in seances) % 60

    resume = f"Total séances : {total}   |   Validées : {validees}   |   Volume horaire total : {total_h}h{total_min:02d}min"
    elements.append(Paragraph(resume,
                               ParagraphStyle("resume", parent=styles["Normal"],
                                              fontSize=9,
                                              textColor=colors.HexColor("#475569"),
                                              alignment=TA_CENTER)))
    doc.build(elements)
    return chemin


def exporter_excel(seances, titre="Suivi Pédagogique", chemin=None):
    """Génère un fichier Excel de la fiche de suivi."""
    if not chemin:
        chemin = os.path.join(os.path.expanduser("~"), "Desktop", "fiche_suivi.xlsx")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Suivi Pédagogique"

    # Styles
    header_fill = PatternFill("solid", fgColor="1a3a5c")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    alt_fill    = PatternFill("solid", fgColor="EFF6FF")
    center      = Alignment(horizontal="center", vertical="center")
    border      = Border(
        left=Side(style="thin",   color="CBD5E1"),
        right=Side(style="thin",  color="CBD5E1"),
        top=Side(style="thin",    color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1")
    )

    # Titre principal
    ws.merge_cells("A1:H1")
    ws["A1"] = f"ESITEC - {titre}"
    ws["A1"].font      = Font(bold=True, size=14, color="1a3a5c")
    ws["A1"].alignment = center

    ws.merge_cells("A2:H2")
    ws["A2"] = f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
    ws["A2"].font      = Font(italic=True, size=9, color="64748B")
    ws["A2"].alignment = center

    # En-têtes colonnes
    headers = ["N°", "Date", "Cours", "Enseignant", "Heure", "Durée (min)", "Contenu", "Statut"]
    for col, h in enumerate(headers, 1):
        cell            = ws.cell(row=4, column=col, value=h)
        cell.fill       = header_fill
        cell.font       = header_font
        cell.alignment  = center
        cell.border     = border

    # Données
    statut_map = {
        "VALIDEE":    "Validée",
        "REJETEE":    "Rejetée",
        "EN_ATTENTE": "En attente"
    }

    for i, s in enumerate(seances, 1):
        row_num   = 4 + i
        date_str  = s.date_seance.strftime("%d/%m/%Y") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)
        heure_str = str(s.heure_debut)[:5] if s.heure_debut else ""
        fill      = alt_fill if i % 2 == 0 else PatternFill("solid", fgColor="FFFFFF")

        values = [
            i, date_str, s.cours_intitule,
            getattr(s, 'enseignant_nom', ''),
            heure_str, s.duree, s.contenu,
            statut_map.get(s.statut, s.statut)
        ]
        for col, val in enumerate(values, 1):
            cell           = ws.cell(row=row_num, column=col, value=val)
            cell.fill      = fill
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.border    = border

    # Largeurs colonnes
    for col, w in enumerate([5, 12, 25, 20, 10, 12, 40, 15], 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = w

    ws.row_dimensions[4].height = 20

    wb.save(chemin)
    return chemin
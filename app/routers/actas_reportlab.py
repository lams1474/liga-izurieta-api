# app/routers/actas_reportlab.py
from fastapi import APIRouter, Form, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
import tempfile, os, datetime, json

router = APIRouter(prefix="/actas/reportlab", tags=["actas_reportlab"])

def _safe_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)

def generate_acta_pdf(path_out: str,
                      torneo_nombre: str,
                      fecha_str: str,
                      club_local: str,
                      club_visitante: str,
                      jugadores_local: list,
                      jugadores_visit: list,
                      suplentes_local: list,
                      suplentes_visit: list,
                      cuerpo_local: list,
                      cuerpo_visit: list,
                      marcador_local: int,
                      marcador_visit: int,
                      tarjetas_local: list,
                      tarjetas_visit: list,
                      tarjetas_rojas_local: list,
                      tarjetas_rojas_visit: list,
                      novedades: str,
                      firma_arbitro_path: str = None,
                      firma_veedor_path: str = None,
                      logo_path: str = None,
                      disciplina: str = "futbol"):
    """
    Genera PDF Acta (A4 vertical) con el diseño oficial (tablas, líneas, encabezado).
    jugadores_*: lista de dicts con {numero, nombre, goles, ta, tr}
    suplentes_*: lista de strings (o dicts)
    cuerpo_*: lista de strings (DT, AT, PF, etc.)
    tarjetas_*: lista de dicts {no, nombre, motivo}
    """
    c = canvas.Canvas(path_out, pagesize=A4)
    width, height = A4  # punto

    margin_x = 18 * mm
    y = height - 18 * mm

    # Logo (si existe)
    if logo_path and os.path.exists(logo_path):
        try:
            # ancho 28mm aprox
            c.drawImage(logo_path, margin_x, y - 20*mm, width=28*mm, height=28*mm, preserveAspectRatio=True, mask='auto')
        except Exception:
            pass

    # Encabezado (centrado)
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(width/2, y - 4*mm, "LIGA DEPORTIVA BARRIAL JOSÉ I. IZURIETA")
    c.setFont("Helvetica", 9)
    c.drawCentredString(width/2, y - 9*mm, "PUJILÍ - ECUADOR     FUNDADA EL 09 DE MARZO DEL 2013")
    c.drawCentredString(width/2, y - 14*mm, f"COPA JOSÉ I. IZURIETA 2026  —  ACTA DE JUEGO ({disciplina.upper()})")
    y -= 30*mm

    # Vocal / Fecha / Clubes
    c.setFont("Helvetica", 9)
    c.drawString(margin_x, y, "VOCAL DE TURNO: __________________________")
    c.drawRightString(width - margin_x, y, f"FECHA: {fecha_str}")
    y -= 8*mm
    c.drawString(margin_x, y, f"CLUB: {club_local}")
    c.drawRightString(width - margin_x, y, f"CLUB: {club_visitante}")
    y -= 10*mm

    # Label columnas jugadores: left (local) and right (visitante)
    col_width_left = (width - 2*margin_x) / 2 - 6*mm
    col_x_left = margin_x
    col_x_right = margin_x + (width - 2*margin_x)/2 + 6*mm

    # Headers
    def draw_players_table(x, start_y, jugadores, title):
        row_h = 7*mm
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x, start_y, title)
        y0 = start_y - 6*mm
        # table header
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x, y0, "NO.")
        c.drawString(x + 18*mm, y0, "NOMBRES DE JUGADORES")
        c.drawString(x + col_width_left - 80*mm, y0, "GOL")
        c.drawString(x + col_width_left - 60*mm, y0, "T.A")
        c.drawString(x + col_width_left - 44*mm, y0, "T.R")
        # rows
        c.setFont("Helvetica", 8)
        yy = y0 - 6*mm
        for p in jugadores:
            # p expected dict with keys: numero, nombres, goles, ta, tr
            no = str(p.get("numero",""))
            nombres = p.get("nombres","")
            goles = str(p.get("goles",""))
            ta = str(p.get("ta",""))
            tr = str(p.get("tr",""))
            c.drawString(x, yy, no)
            c.drawString(x + 18*mm, yy, nombres[:45])
            c.drawRightString(x + col_width_left - 80*mm + 12*mm, yy, goles)
            c.drawRightString(x + col_width_left - 60*mm + 12*mm, yy, ta)
            c.drawRightString(x + col_width_left - 44*mm + 12*mm, yy, tr)
            yy -= row_h
            # safety: stop if space finished
            if yy < 40*mm:
                break
        return yy

    yy_left = draw_players_table(col_x_left, y, jugadores_local, "LOCAL")
    yy_right = draw_players_table(col_x_right, y, jugadores_visit, "VISITANTE")

    # Suplentes below players (attempt to place)
    y_supl = min(yy_left, yy_right) - 6*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin_x, y_supl, "SUPLENTES")
    c.drawString(width/2 + 6*mm, y_supl, "SUPLENTES")
    y_supl -= 6*mm
    c.setFont("Helvetica", 8)
    # print up to 8 suplentes for fútbol, 7 for futsala (we assume list)
    for i, s in enumerate(suplentes_local[:12]):
        c.drawString(margin_x, y_supl - i*6*mm, str(s))
    for i, s in enumerate(suplentes_visit[:12]):
        c.drawString(width/2 + 6*mm, y_supl - i*6*mm, str(s))

    # Cuerpo técnico
    y_ct = y_supl - (max(len(suplentes_local), len(suplentes_visit)))*6*mm - 6*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin_x, y_ct, "CUERPO TECNICO")
    c.drawString(width/2 + 6*mm, y_ct, "CUERPO TECNICO")
    c.setFont("Helvetica", 8)
    for i, ct in enumerate(cuerpo_local[:6]):
        c.drawString(margin_x, y_ct - 6*mm - i*6*mm, ct)
    for i, ct in enumerate(cuerpo_visit[:6]):
        c.drawString(width/2 + 6*mm, y_ct - 6*mm - i*6*mm, ct)

    # Marcador y firmas
    y_firm = y_ct - 6*mm - max(len(cuerpo_local), len(cuerpo_visit))*6*mm - 6*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin_x, y_firm, f"Marcador: {marcador_local}")
    c.drawRightString(width - margin_x, y_firm, f"Marcador: {marcador_visit}")
    y_firm -= 10*mm

    # Observaciones / novedades
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin_x, y_firm, "NOVEDADES:")
    c.setFont("Helvetica", 8)
    text_y = y_firm - 6*mm
    for line in (novedades or "").splitlines()[:6]:
        c.drawString(margin_x, text_y, line)
        text_y -= 6*mm

    # Tarjetas (list)
    tx_y = text_y - 6*mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin_x, tx_y, "TARJETAS AMARILLAS - LOCAL")
    c.drawString(width/2 + 6*mm, tx_y, "TARJETAS AMARILLAS - VISITANTE")
    c.setFont("Helvetica", 8)
    for i, t in enumerate(tarjetas_local[:6]):
        c.drawString(margin_x, tx_y - (i+1)*6*mm, f"{t.get('no','')} {t.get('nombre','')} - {t.get('motivo','')[:50]}")
    for i, t in enumerate(tarjetas_visit[:6]):
        c.drawString(width/2 + 6*mm, tx_y - (i+1)*6*mm, f"{t.get('no','')} {t.get('nombre','')} - {t.get('motivo','')[:50]}")

    # Firmas (try to draw signature images if provided)
    sig_y = 40*mm
    if firma_arbitro_path and os.path.exists(firma_arbitro_path):
        try:
            c.drawImage(firma_arbitro_path, margin_x, sig_y, width=60*mm, height=20*mm, mask='auto')
        except Exception:
            pass
    c.drawString(margin_x + 65*mm, sig_y + 4*mm, "FIRMA SR. ÁRBITRO:")
    if firma_veedor_path and os.path.exists(firma_veedor_path):
        try:
            c.drawImage(firma_veedor_path, width/2 + 20*mm, sig_y, width=60*mm, height=20*mm, mask='auto')
        except Exception:
            pass
    c.drawString(width/2 + 85*mm, sig_y + 4*mm, "FIRMA DEL SR. VEEDOR:")

    # footer lines
    c.setFont("Helvetica", 8)
    c.drawCentredString(width/2, 18*mm, "FIRMA PRESIDENTE C.D.LDBJII    FIRMA SECRETARIO C.D.LDBJII    FIRMA VOCAL C.D.LDBJII")

    c.showPage()
    c.save()
    return path_out

@router.post("/generate")
async def generate(match_id: int = Form(...),
                   torneo_nombre: str = Form("Copa José I. Izurieta 2026"),
                   fecha: str = Form(None),
                   club_local: str = Form(...),
                   club_visitante: str = Form(...),
                   jugadores_local: str = Form(""),   # JSON string or pipe-separated
                   jugadores_visit: str = Form(""),
                   suplentes_local: str = Form(""),
                   suplentes_visit: str = Form(""),
                   cuerpo_local: str = Form(""),
                   cuerpo_visit: str = Form(""),
                   marcador_local: int = Form(0),
                   marcador_visit: int = Form(0),
                   tarjetas_local: str = Form(""),
                   tarjetas_visit: str = Form(""),
                   novedades: str = Form(""),
                   firma_arbitro: UploadFile = File(None),
                   firma_veedor: UploadFile = File(None),
                   logo: UploadFile = File(None),
                   disciplina: str = Form("futbol")):
    # Parse lists (we support pipe-separated or JSON)
    def parse_list(s):
        try:
            obj = json.loads(s)
            return obj
        except Exception:
            if not s:
                return []
            return [x.strip() for x in s.split("|") if x.strip()]

    def parse_players(s):
        try:
            arr = json.loads(s)
            return arr
        except Exception:
            if not s:
                return []
            out = []
            for item in s.split("|"):
                item = item.strip()
                if not item: continue
                # try "14 Nombre 2 1  " or "14|Nombre|2|1|0" etc
                parts = item.split(",") if "," in item else item.split(";") if ";" in item else item.split("|")
                if len(parts) >= 5:
                    out.append({"numero": parts[0].strip(), "nombres": parts[1].strip(), "goles": parts[2].strip(), "ta": parts[3].strip(), "tr": parts[4].strip()})
                else:
                    # fallback put entire string as name
                    out.append({"numero": "", "nombres": item, "goles": "", "ta": "", "tr": ""})
            return out

    jugadores_local_list = parse_players(jugadores_local)
    jugadores_visit_list = parse_players(jugadores_visit)
    suplentes_local_list = parse_list(suplentes_local)
    suplentes_visit_list = parse_list(suplentes_visit)
    cuerpo_local_list = parse_list(cuerpo_local)
    cuerpo_visit_list = parse_list(cuerpo_visit)
    tarjetas_local_list = parse_list(tarjetas_local)
    tarjetas_visit_list = parse_list(tarjetas_visit)

    # save uploaded signatures / logo to temp files
    tmp_files = []
    firma_arbitro_path = None
    firma_veedor_path = None
    logo_path = None
    try:
        if firma_arbitro:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix="_firma_arbitro.png")
            tmp.write(await firma_arbitro.read())
            tmp.close()
            tmp_files.append(tmp.name)
            firma_arbitro_path = tmp.name
        if firma_veedor:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix="_firma_veedor.png")
            tmp.write(await firma_veedor.read())
            tmp.close()
            tmp_files.append(tmp.name)
            firma_veedor_path = tmp.name
        if logo:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix="_logo.png")
            tmp.write(await logo.read())
            tmp.close()
            tmp_files.append(tmp.name)
            logo_path = tmp.name

        fecha_str = fecha or datetime.datetime.now().strftime("%d/%m/%Y")
        ts = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"acta_{_safe_filename(str(match_id))}_{ts}.pdf"
        out_path = os.path.join(os.getcwd(), filename)

        generate_acta_pdf(out_path,
                          torneo_nombre,
                          fecha_str,
                          club_local,
                          club_visitante,
                          jugadores_local_list,
                          jugadores_visit_list,
                          suplentes_local_list,
                          suplentes_visit_list,
                          cuerpo_local_list,
                          cuerpo_visit_list,
                          marcador_local,
                          marcador_visit,
                          tarjetas_local_list,
                          tarjetas_visit_list,
                          novedades,
                          firma_arbitro_path,
                          firma_veedor_path,
                          logo_path,
                          disciplina)

        return FileResponse(out_path, media_type="application/pdf", filename=filename)
    finally:
        # cleanup temp signature/logo files AFTER response (they persist until server cleans them)
        for f in tmp_files:
            try:
                os.unlink(f)
            except Exception:
                pass
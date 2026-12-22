import base64
from datetime import date, datetime
from pathlib import Path
import re
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Preinscripción 2027 | Escuela de Básquet Pico Truncado",
    page_icon="🏀",
    layout="centered",
)

APP_DIR = Path(__file__).parent
COVER_PATH = APP_DIR / "assets" / "portada_2027.jpg"

DATA_DIR = Path("data")
RECEIPTS_DIR = DATA_DIR / "comprobantes"
DATA_DIR.mkdir(exist_ok=True)
RECEIPTS_DIR.mkdir(exist_ok=True)
CSV_PATH = DATA_DIR / "preinscripciones_2027.csv"

# Link de pago de Mercado Pago ($ 15.000)
DEFAULT_MP_URL = "https://mpago.la/266GzN6"
MP_URL = (
    st.secrets.get("MERCADO_PAGO_URL", DEFAULT_MP_URL)
    if hasattr(st, "secrets")
    else DEFAULT_MP_URL
).strip()

# ID de la Planilla Maestra Temporada 2027 en Google Sheets
DEFAULT_SHEET_ID = "1a1CX9AqhZzT7l29ZKNmEogUyZEDTeoQm1k7DaTSefTs"
DEFAULT_TAB_NAME = "Preinscripciones"

# URL del Web App de Google Apps Script (/exec) para subir fotos/PDF con tu propia cuota de Drive
DEFAULT_UPLOAD_WEBHOOK_URL = ""

COLUMNS = [
    "Fecha Registro",
    "Apellido y Nombre",
    "Fecha de Nacimiento",
    "DNI",
    "Rama",
    "Categoría 2027",
    "Situación",
    "Probable Turno de Escuela",
    "Pagó Cuota Enero ($ 15.000)",
    "Comprobante Pago",
    "Tutor Responsable",
    "Teléfono Tutor",
    "Obra Social",
    "Observaciones Médicas",
    "Disponibilidad Horaria",
]


def load_data() -> pd.DataFrame:
    if CSV_PATH.exists():
        return pd.read_csv(CSV_PATH, dtype=str).fillna("")
    return pd.DataFrame(columns=COLUMNS)


def get_google_credentials():
    if not (hasattr(st, "secrets") and "gcp_service_account" in st.secrets):
        return None
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    return Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]),
        scopes=scopes,
    )


def safe_filename(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", text.strip())[:40] or "jugador"


def save_receipt(uploaded_file, dni: str, categoria: str) -> str:
    """Guarda la foto/PDF del comprobante localmente y, si está configurado
    DRIVE_UPLOAD_WEBHOOK_URL (Google Apps Script), lo sube usando tu propia
    cuota de Google Drive y devuelve el enlace directo.
    """
    if uploaded_file is None:
        return "No adjuntado"

    ext = Path(uploaded_file.name).suffix.lower() or ".jpg"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"comprobante_{safe_filename(dni)}_{safe_filename(categoria)}_{stamp}{ext}"
    file_bytes = uploaded_file.getvalue()

    local_path = RECEIPTS_DIR / fname
    local_path.write_bytes(file_bytes)

    webhook_url = (
        st.secrets.get("DRIVE_UPLOAD_WEBHOOK_URL", DEFAULT_UPLOAD_WEBHOOK_URL)
        if hasattr(st, "secrets")
        else DEFAULT_UPLOAD_WEBHOOK_URL
    ).strip()

    if webhook_url:
        try:
            payload = {
                "fileName": fname,
                "mimeType": uploaded_file.type or "application/octet-stream",
                "content": base64.b64encode(file_bytes).decode("ascii"),
            }
            resp = requests.post(webhook_url, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if data.get("ok") and data.get("url"):
                return data["url"]
            st.warning(
                f"El comprobante se guardó localmente, pero Google Drive devolvió un error ({data.get('error', 'sin detalle')})."
            )
        except Exception as exc:
            st.warning(
                f"El comprobante se guardó localmente, pero no se pudo subir a Google Drive ({exc})."
            )
        return f"Local: {fname}"

    st.info(
        "El comprobante se guardó localmente. Para subirlo automáticamente a tu Drive sin límite de cuota de cuenta de servicio, configurá `DRIVE_UPLOAD_WEBHOOK_URL` en **Settings > Secrets** (ver `google_apps_script_comprobantes.gs`)."
    )
    return f"Local: {fname}"


def save_to_google_sheet(row: dict) -> bool:
    creds = get_google_credentials()
    if creds is None:
        return False

    import gspread

    client = gspread.authorize(creds)
    sheet_id = st.secrets.get("GOOGLE_SHEET_ID", DEFAULT_SHEET_ID)
    tab_name = st.secrets.get("GOOGLE_SHEET_TAB", DEFAULT_TAB_NAME)

    sh = client.open_by_key(sheet_id)
    try:
        ws = sh.worksheet(tab_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=tab_name, rows=1000, cols=len(COLUMNS))
        ws.append_row(COLUMNS, value_input_option="USER_ENTERED")

    existing_headers = ws.row_values(1)
    if existing_headers != COLUMNS:
        ws.update(range_name="A1", values=[COLUMNS])

    ws.append_row([row[col] for col in COLUMNS], value_input_option="USER_ENTERED")
    return True


def save_submission(row: dict) -> str:
    df = load_data()
    new_df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    new_df.to_csv(CSV_PATH, index=False)

    try:
        if save_to_google_sheet(row):
            return "sheet"
    except Exception as exc:
        st.warning(
            f"El registro se guardó localmente, pero no se pudo enviar a Google Sheets ({exc})."
        )
    return "csv"


def assign_category(birth_date: date) -> str:
    year = birth_date.year
    if year >= 2022:
        return "Naranjita"
    if year in (2020, 2021):
        return "Cebollitas"
    if year in (2018, 2019):
        return "U9"
    if year in (2016, 2017):
        return "U11"
    if year in (2014, 2015):
        return "U13"
    if year in (2012, 2013):
        return "U15"
    if year in (2010, 2011):
        return "U17"
    return "Mayores"


def render_payment_box(show_note: bool = True) -> None:
    st.markdown("### 1️⃣ Cuota de Socio Enero 2027 — $ 15.000")
    st.markdown(
        "Abonando la cuota de socio durante enero podés contar con horarios para "
        "**ir al club a tirar** cuando esté abierto o **pedir la llave** *(siempre acompañado por un mayor)*."
    )
    if MP_URL:
        st.link_button(
            "💳 Pagar $ 15.000 con Mercado Pago",
            MP_URL,
            type="primary",
            use_container_width=True,
        )
        if show_note:
            st.caption(
                "Al hacer clic se abrirá Mercado Pago en una pestaña nueva. "
                "Luego volvé acá para completar tu planilla y adjuntar el comprobante."
            )
    else:
        st.warning(
            "Falta configurar el link de Mercado Pago (`MERCADO_PAGO_URL`) en `app.py` "
            "o en Streamlit Cloud (**Settings > Secrets**)."
        )


def render_home_page() -> None:
    if COVER_PATH.exists():
        st.image(str(COVER_PATH), use_container_width=True)
    else:
        st.title("🏀 Escuela de Básquet de Pico Truncado")
        st.subheader("¡Reservá tu vacante 2027!")

    st.write("")
    if st.button("🏀 Preinscripción 2027", type="primary", use_container_width=True):
        st.session_state["pagina"] = "preinscripcion"
        st.rerun()


def render_registration_page() -> None:
    if st.button("⬅️ Volver al inicio"):
        st.session_state["pagina"] = "inicio"
        st.rerun()

    st.title("🏀 Escuela de Básquet de Pico Truncado")
    st.subheader("Preinscripción Temporada 2027 — Todas las categorías")

    st.info(
        "📅 **Fechas clave:** Actividades recreativas e inscripción presencial del **27 al 29 de enero**. "
        "Inicio de entrenamientos: **1 de febrero de 2027**."
    )

    render_payment_box()

    st.divider()
    st.markdown("### 2️⃣ Completá y enviá tu planilla de preinscripción")
    st.markdown(
        "Seleccioná la fecha de nacimiento para asignar la categoría automáticamente y luego completá el resto de los datos."
    )

    col_date, col_cat = st.columns(2)
    with col_date:
        fecha_nac = st.date_input(
            "Fecha de nacimiento *",
            value=date(2015, 6, 15),
            min_value=date(1950, 1, 1),
            max_value=date.today(),
            format="DD/MM/YYYY",
        )
    categoria_auto = assign_category(fecha_nac)
    with col_cat:
        st.markdown("**Categoría 2027 (automática)**")
        st.success(f"🏀 **{categoria_auto}**")

    with st.form("form_preinscripcion", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nombre_jugador = st.text_input("Apellido y Nombre del jugador/a *")
            dni = st.text_input("DNI (sin puntos) *")
            rama = st.radio("Rama *", ["Masculino", "Femenino"], horizontal=True)
        with col2:
            situacion = st.selectbox(
                "Situación *",
                ["Continúa del año pasado", "Nuevo ingreso"],
            )
            turno_escuela = st.selectbox(
                "Probable turno de escuela *",
                [
                    "MAÑANA",
                    "TARDE",
                    "NOCHE",
                    "MIXTO(MAÑANA-TARDE)",
                    "MIXTO(TARDE-NOCHE)",
                    "MIXTO(MAÑANA-NOCHE)",
                ],
            )
            disponibilidad = st.selectbox(
                "Preferencia horaria",
                ["Sin preferencia", "Turno tarde temprano", "Turno tarde-noche"],
            )

        st.divider()
        st.markdown("**Estado de pago de la cuota de enero ($ 15.000)**")
        col_pago, col_file = st.columns(2)
        with col_pago:
            pago_cuota = st.radio(
                "¿Ya abonaste la cuota de socio de enero? *",
                ["No / Pendiente", "Sí"],
                horizontal=True,
            )
        with col_file:
            comprobante = st.file_uploader(
                "Subir foto o PDF del comprobante (opcional)",
                type=["jpg", "jpeg", "png", "pdf"],
            )

        st.divider()
        col3, col4 = st.columns(2)
        with col3:
            tutor = st.text_input("Nombre y Apellido de madre/padre/tutor (o contacto) *")
            obra_social = st.text_input("Obra social (o 'Sin obra social')")
        with col4:
            telefono = st.text_input("Teléfono / WhatsApp de contacto *")
            obs_medicas = st.text_input("Observaciones médicas o alergias (opcional)")

        acepta = st.checkbox(
            "Confirmo que los datos son correctos y me comprometo a presentar apto físico vigente y fotocopia de DNI en la inscripción presencial."
        )

        submitted = st.form_submit_button("Enviar Preinscripción", type="primary", use_container_width=True)

        if submitted:
            if not (nombre_jugador.strip() and dni.strip() and tutor.strip() and telefono.strip()):
                st.error("Por favor completá todos los campos obligatorios marcados con *.")
            elif not acepta:
                st.warning("Marcá la casilla de confirmación antes de enviar.")
            else:
                comprobante_ref = save_receipt(comprobante, dni.strip(), categoria_auto)
                registro = {
                    "Fecha Registro": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "Apellido y Nombre": nombre_jugador.strip(),
                    "Fecha de Nacimiento": fecha_nac.strftime("%d/%m/%Y"),
                    "DNI": dni.strip(),
                    "Rama": rama,
                    "Categoría 2027": categoria_auto,
                    "Situación": situacion,
                    "Probable Turno de Escuela": turno_escuela,
                    "Pagó Cuota Enero ($ 15.000)": pago_cuota,
                    "Comprobante Pago": comprobante_ref,
                    "Tutor Responsable": tutor.strip(),
                    "Teléfono Tutor": telefono.strip(),
                    "Obra Social": obra_social.strip() or "No informada",
                    "Observaciones Médicas": obs_medicas.strip() or "Ninguna",
                    "Disponibilidad Horaria": disponibilidad,
                }
                destino = save_submission(registro)
                detalle = " (ya cargada en la Planilla Maestra)" if destino == "sheet" else ""
                st.success(
                    f"✅ ¡Preinscripción registrada para **{nombre_jugador.strip()}** "
                    f"({categoria_auto} - {rama}){detalle}! Te esperamos del 27 al 29 de enero."
                )


st.session_state.setdefault("pagina", "inicio")

if st.session_state["pagina"] == "inicio":
    render_home_page()
else:
    render_registration_page()

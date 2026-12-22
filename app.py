from datetime import date, datetime
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Preinscripción 2027 | Escuela de Básquet Pico Truncado",
    page_icon="🏀",
    layout="centered",
)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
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

COLUMNS = [
    "Fecha Registro",
    "Apellido y Nombre",
    "Fecha de Nacimiento",
    "DNI",
    "Rama",
    "Categoría 2027",
    "Situación",
    "Probable Turno de Escuela",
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


def save_to_google_sheet(row: dict) -> bool:
    """Intenta guardar el registro en la pestaña Preinscripciones de la Planilla Maestra.
    Requiere configurar `gcp_service_account` en Streamlit Cloud > Settings > Secrets.
    """
    if not (hasattr(st, "secrets") and "gcp_service_account" in st.secrets):
        return False

    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]),
        scopes=scopes,
    )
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
    if not existing_headers:
        ws.append_row(COLUMNS, value_input_option="USER_ENTERED")

    ws.append_row([row[col] for col in COLUMNS], value_input_option="USER_ENTERED")
    return True


def save_submission(row: dict) -> str:
    """Guarda en Google Sheets si está conectado; siempre resguarda en CSV local."""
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
                "Luego volvé acá para completar y enviar tu planilla."
            )
    else:
        st.warning(
            "Falta configurar el link de Mercado Pago (`MERCADO_PAGO_URL`) en `app.py` "
            "o en Streamlit Cloud (**Settings > Secrets**)."
        )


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
            registro = {
                "Fecha Registro": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "Apellido y Nombre": nombre_jugador.strip(),
                "Fecha de Nacimiento": fecha_nac.strftime("%d/%m/%Y"),
                "DNI": dni.strip(),
                "Rama": rama,
                "Categoría 2027": categoria_auto,
                "Situación": situacion,
                "Probable Turno de Escuela": turno_escuela,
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

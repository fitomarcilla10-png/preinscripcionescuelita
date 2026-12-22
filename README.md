# App 1: Preinscripción Familias 2027 — Escuela de Básquet de Pico Truncado

Formulario público en **Streamlit** que incluye:
1. **Paso 1:** Botón de pago de la cuota de socio de enero (**$ 15.000**) con enlace directo a Mercado Pago (`https://mpago.la/266GzN6`).
2. **Paso 2:** Formulario con asignación automática de categoría (`Naranjita` a `Mayores`), rama (`Masculino`/`Femenino`), probable turno de escuela, **registro de si abonó la cuota** y **carga de foto o PDF del comprobante de pago**.

## Cómo conectar con tu Planilla Maestra y Google Drive

La app ya apunta a:
- **Planilla Maestra (pestaña `Preinscripciones`):** `1a1CX9AqhZzT7l29ZKNmEogUyZEDTeoQm1k7DaTSefTs`
- **Carpeta de comprobantes (`01_Inscripciones_y_Legajos`):** `1JiO8MmKK8t8I-6J4MPUdU3p9_hKfoRCK`

Para activarlo en Streamlit Community Cloud:
1. En [Google Cloud Console](https://console.cloud.google.com/), habilitá **Google Sheets API** y **Google Drive API** en tu proyecto.
2. En **IAM y administración > Cuentas de servicio**, creá una cuenta de servicio y descargá su **clave JSON**.
3. Compartí tanto tu **Planilla Maestra** como la carpeta **`01_Inscripciones_y_Legajos`** con el correo de la cuenta de servicio (`...@...iam.gserviceaccount.com`) como **Editor**.
4. En **Streamlit Cloud > Settings > Secrets**, pegá:
   ```toml
   MERCADO_PAGO_URL = "https://mpago.la/266GzN6"
   GOOGLE_SHEET_ID = "1a1CX9AqhZzT7l29ZKNmEogUyZEDTeoQm1k7DaTSefTs"
   GOOGLE_SHEET_TAB = "Preinscripciones"
   GOOGLE_DRIVE_FOLDER_ID = "1JiO8MmKK8t8I-6J4MPUdU3p9_hKfoRCK"

   [gcp_service_account]
   type = "service_account"
   project_id = "tu-proyecto"
   private_key_id = "..."
   private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
   client_email = "...@....iam.gserviceaccount.com"
   client_id = "..."
   auth_uri = "https://accounts.google.com/o/oauth2/auth"
   token_uri = "https://oauth2.google.com/token"
   auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
   client_x509_cert_url = "..."
   ```

Mientras no configures `[gcp_service_account]`, la app guarda las respuestas en `data/preinscripciones_2027.csv` y los comprobantes en `data/comprobantes/`.

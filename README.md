# App 1: Preinscripción Familias 2027 — Escuela de Básquet de Pico Truncado

Formulario público en **Streamlit** que incluye:
1. **Paso 1:** Botón de pago de la cuota de socio de enero (**$ 15.000**) con enlace directo a Mercado Pago (`https://mpago.la/266GzN6`).
2. **Paso 2:** Formulario con asignación automática de categoría (`Naranjita` a `Mayores`), rama (`Masculino`/`Femenino`), probable turno de escuela y guardado automático en la pestaña **Preinscripciones** de tu **Planilla Maestra** en Google Sheets.

## Cómo conectar la app con tu Planilla Maestra en Google Sheets

La app ya apunta al ID de tu planilla (`1a1CX9AqhZzT7l29ZKNmEogUyZEDTeoQm1k7DaTSefTs`) y crea sola la pestaña **`Preinscripciones`** si no existe. Solo falta habilitar el permiso en Streamlit Cloud:

1. En [Google Cloud Console](https://console.cloud.google.com/), creá un proyecto gratuito y habilitá la **Google Sheets API**.
2. En **IAM y administración > Cuentas de servicio**, creá una cuenta de servicio, generá una **clave JSON** y descargala.
3. Copiá el correo de la cuenta de servicio (`...@...iam.gserviceaccount.com`) y **compartí tu Planilla Maestra** con ese correo como **Editor**.
4. En **Streamlit Community Cloud > Settings > Secrets**, pegá el contenido del JSON así:
   ```toml
   MERCADO_PAGO_URL = "https://mpago.la/266GzN6"
   GOOGLE_SHEET_ID = "1a1CX9AqhZzT7l29ZKNmEogUyZEDTeoQm1k7DaTSefTs"
   GOOGLE_SHEET_TAB = "Preinscripciones"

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

Mientras no configures `[gcp_service_account]`, la app sigue funcionando normalmente y guarda una copia local en `data/preinscripciones_2027.csv`.

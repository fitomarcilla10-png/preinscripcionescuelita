# App 1: Preinscripción Familias 2027 — Escuela de Básquet de Pico Truncado

Formulario público en **Streamlit** exclusivo para que las familias completen la preinscripción de jugadores (todas las categorías: Naranjita a Mayores, Masculino y Femenino) y abonen la cuota de socio de enero ($ 15.000) por Mercado Pago.

## Cómo subirla a GitHub y Streamlit

1. Creá un repositorio en GitHub (ej. `basquet-preinscripcion-2027`).
2. Subí `app.py`, `requirements.txt`, `README.md` y la carpeta `.streamlit/`.
3. Entrá a [share.streamlit.io](https://share.streamlit.io), tocá **New app**, seleccioná el repositorio y `app.py`, y hacé clic en **Deploy**.

## Cómo activar el botón de Mercado Pago

1. Creá un **Link de pago** en Mercado Pago por **$ 15.000** (ej. `https://mpago.la/xxxxxxx`).
2. En Streamlit Community Cloud, entrá a **Settings > Secrets** de tu app y agregá:
   ```toml
   MERCADO_PAGO_URL = "https://mpago.la/xxxxxxx"
   ```
   *(También podés pegarlo directamente en `DEFAULT_MP_URL = "..."` dentro de `app.py` antes de subirlo a GitHub).*

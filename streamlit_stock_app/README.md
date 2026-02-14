# Streamlit Stock Forecast App

Aplicación de análisis y pronóstico de acciones con Streamlit, yfinance, y statsmodels (ARIMA/SARIMAX).

## 🚀 Cómo ejecutar localmente

1.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Iniciar la App**:
    ```bash
    streamlit run app.py
    ```

---

## 🌐 Opciones para Compartir

### Opción 1: Streamlit Community Cloud (Recomendado - Gratis y Permanente)
La forma más fácil de compartir tu app con cualquier persona en internet.

1.  Crea un repositorio en **GitHub** y sube estos archivos (`app.py`, `utils/`, `requirements.txt`).
2.  Ve a [share.streamlit.io](https://share.streamlit.io/) y regístrate con tu cuenta de GitHub.
3.  Haz clic en **"New app"**.
4.  Selecciona tu repositorio, la rama (`main` o `master`) y el archivo principal (`app.py`).
5.  Haz clic en **"Deploy"**.
    - ¡Listo! Tendrás una URL pública (ej: `stock-app.streamlit.app`) para compartir con quien quieras.

### Opción 2: Compartir en Red Local (WiFi)
Si el otro usuario está conectado a la misma red WiFi que tú.

1.  Ejecuta la app (`streamlit run app.py`).
2.  En la terminal verás algo como:
    ```text
    Network URL: http://192.168.1.15:8501
    ```
3.  Comparte esa dirección IP (`http://192.168.x.x:8501`) con tu compañero.
    - *Nota*: Debes configurar tu Firewall de Windows para permitir conexiones entrantes a Python si no funciona.

### Opción 3: ngrok (Túnel Temporal)
Para compartir rápidamente sin subir a GitHub, crea un túnel temporal.

1.  Descarga e instala [ngrok](https://ngrok.com/).
2.  Con tu app corriendo en el puerto 8501, abre otra terminal y ejecuta:
    ```bash
    ngrok http 8501
    ```
3.  ngrok te dará una URL pública (ej: `https://a1b2-c3d4.ngrok.io`) que puedes compartir. Funciona mientras tengas ngrok abierto.

---

## ⚠️ Advertencia de Inversión
Esta herramienta es educativa y usa modelos estadísticos. No es asesoramiento financiero.

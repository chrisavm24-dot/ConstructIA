# ConstructIA V4 — proyecto final publicado

**Prototipo académico para consultas de construcción y renta de maquinaria**. No confirma inventarios, tarifas, disponibilidad, contratación ni seguridad del equipo. Requiere revisión humana.

## Enlaces públicos

- Aplicación Streamlit: https://constructia-v4.streamlit.app
- API Flask/Render: https://constructia-api.onrender.com/health
- Repositorio: https://github.com/chrisavm24-dot/ConstructIA
- Pruebas y evidencias: https://github.com/chrisavm24-dot/ConstructIA/actions

## Arquitectura

Usuario → Streamlit → Flask en Render → agente híbrido → respuesta.

El agente integra: chatbot de reglas del Avance 1, NLP TF-IDF + SVM del Avance 2, ResNet50 de tres clases (retroexcavadora, plataforma elevadora, minicargador) y lógica de cotización/extracción de municipio. El estado conversacional se envía en cada solicitud, sin base de datos de clientes.

## Resultados verificables al 4 de diciembre de 2026

- Streamlit y Render publicados; la API devuelve HTTP 200 y /health reporta pesos visuales presentes.
- Pruebas unitarias: **31 aprobadas**.
- Pruebas integrales públicas: **24 de 24 aprobadas** en una ejecución estable, incluida una retroexcavadora de Wikimedia correctamente clasificada con HTTP 200.
- La prueba visual pública individual comprueba funcionamiento, no mide accuracy.
- Se han observado otras fotografías mal clasificadas; el usuario debe confirmar la maquinaria.
- NLP histórico: accuracy **64.4 %**, 180 mensajes sintéticos, 15 intenciones; prueba de 45.
- ResNet50 V3.1 histórico: accuracy **85 % (17/20)**, F1 macro aprox. **83 %**; muestra pequeña.

## Cómo probarlo

1. Abrir https://constructia-v4.streamlit.app y confirmar «API Flask conectada». Render Free puede tardar al despertar.
2. Escribir «Quiero cotizar una retroexcavadora en Monterrey»: la pregunta siguiente es la fecha.
3. Continuar con fecha, duración, operador y contacto ficticio; la demostración no registra una reserva.
4. Reiniciar conversación, subir foto JPG/PNG/WEBP (hasta 8 MB), enviar y abrir «Ver interpretación técnica».
5. La predicción de imagen puede equivocarse; el asistente identifica discrepancias entre imagen y texto.

## Pruebas automáticas

- Workflow GitHub Actions: .github/workflows/validacion-integral-constructia.yml
- Unitarias: python -m unittest avance_final.test_api avance_final.test_agente avance_final.test_motor_solicitudes -v
- E2E API real: python avance_final/prueba_entrega_publica.py
- Navegador: python avance_final/prueba_streamlit_navegador.py (consultar el estado real en Actions)
- El workflow conserva JSON/Markdown y, cuando existen, capturas de navegador.

## Archivos de la aplicación

- avance_final/streamlit_app.py: interfaz y comunicación con Flask.
- avance_final/requirements.txt: dependencias del frontend.
- avance_final/api_flask.py: API HTTP.
- avance_final/agente.py: agente híbrido y conversación.
- avance_final/inferencia.py: SVM + ResNet50, carga con mmap/meta para reducir RAM.
- avance_final/modelo_remoto.py: preparación del checkpoint en Render.
- render.yaml: configuración Render y filtro para evitar compilaciones por cambios de documentación/pruebas.
- avance_final/GUIA_DESPLIEGUE.md: instrucciones y diagnóstico.

El frontend usa CONSTRUCTIA_API_URL en Streamlit Secrets. Render usa CONSTRUCTIA_DRIVE_FILE_ID y CONSTRUCTIA_MODEL_PATH. No subir credenciales a GitHub. El plan gratuito de Render tiene 512 MiB de RAM; la inferencia visual puede demorar decenas de segundos y el servicio puede suspenderse con inactividad.

## Entrega académica

Informe técnico de **15–20 páginas**, video de **5–10 minutos**, capturas, URL pública y repositorio. Distinguir métricas históricas, pruebas unitarias y casos visuales puntuales. No mostrar datos de clientes, ni prometer precios o disponibilidad comercial.

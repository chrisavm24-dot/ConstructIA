# Guía de despliegue y operación — ConstructIA V4

## Servicios ya publicados

**Estado verificado: 4 de diciembre de 2026.**

- **Interfaz Streamlit Community Cloud:** https://constructia-v4.streamlit.app
- **API Flask en Render Free:** https://constructia-api.onrender.com
- **Salud HTTP:** https://constructia-api.onrender.com/health
- **Código y pruebas:** https://github.com/chrisavm24-dot/ConstructIA

No es necesario crear una segunda app ni entrenar nuevamente el modelo. Streamlit y Flask se comunican mediante HTTPS y existen pruebas públicas de texto e imagen.

## Arquitectura

Usuario → interfaz Streamlit → API Flask → agente híbrido:
- Chatbot de reglas con sesión y captura de solicitudes.
- TF-IDF + SVM para clasificación NLP de intenciones.
- ResNet50 entrenada para tres categorías de maquinaria: retroexcavadora, plataforma elevadora, minicargador.
- Reglas para prioridad de cotización, extracción de municipio y aviso de discrepancia texto-imagen.

El prototipo **no** accede a catálogos comerciales, reservas ni precios en tiempo real.

## Configuración ya utilizada

- En Streamlit: Secrets contiene CONSTRUCTIA_API_URL con valor https://constructia-api.onrender.com (sin barra final ni /health).
- En Render: CONSTRUCTIA_DRIVE_FILE_ID identifica el archivo del checkpoint que el propietario autorizó a leer mediante enlace. CONSTRUCTIA_MODEL_PATH contiene la ruta local del .pt.
- Render utiliza Python 3.11, PyTorch CPU y Gunicorn con un worker y dos hilos.
- El plan gratuito incluye aproximadamente 512 MiB RAM. La carga de ResNet50 usa mmap/meta para minimizar copias de pesos; la memoria sigue siendo limitada.
- render.yaml utiliza buildFilter: los cambios solo en documentación y pruebas no reconstruyen innecesariamente el backend.

No escribir claves privadas, enlaces con token ni credenciales en repositorio o capturas.

## Pruebas verificadas

- **31** pruebas unitarias (Flask, agente y lógica de solicitudes).
- **24/24** comprobaciones E2E contra API pública en ejecución estable (salud, cotización, secuencia fecha/duración/operador, rechazos HTTP 400 y foto real).
- Una fotografía CC0 de retroexcavadora alojada en Wikimedia fue clasificada como retroexcavadora en la API (HTTP 200).
- Una fotografía distinta de retroexcavadora ya había sido mal clasificada en una prueba previa: esa limitación se conserva como evidencia.
- Las pruebas de navegador con Playwright se consideran aprobadas **solamente** cuando el workflow GitHub Actions lo señale explícitamente.

Ver evidencias JSON, Markdown y capturas (si se generan) en GitHub Actions:
https://github.com/chrisavm24-dot/ConstructIA/actions

Los resultados históricos de entrenamiento no son nuevas métricas de nube:
- NLP: accuracy 64.4% sobre 45 mensajes de prueba de un conjunto sintético de 180 mensajes, 15 intenciones.
- Visión V3.1: accuracy 85% (17/20) y F1 macro cercano a 83%. Muestra pequeña.

## Recomendaciones para probar la interfaz

1. Abrir https://constructia-v4.streamlit.app.
2. Confirmar «API Flask conectada» en barra lateral. Si Render estaba en reposo, probar «Reintentar conexión con la API».
3. Ingresar «Quiero cotizar una retroexcavadora en Monterrey». El agente debe guardar municipio y equipo y preguntar la fecha.
4. Contestar fecha, duración, operador y contacto ficticio. No hay reserva comercial.
5. Pulsar «Reiniciar conversación» y verificar que se vacía el historial.
6. Adjuntar una imagen JPG, PNG o WEBP de hasta 8 MB y enviar consulta; abrir «Ver interpretación técnica» para comprobar clase_visual.
7. Si clase_visual difiere del equipo mencionado, es correcto que el agente solicite revisar la discrepancia: **no** debe simular certeza.

La primera consulta puede tardar mientras se entrena/carga el modelo NLP. La inferencia visual en CPU puede tardar varias decenas de segundos.

## Guía de problemas frecuentes

| Síntoma | Diagnóstico |
|---|---|
| 404 al abrir la raíz de Render | La API no ofrece una página de inicio; abrir /health |
| «API Flask no respondió» | Servicio Render suspendido / latencia; reintentar; comprobar /health |
| vision: sin_pesos_entrenados | Revisar checkpoint, permisos de lectura y variables Render |
| Error 502 con fotografía | Revisar Render Events (OOM, reinicios, deploys), memoria y concurrencia |
| clase_visual: null | Normal si no se adjunta fotografía |
| Clasificación diferente al texto | Limitación real de ML; documentar discrepancia |
| Foto demasiado grande/corrupta | Límite 8 MB y formatos JPEG, PNG o WEBP |
| Respuestas demasiado generales | Revisar sesión, solicitud y reglas; no inventar tarifas |

## Pruebas manuales y automatizadas

- Unitarias: python -m unittest avance_final.test_api avance_final.test_agente avance_final.test_motor_solicitudes -v
- API: python avance_final/prueba_entrega_publica.py
- Web (Playwright): python avance_final/prueba_streamlit_navegador.py
- Workflow: .github/workflows/validacion-integral-constructia.yml

Cada ejecución CI puede guardar artefactos de pruebas para descargar desde GitHub.

## Entrega académica

Preparar informe de 15–20 páginas y video de 5–10 minutos. Incluir enlaces públicos, arquitectura, capturas, métricas **históricas** correctamente etiquetadas, resultados comprobados y limitaciones de privacidad, escalabilidad y exactitud. Para la grabación, usar solo datos ficticios. El prototipo no debe interpretarse como cotizador comercial ni asesor de seguridad de maquinaria.

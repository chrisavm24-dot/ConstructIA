# ConstructIA V4 - Proyecto final en desarrollo

Prototipo academico de atencion inicial para construccion y renta de maquinaria. No confirma tarifas, disponibilidad, reservas, marcas exactas ni idoneidad tecnica.

## Arquitectura

Usuario -> Streamlit -> API Flask -> agente hibrido -> respuesta Streamlit.

El agente combina el clasificador NLP SVM de avance2, el modelo visual ResNet50 (cuando existan pesos), la logica comercial de motor_solicitudes y el chatbot del Avance 1 con estado de conversacion. La respuesta identifica por separado la prediccion estadistica, las reglas aplicadas y la clase visual cuando esta disponible.

## Estado real

- Archivos web, API y agente creados. Pruebas locales en Colab: carga real ResNet50, texto Flask HTTP 200, imagen Flask HTTP 200 y texto vacío HTTP 400. Pendiente validar nube de extremo a extremo.
- NLP SVM disponible al entrenarse desde el dataset de avance2 (180 textos sinteticos); accuracy anterior 64.4%, no es una prueba nueva de V4.
- Vision ResNet50: checkpoint **entrenado y guardado en Drive** (carpeta ConstructIA - Avance 2 / V3_1); V3.1 accuracy visual 85% en 20 fotografías de prueba. Una fotografía independiente de retroexcavadora fue mal clasificada como minicargador. La API no inventa clases: responde 503 si falta el checkpoint.
- Despliegue y URL publica todavia pendientes, al igual que video y documento de 15-20 paginas.

## Pruebas

Desde la raiz del repositorio:

    python -m pip install "nltk>=3.8,<4"
    python -m unittest discover -s avance_final -p "test_*.py" -v

Las pruebas del agente sustituyen las predicciones de modelos por respuestas fijas: no validan accuracy ni precision de ResNet50 o SVM. Revisar los resultados reales en GitHub Actions.

## Flask (terminal 1)

    python -m pip install -r avance_final/requirements_api.txt
    python -m avance_final.api_flask

Salud de la API: http://127.0.0.1:5000/health

Ejemplo de texto: POST /api/interactuar con JSON que contenga texto y estado, por ejemplo {"texto":"Quiero cotizar una retroexcavadora en Monterrey","estado":{}}.

## Streamlit (terminal 2)

    python -m pip install -r avance_final/requirements_web.txt
    streamlit run avance_final/streamlit_app.py

La barra lateral permite escribir la URL http://127.0.0.1:5000. En Streamlit Community Cloud, usar la entrada avance_final/streamlit_app.py, rama main, y configurar la variable CONSTRUCTIA_API_URL en Secrets.

## Modelo visual

El checkpoint **ya fue recuperado y guardado en Drive** (V3_1). Para Flask alojado en Render, `avance_final/modelo_remoto.py` lo descarga al iniciar mediante `CONSTRUCTIA_DRIVE_FILE_ID` y `gdown`, si el propietario ha autorizado acceso de lectura. Los pesos no están incluidos en GitHub. `CONSTRUCTIA_MODEL_PATH` indica la ruta local; en Render se usa `/tmp/constructia_resnet50.pt`.

**Importante:** como el test de V3 ya fue revisado, una comparacion nueva necesita fotografias externas independientes. El sistema no debe presentar resultados antiguos como nuevas evaluaciones.

## Despliegue del backend

Blueprint listo en `render.yaml`. Guía completa: [`GUIA_DESPLIEGUE.md`](GUIA_DESPLIEGUE.md). El servicio debe crearse desde la cuenta Render del usuario; no hay URL pública verificada. La opción gratuita cuenta con 512 MB RAM y puede ser insuficiente para PyTorch/ResNet50. No contratar planes de pago sin autorización.

Opcion persistente: servicio Python Flask (por ejemplo Render), comando de instalacion:

    pip install -r avance_final/requirements_api.txt

Comando de inicio:

    gunicorn avance_final.api_flask:app --bind 0.0.0.0:$PORT

Comprobar limites de RAM de PyTorch y disponibilidad de los pesos. No se ha desplegado todavia.

Opcion para demostracion temporal: Cloudflare Quick Tunnel con Flask local activo:

    cloudflared tunnel --url http://127.0.0.1:5000

La URL trycloudflare.com es efimera: no sustituye un servicio publico persistente y deja de funcionar al detener el tunel.

## Errores y etica

Limites a entradas, archivos 8MB, reporte explicito de modelo faltante, registro de tiempo/codigo HTTP/ID sin contenido de conversaciones. El chat mantiene el estado en el cliente; no guarda imagenes ni datos en base de datos. No publicar datos reales de clientes sin autorizacion, seguridad y politica de privacidad. Siempre debe existir validacion humana de precio, ubicacion, disponibilidad y aspectos de seguridad.

## Entrega exigida

Rubrica final: web con Streamlit y Flask (25), integracion de chatbot NLP, vision y agente (25), despliegue funcional con URL publica y capturas (20), pruebas y analisis de desempeño, escalabilidad, mantenibilidad y etica (15), documentacion (15). Documentacion: 15-20 cuartillas; video demo: 5-10 minutos; URL, GitHub, arquitectura, pruebas, metricas y mejoras futuras.

Proximo hito: conectar Render a GitHub, autorizar acceso de lectura al checkpoint, desplegar Flask, configurar Streamlit Community Cloud y verificar desde Internet tanto texto como imagen. Luego capturar evidencia, terminar el documento y el video.

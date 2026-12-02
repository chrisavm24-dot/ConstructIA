# ConstructIA V4 — Guía de publicación (Flask + Streamlit)

**Estado:** código y configuración de despliegue preparados. **Todavía no existe URL pública verificada**. El usuario debe autorizar el alojamiento y revisar la configuración del modelo. Nunca se deben inventar URLs ni capturas de despliegue.

## 1. Arquitectura

```text
Usuario → Streamlit Community Cloud (interfaz)
                    ↓ HTTPS
              Render (API Flask)
                    ↓
      Agente híbrido + NLP/SVM + chatbot
                    ↓
     ResNet50 (.pt), si los pesos están accesibles
```

La API expone `GET /health` y `POST /api/interactuar`. El servidor no confirma precios, disponibilidad o reservas. El uso de fotografías requiere validar por humanos la categoría visual; en la prueba local se observó una retroexcavadora clasificada erróneamente como minicargador.

## 2. Modelo ResNet50 (necesario para la visión)

El checkpoint **ya está respaldado en Google Drive** con el nombre `constructia_resnet50.pt`, carpeta `ConstructIA - Avance 2 / V3_1` (~94 MB). No volver a entrenar.

El modelo **está privado**. Render no puede descargarlo sin una autorización explícita del propietario. Hay dos opciones:

- **Demo sencilla:** en Drive, abrir `constructia_resnet50.pt` → **Compartir** → **Acceso general** → **Cualquier persona con el enlace** → **Lector**. Esto permite descargar el archivo a quien conozca su enlace; úsese solo si se acepta publicarlo. **Nunca dar permiso de editor.**
- **Más privado:** alojarlo en un almacenamiento privado compatible con credenciales de servidor. Este ejemplo no implementa autenticación a Drive; requiere configuración adicional.

Copiar **únicamente el identificador del archivo** desde su URL `https://drive.google.com/file/d/IDENTIFICADOR/view`. En Render, configurar:

```text
CONSTRUCTIA_DRIVE_FILE_ID=IDENTIFICADOR_DEL_ARCHIVO
```

El script `avance_final/modelo_remoto.py` lo descarga mediante `gdown`, verifica tamaño y firma básica, y lo guarda en `CONSTRUCTIA_MODEL_PATH`. El script no modifica los permisos del archivo. Si el checkpoint no es accesible, Flask continúa **solo con texto** y `/health` reporta `vision: sin_pesos_entrenados`. No se presenta una etiqueta visual inventada.

## 3. Publicar Flask en Render

1. Abrir https://dashboard.render.com/ y conectar la cuenta de GitHub con acceso a `chrisavm24-dot/ConstructIA`.
2. Crear un **Blueprint** nuevo a partir del repositorio, rama **main**. Render leerá `render.yaml` de la raíz.
3. El Blueprint instala PyTorch/torchvision **CPU**, las dependencias de Flask, utiliza un único trabajador Gunicorn, y arranca la preparación del modelo antes de servir peticiones.
4. Cuando Render lo pida, ingresar `CONSTRUCTIA_DRIVE_FILE_ID` (el identificador del archivo `.pt`). No pegar enlaces con tokens, cookies ni contraseñas.
5. El Blueprint propone `plan: free` para no asumir cargos. **ADVERTENCIA:** el plan gratuito de Render tiene **512 MB de RAM**; PyTorch + ResNet50 + NLP pueden superar este límite al clasificar imágenes. Si el proceso se reinicia o termina por `Out of Memory`, hay que seleccionar recursos suficientes **solo con autorización del titular** o usar otro alojamiento con más memoria. No es correcto afirmar que la visión funciona en Render hasta probar una imagen real.
6. Abrir la URL **real** que entregue Render y añadir `/health`. Confirmar HTTP 200 y, para integración completa, `"vision":"disponible"`. Guardar captura y enlace.
7. Enviar `POST /api/interactuar` desde la interfaz y revisar los logs. Probar primero texto y luego fotografía.

Una API `/health` que responda no demuestra por sí sola que ResNet50 funcione; hay que hacer una predicción real. Las instancias gratuitas pueden suspenderse tras inactividad y tener demoras de reactivación.

**Nota de seguridad:** la API está pensada para demostración académica. No introducir datos de clientes reales ni publicar datos confidenciales; antes de producción harían falta autenticación, control de tráfico y protección de datos. La aplicación no es un cotizador real.

## 4. Publicar Streamlit Community Cloud

1. Abrir https://share.streamlit.io/ e iniciar sesión con GitHub.
2. Elegir **Create app / Deploy app** y estos valores:

   - Repositorio: `chrisavm24-dot/ConstructIA`
   - Rama: `main`
   - **Main file path:** `avance_final/streamlit_app.py`
   - Versión de Python compatible disponible en Community Cloud (p. ej. 3.11).

3. Ir a **Advanced settings → Secrets** y añadir, usando la URL auténtica publicada por Render:

```toml
CONSTRUCTIA_API_URL = "https://TU-API-REAL.onrender.com"
```

4. Deploy. Streamlit instala `avance_final/requirements.txt` automáticamente (ubicado junto al archivo de entrada); **no** se instalan los pesos ni PyTorch en el frontend.
5. Probar en la URL real de Streamlit: saludo; cotización de plataforma elevadora en Monterrey; subida de JPG de retroexcavadora; y consulta vacía. Guardar capturas e identificar la clasificación visual, incluso si es incorrecta.

La URL de la API se fija desde `Secrets` para impedir que visitantes del sitio público redirijan el backend de Streamlit a direcciones arbitrarias.

## 5. Evidencias recomendadas para el documento final

- Captura de `/health` en URL **pública real** y de las llamadas de texto e imagen.
- Captura Streamlit conectada y funcional; URL pública verificable.
- Tabla de pruebas HTTP, resultados esperados vs reales.
- Métricas visuales V3.1: accuracy **85% (17/20)**, F1 macro **83%**, con limitación por muestra de prueba pequeña y depuración manual.
- Prueba de una retroexcavadora nueva mal clasificada como `minicargador`: fallo real que debe conservarse.
- Resaltar límites: sin predicción de tarifas, sin inventario verificado, sin confirmación automática de idoneidad técnica.
- Arquitectura, GitHub, pruebas de componentes, ética y posibilidades de mejora.

## 6. Diagnóstico rápido

| Problema | Comprobación |
| --- | --- |
| `/health` dice `parcial` | Verificar permiso de lectura y `CONSTRUCTIA_DRIVE_FILE_ID` en Render; revisar logs de descarga. |
| Error `Out of Memory` al procesar imagen | Servidor insuficiente para PyTorch; necesita más memoria o motor de inferencia optimizado. |
| Streamlit no conecta | La variable `CONSTRUCTIA_API_URL` debe ser la URL HTTPS real de Render, sin `/health`. |
| `ModuleNotFoundError` en frontend | Verificar `avance_final/requirements.txt`, rama y ruta del archivo principal. |
| Clasificación errónea | No es error HTTP; el clasificador tiene limitaciones. Revisar métricas y ejemplos externos. |

**Por verificar posteriormente:** creación de servicio Render, URL pública real, acceso a pesos, inferencia visual pública, URL pública Streamlit, pruebas end-to-end en nube, documentación de 15–20 páginas y video de 5–10 minutos.

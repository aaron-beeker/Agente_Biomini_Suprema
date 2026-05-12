# BioMini Web Agent

Este proyecto es un agente local desarrollado en **Python** que actúa como puente entre los lectores de huella dactilar **Suprema BioMini** y cualquier aplicación web. Permite capturar, verificar e identificar huellas dactilares directamente desde el navegador a través de una API REST local.

## ✨ Características

- **🔌 Plug & Play**: Detección automática del lector USB.
- **🚀 API REST**: Comunicación sencilla mediante HTTP (Flask + CORS).
- **🔒 Seguridad**: Intercambio de plantillas en formato Base64 (ISO19794-2).
- **🌓 Modo Silencioso**: Endpoint `/ping` para verificar conexión sin activar la luz del lector.
- **🖥️ Standalone**: Puede ejecutarse como un archivo `.exe` independiente en Windows.

## 🛠️ Rutas Disponibles (Endpoints)

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET`  | `/ping` | Verifica si el lector está conectado (sin luz). |
| `GET`  | `/scan` | Activa el lector y captura una huella (devuelve Base64). |
| `POST` | `/verify` | Compara el dedo en el lector contra una huella guardada. |
| `POST` | `/identify` | Compara una huella contra una lista de huellas (1:N). |
| `POST` | `/match_offline` | Compara dos huellas en Base64 sin usar el hardware. |

## 🚀 Instalación y Uso

### Requisitos
- Drivers de Suprema BioMini instalados en el sistema.
- Python 3.9+ (si se ejecuta desde el código fuente).

### Ejecución (Desarrollo)
1. Clonar el repositorio.
2. Crear un entorno virtual:
   ```powershell
   python -m venv venv
   ```
3. Activar el entorno:
   ```powershell
   .\venv\Scripts\activate
   ```
4. Instalar las dependencias:
   ```powershell
   pip install -r requirements.txt
   ```
5. Ejecutar el agente:
   ```powershell
   python biomini_agent.py
   ```

### Generar Ejecutable (.exe)
Si deseas generar tu propio ejecutable:
```powershell
pyinstaller biomini_agent.spec
```

## 📦 Tecnologías
- **Python** (Lenguaje principal)
- **Flask** (Servidor web ligero)
- **Flask-CORS** (Para permitir peticiones desde dominios web)
- **PyInstaller** (Para el empaquetado a .exe)
- **Suprema SDK** (DLLs incluidas en el proyecto)

## 📄 Licencia
Este proyecto es de uso libre. Asegúrate de cumplir con los términos de uso del SDK de Suprema.

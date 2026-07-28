# Desafío Técnico: Prototipo de Gestión Integrado y Arquitectura - Grupo Piñhero

🚀 **Acceso directo al MVP en producción:** [https://desafio-pinhero-francisco-hillebrand.streamlit.app/](https://desafio-pinhero-francisco-hillebrand.streamlit.app/)

Este proyecto es un Producto Mínimo Viable (MVP) desarrollado en Python para centralizar y agilizar las operaciones del **Grupo Piñhero y U360** (gestión de lotes y financiación) y **Emana** (geolocalización y control de estado de maquinaria en tiempo real). 

🌟 **Funcionalidades Principales del MVP**
Este prototipo está diseñado para resolver dos flujos de trabajo críticos desde una interfaz única e intuitiva:

* **Gestión Comercial (U360 y Grupo Piñhero)**: Permite registrar, consultar y actualizar el estado de los lotes y sus respectivas cuotas de financiación. Los datos ingresados (ej. nuevas ventas) validan reglas de negocio en tiempo real antes de impactar en la base de datos.

* **Control de Maquinaria (Emana)**: Cuenta con un módulo de geolocalización que permite visualizar, mediante un mapa interactivo, la ubicación exacta y el estado operativo de los equipos en tiempo real. Además, cuenta con un formulario para editar el estado operativo y la ubicación de las maquinarias.

---
🏗️ **Respuestas a Decisiones de Arquitectura y Negocio:**

### 1. Accesibilidad Remota
**¿Qué tecnologías o infraestructura cloud elegiste para garantizar que el personal directivo o administrativo pueda consultar y cargar datos desde sus hogares de manera ágil y "sin vueltas"?**

Para garantizar un equilibrio perfecto entre accesibilidad inmediata y seguridad de la información corporativa, elegí desplegar el sistema en **Streamlit Community Cloud** conectado de forma continua al repositorio de **GitHub**, combinado con un diseño web adaptativo mediante CSS personalizado.

Esta infraestructura fue seleccionada contemplando la escala y la sensibilidad de los datos que maneja una empresa grande:

**a. Acceso Ágil pero Seguro:** El personal directivo y administrativo puede acceder al portal web desde cualquier dispositivo sin necesidad de instalar software de terceros ni configurar complejas VPNs, eliminando cualquier fricción técnica. Sin embargo, la plataforma está preparada para integrar capas de autenticación (como Single Sign-On o listas blancas de correos corporativos) para restringir la visibilidad estrictamente al personal autorizado.

**b. Infraestructura Preparada para Seguridad y Escalabilidad:** Si bien este MVP opera de manera autónoma para demostración, la infraestructura cloud elegida (Streamlit) cuenta de forma nativa con gestión de secretos (`Secrets management`). Esto garantiza que, en la siguiente fase donde el sistema se conecte a bases de datos productivas o al entorno SAP, las credenciales, tokens y variables de entorno corporativas se configurarán de forma segura en el servidor, sin quedar jamás expuestas en el código fuente del repositorio.

**c. Despliegue Continuo (CI/CD) y Testing:** Al estar vinculado al repositorio, el sistema permite actualizaciones ágiles. Si bien en este MVP el despliegue es directo para fines demostrativos, la arquitectura está preparada para integrarse con herramientas como GitHub Actions en un entorno productivo. Esto permitirá establecer un pipeline de CI/CD real, donde cualquier nuevo código pase primero por entornos de staging y pruebas automatizadas (unitarias y de integración) antes de ser fusionado a la rama principal y desplegado en producción, garantizando estabilidad continua.

**d. Agilidad en la Interacción:** El uso de Streamlit permite procesar las entradas (como clics en el mapa o envío de formularios) de forma dinámica, brindando un feedback visual rápido (mensajes de éxito y recarga de estado) esencial para que el usuario remoto tenga certeza de que su trabajo fue guardado.

### 2. Visión de Integración (SAP)
Como coordinador del sistema, ¿cómo plantearías la convivencia, validación previa y sincronización de este flujo de carga de datos con nuestro entorno SAP central?

Planteo la convivencia de este MVP como un sistema satélite ágil, diseñado para capturar datos desde operadores móviles o vendedores, mientras que SAP se mantiene inalterable como el ERP central y única fuente de la verdad. Al combinar una mentalidad estructurada con el enfoque en la limpieza y análisis de la información, el plan de integración consta de cuatro fases:

**a. Evolución de la Base de Datos:** Para pasar a un entorno productivo, el primer paso natural es migrar de la actual base de datos local (SQLite) a un motor relacional más robusto, seguro y escalable, como **SQL Server**. Esto permitirá manejar múltiples transacciones concurrentes, respaldos automáticos y esquemas de permisos más rígidos.

**b. Convivencia y Rol del Sistema:** Este portal no busca reemplazar a SAP, sino actuar como una interfaz amigable y rápida. Los usuarios cargan aquí las novedades diarias (estado de máquinas, nuevas cuotas) sin lidiar con la complejidad de las pantallas del ERP central, reduciendo la curva de aprendizaje y el error humano en la carga.

**c. Validación Previa (Middleware local):** Antes de que cualquier dato viaje a SAP, el código en Python (`database.py`) ya aplica reglas de negocio estrictas. Por ejemplo, fuerza la conversión de tipos de datos (asegurando que los IDs sean enteros o las coordenadas números flotantes precisos) e impide transacciones anómalas (como cargar menos cuotas de las ya pagadas). Los datos se limpian, procesan y almacenan temporalmente en nuestra base relacional con una estructura limpia.

**d. Sincronización Automatizada:** Para que este flujo hable con SAP de forma segura, propongo construir un pipeline ETL (Extract, Transform, Load) automatizado. Utilizando scripts en Python u orquestadores como n8n, se pueden capturar las novedades de nuestra base de datos en intervalos definidos (cargas batch nocturnas) o mediante eventos en tiempo real, transformarlas al formato que SAP requiera (por ejemplo, estructurando archivos OData o llamadas a la API REST de SAP Gateway) y realizar la inyección de manera controlada. Esto blinda a SAP de datos corruptos y centraliza los esfuerzos de transformación fuera del entorno crítico.

---

## 📂 Estructura del Proyecto

El sistema está construido con una arquitectura modular para facilitar su escalabilidad y mantenimiento:

*   **`app.py`**: Es el motor principal de la interfaz de usuario (Frontend). Maneja la lógica de la aplicación usando Streamlit, el enrutamiento entre módulos, la captura de formularios y la renderización de mapas interactivos.
*   **`database.py`**: Módulo de Backend encargado de la conexión con la base de datos SQLite. Gestiona todas las transacciones (consultas, actualizaciones e inserciones) asegurando la integridad de los datos.
*   **`setup_db.py`**: Script de inicialización. Al ejecutarse, crea las tablas necesarias en la base de datos (`gestion_integrada.db`) y carga un set de datos de prueba para que el sistema sea funcional desde el primer despliegue.
*   **`style.css`**: Hoja de estilos en cascada inyectada en la aplicación para personalizar la interfaz gráfica, garantizando que los elementos visuales se adapten correctamente a dispositivos móviles (diseño responsive).
*   **`requirements.txt`**: Archivo de dependencias que lista todas las librerías de Python necesarias (como `streamlit`, `pandas`, `folium`, etc.) para que el entorno funcione sin conflictos.
*   **`Dockerfile`**: Configuración para la "containerización" de la aplicación. Basado en una imagen ligera de Python 3.12, permite empaquetar el sistema y todas sus dependencias para un despliegue predecible en cualquier infraestructura.

---

## ⚙️ Cómo ejecutar el proyecto localmente (si lo desea, sino recuerdo que puede acceder a él siguiendo este link [https://desafio-pinhero-francisco-hillebrand.streamlit.app/](https://desafio-pinhero-francisco-hillebrand.streamlit.app/))

Puede levantar el entorno de desarrollo de dos maneras distintas:

### Opción A: Usando Python (Entorno Virtual recomendado)

1. Clonar el repositorio.
2. Instalar las dependencias requeridas:
   ```bash
   pip install -r requirements.txt
3. Inicializar la base de datos (solo la primera vez):
   ```bash
   python setup_db.py
4. Ejecutar la aplicación:
   ```bash
   streamlit run app.py

### Opción B: Usando Docker

1. Asegurarse de tener Docker Desktop iniciado.
2. Construir la imagen del contenedor desde la raíz del proyecto:
   ```bash
   docker build -t gestion-pinhero .
3. Ejecutar el contenedor mapeando el puerto 8501:
   ```bash
   docker run -p 8501:8501 gestion-pinhero
4. Abrir el navegador en http://localhost:8501.

import streamlit as st
import pandas as pd
import database
from datetime import datetime
import time
import folium
from streamlit_folium import st_folium

# ==========================================
# CONFIGURACIÓN GENERAL DE LA PÁGINA
# ==========================================
st.set_page_config(page_title="Gestión Integrada", page_icon="🏢", layout="wide")

# ==========================================
# CARGA DE CSS EXTERNO
# ==========================================
def cargar_css(archivo):
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning(f"No se encontró el archivo {archivo}. Asegúrate de crearlo en la raíz del proyecto.")

# Inyectamos los estilos
cargar_css("style.css")

# ==========================================
# ENCABEZADO
# ==========================================
col_logo, col_menu = st.columns([1, 4])

with col_logo:
    # URL del logo de la empresa
    url_logo = "https://media.licdn.com/dms/image/v2/C4D03AQGZux60D-Hq3A/profile-displayphoto-shrink_200_200/profile-displayphoto-shrink_200_200/0/1644852392896?e=2147483647&v=beta&t=6K0vwLEQ6GRh88ApXcCInNKxxPN6YMaTHX1nmeKINRQ" 
    st.markdown(f'<img src="{url_logo}" style="max-width: 80px; height: auto; border-radius: 4px;">', unsafe_allow_html=True)

with col_menu:
    st.markdown("<br>", unsafe_allow_html=True)
    modulo_seleccionado = st.radio(
        "Navegación:",
        ["U360 / Grupo Piñhero (Lotes)", "Emana (Operaciones Móviles)"],
        horizontal=True,
        label_visibility="collapsed"
    )

# ==========================================
# MÓDULO U360 / GRUPO PIÑHERO (Loteos)
# ==========================================
if modulo_seleccionado == "U360 / Grupo Piñhero (Lotes)":
    st.title("Gestión de Loteos y Financiación")
    st.write("Control de disponibilidad, clientes y cuotas.")
    
    # 1. Panel de Visualización de Lotes (Dataframe interactivo)
    st.subheader("Estado Actual de Lotes")
    try:
        df_lotes = database.obtener_lotes()
        
        # Estilos visuales para la tabla
        def color_estado(val):
            color = '#0553C6' if val == 'Vendido' else '#2e8b57' # Verde si está disponible
            return f'color: {color}; font-weight: bold;'
        
        st.dataframe(
            df_lotes.style.map(color_estado, subset=['estado']),
            width='stretch',
            hide_index=True
        )
        
        st.markdown("---")
        
        # 2. Formulario de Registro de Venta
        st.subheader("Registrar Nueva Venta")
        
        # Filtrar solo los lotes que están disponibles
        lotes_disponibles = df_lotes[df_lotes['estado'] == 'Disponible']['numero_lote'].tolist()
        
        if lotes_disponibles:
            with st.form("form_venta_lote", clear_on_submit=True):
                col1, col2 = st.columns(2)
                #Columnas para el formulario de venta
                with col1:
                    lote_sel = st.selectbox("Seleccionar Lote Disponible", lotes_disponibles)
                    nombre = st.text_input("Nombre del Cliente")
                    apellido = st.text_input("Apellido del Cliente")
                
                with col2:
                    dni = st.text_input("DNI")
                    metodo = st.selectbox("Método de Financiación", ["Metodo 1", "Metodo 2", "Metodo 3"])
                    cuotas = st.number_input("Cuotas Pagadas (Iniciales)", min_value=0, step=1)
                    
                fecha_venta = st.date_input("Fecha de Venta", datetime.today())
                
                btn_registrar = st.form_submit_button("Registrar Venta")
                
                if btn_registrar:
                    if nombre and apellido and dni:
                        # 1. FORZAMOS el tipo int nativo de Python que necesita SQLite para el ID del lote
                        id_lote = int(df_lotes[df_lotes['numero_lote'] == lote_sel]['id'].values[0])
                        fecha_str = fecha_venta.strftime("%Y-%m-%d")
                        
                        # Ejecutar la transacción en el backend
                        database.registrar_venta_lote(id_lote, nombre, apellido, dni, metodo, cuotas, fecha_str)
                        
                        # 2. Mostramos el mensaje de éxito
                        st.success(f"Venta del lote {lote_sel} registrada exitosamente.")
                        
                        # 3. Pausamos el sistema 1.5 segundos para que se pueda ver el cartel de éxito
                        time.sleep(1.5)
                        
                        # 4. Refrescamos la página
                        st.rerun() 
                    else:
                        st.error("Por favor, complete el Nombre, Apellido y DNI del cliente.")
        else:
            st.info("Actualmente no hay lotes disponibles para la venta.")

        st.markdown("---")
                
        # 3. Panel de Actualización de Cuotas
        st.subheader("Actualizar Cuotas")
                
        # Filtramos el dataframe para obtener solo los lotes vendidos
        df_vendidos = df_lotes[df_lotes['estado'] == 'Vendido']
                
        if not df_vendidos.empty:
                col_info, col_form = st.columns(2)
                    
                with col_info:
                        # El selectbox va fuera del form para que la pantalla se actualice al cambiar de lote
                        lote_mod_sel = st.selectbox("Seleccionar Lote Vendido", df_vendidos['numero_lote'].tolist(), key="select_cuotas")
                        
                        # Extraemos la información del lote seleccionado
                        datos_lote = df_vendidos[df_vendidos['numero_lote'] == lote_mod_sel].iloc[0]
                        cuotas_actuales = int(datos_lote['cuotas_pagadas'])
                        cliente = f"{datos_lote['nombre_cliente']} {datos_lote['apellido_cliente']}"
                        
                        # Mostramos un panel informativo
                        st.info(f"**Cliente:** {cliente}\n\n**Cuotas pagadas hasta ahora:** {cuotas_actuales}")
                    
                with col_form:
                        # Formulario específico para la actualización
                        with st.form("form_actualizar_cuotas"):
                            nuevas_cuotas = st.number_input(
                                "Nueva cantidad total de cuotas", 
                                min_value=cuotas_actuales, # Evita que pongan menos cuotas de las que ya pagó
                                step=1, 
                                value=cuotas_actuales
                            )
                            btn_actualizar = st.form_submit_button("Actualizar Cuotas")
                            
                            if btn_actualizar:
                                if nuevas_cuotas > cuotas_actuales:
                                    # 1. Aseguramos el tipo entero para la base de datos
                                    id_lote = int(datos_lote['id'])
                                    
                                    # 2. Impactamos en la base de datos
                                    database.actualizar_cuotas_lote(id_lote, nuevas_cuotas)
                                    
                                    # 3. Mensaje, pausa y reinicio para ver reflejados los cambios en la web
                                    st.success(f"Cuotas del lote {lote_mod_sel} actualizadas correctamente a {nuevas_cuotas}.")
                                    time.sleep(1.5)
                                    st.rerun()
                                elif nuevas_cuotas == cuotas_actuales:
                                    st.warning("Debe incrementar el número para registrar un nuevo pago.")
        else:
                    st.info("No hay lotes vendidos registrados para actualizar.")        
    except Exception as e:
        st.error(f"Error al conectar con la base de datos: {e}")

# ==========================================
# MÓDULO EMANA (Operaciones Móviles)
# ==========================================
elif modulo_seleccionado == "Emana (Operaciones Móviles)":
    st.title("Operaciones Móviles (Emana)")
    st.write("Control en tiempo real y geolocalización de máquinas perforadoras.")

    try:
        df_maquinas = database.obtener_maquinas()

        # ------------------------------------------
        # 1. MAPA PRINCIPAL (Visualización General de Equipos)
        # ------------------------------------------
        st.subheader("Ubicación Global de Equipos")
        
        mapa_general = folium.Map(location=[-27.36708, -55.89608], zoom_start=11)
        
        if not df_maquinas.empty:
            for _, row in df_maquinas.iterrows():
                if pd.notnull(row['latitud']) and pd.notnull(row['longitud']):
                    color = 'green' if row['estado_operativo'] == 'Activa' else 'orange' if row['estado_operativo'] == 'En Mantenimiento' else 'red'
                    
                    # Extraemos el nombre/código de la máquina
                    nombre_maq = row.get('codigo_maquina', 'Máquina')
                    
                    # Armamos el popup que se ve en el mapa con HTML
                    texto_popup = f"<b>{nombre_maq}</b><br>Estado: {row['estado_operativo']}"

                    # CREAMOS EL POPUP PERSONALIZADO
                    
                    popup_ancho = folium.Popup(texto_popup, min_width=200, max_width=300)
                    
                    folium.Marker(
                        location=[row['latitud'], row['longitud']],
                        popup=popup_ancho, 
                        tooltip="Ver detalles",
                        icon=folium.Icon(color=color, icon="info-sign")
                    ).add_to(mapa_general)

        st_folium(mapa_general, width="100%", height=400, returned_objects=[], key="mapa_grande")

        st.markdown("---")

        # ------------------------------------------
        # 2. SECCIÓN TABLA Y FORMULARIO (Con Mapa Chico)
        # ------------------------------------------
        col_tabla, col_form = st.columns([1.5, 1])

        with col_tabla:
            st.subheader("Estado Actual")
            
            def color_estado_maquina(val):
                if val == 'Activa':
                    color = '#2e8b57'
                elif val == 'En Mantenimiento':
                    color = '#ff8c00'
                else:
                    color = '#dc143c'
                return f'color: {color}; font-weight: bold;'
            
            st.dataframe(
                df_maquinas.style.map(color_estado_maquina, subset=['estado_operativo']),
                width='stretch',
                hide_index=True
            )

        with col_form:
            st.subheader("Actualizar Perforadora")
            st.caption("📍 *Hacé clic en este mapa para capturar la nueva ubicación de la máquina*")
            
            # --- LÓGICA DEL PIN TEMPORAL CUANDO SE SELECCIONA UNA NUEVA UBICACIÓN ---
            # 1. Inicializamos una variable persistente si no existe
            if "coordenadas_click" not in st.session_state:
                st.session_state.coordenadas_click = {"lat": None, "lon": None}

            # 2. Leemos el estado del mapa
            estado_mapa_chico = st.session_state.get("mapa_chico")

            # 3. Si detectamos un clic NUEVO, lo guardamos en nuestra variable persistente
            if estado_mapa_chico and estado_mapa_chico.get("last_clicked"):
                st.session_state.coordenadas_click["lat"] = estado_mapa_chico["last_clicked"]["lat"]
                st.session_state.coordenadas_click["lon"] = estado_mapa_chico["last_clicked"]["lng"]

            # 4. Asignamos las variables que usará el resto de tu código a partir de la memoria segura
            coord_clic_lat = st.session_state.coordenadas_click["lat"]
            coord_clic_lon = st.session_state.coordenadas_click["lon"]

            # Creamos el mapa chico que se ve en el formulario
            mapa_seleccion = folium.Map(location=[-27.36708, -55.89608], zoom_start=11)
            
            if not df_maquinas.empty:
                for _, row in df_maquinas.iterrows():
                    if pd.notnull(row['latitud']) and pd.notnull(row['longitud']):
                        color = 'green' if row['estado_operativo'] == 'Activa' else 'orange' if row['estado_operativo'] == 'En Mantenimiento' else 'red'
                        folium.Marker(
                            location=[row['latitud'], row['longitud']],
                            tooltip=row.get('nombre_maquina', 'Máquina'),
                            icon=folium.Icon(color=color, icon="info-sign")
                        ).add_to(mapa_seleccion)

            # Dibujamos el pin temporal violeta si detectamos el clic del usuario
            if coord_clic_lat is not None and coord_clic_lon is not None:
                folium.Marker(
                    location=[coord_clic_lat, coord_clic_lon],
                    tooltip="📍 Nueva Ubicación Seleccionada",
                    icon=folium.Icon(color="purple", icon="pushpin")
                ).add_to(mapa_seleccion)

            st_folium(mapa_seleccion, width="100%", height=250, returned_objects=["last_clicked"], key="mapa_chico")
            
            # --- SELECCIÓN DE EQUIPO EN EL FORMULARIO ---
            if not df_maquinas.empty:
                col_nombre = 'nombre_maquina' if 'nombre_maquina' in df_maquinas.columns else df_maquinas.columns[1]
                lista_maquinas = df_maquinas[col_nombre].tolist()
                
                # NOTA: Este selectbox se mantiene FUERA del st.form para que, 
                # al cambiar de equipo, la página se recargue y cargue sus coordenadas al instante.
                maquina_sel = st.selectbox("Seleccionar Equipo", lista_maquinas)
                datos_maq = df_maquinas[df_maquinas[col_nombre] == maquina_sel].iloc[0]
                
                # --- EL FORMULARIO DE EDICIÓN ---
                with st.form("form_actualizar_maquina", clear_on_submit=False):
                    opciones_estado = ["Activa", "En Mantenimiento", "Inactiva"]
                    estado_actual = datos_maq['estado_operativo']
                    indice_actual = opciones_estado.index(estado_actual) if estado_actual in opciones_estado else 0
                    
                    nuevo_estado = st.selectbox("Nuevo Estado", opciones_estado, index=indice_actual)
                    
                    col_lat, col_lon = st.columns(2)
                    with col_lat:
                        lat_actual = float(datos_maq['latitud']) if pd.notnull(datos_maq['latitud']) else -27.36708
                        # Si se hace clic en el mapa usa esa coordenada, sino usa la de la máquina
                        default_lat = coord_clic_lat if coord_clic_lat is not None else lat_actual
                        nueva_lat = st.number_input("Latitud", value=default_lat, format="%.6f")
                        
                    with col_lon:
                        lon_actual = float(datos_maq['longitud']) if pd.notnull(datos_maq['longitud']) else -55.89608
                        default_lon = coord_clic_lon if coord_clic_lon is not None else lon_actual
                        nueva_lon = st.number_input("Longitud", value=default_lon, format="%.6f")

                    btn_actualizar_maq = st.form_submit_button("Guardar Cambios")

                    if btn_actualizar_maq:
                        id_maquina = int(datos_maq['id'])
                        database.actualizar_ubicacion_maquina(id_maquina, nuevo_estado, nueva_lat, nueva_lon)
                        
                        st.success(f"Datos de {maquina_sel} actualizados correctamente.")
                        
                        # --- NUEVO: Limpiamos el pin temporal ---
                        st.session_state.coordenadas_click = {"lat": None, "lon": None}
                        
                        time.sleep(1.5)
                        st.rerun()
            else:
                st.warning("Debe cargar máquinas en la base de datos primero.")
                
    except Exception as e:
        st.error(f"Error al conectar con la tabla de máquinas: {e}")

# ==========================================
# FOOTER DE LA PÁGINA WEB
# ==========================================
st.markdown("""
    <div class="footer-container">
        <div class="footer-column">
            <h4>Dirección</h4>
            <p>📍 Coronel López 2138 Piso 2</p>
            <p>Posadas, Misiones</p>
        </div>
        <div class="footer-column">
            <h4>Horarios de Atención</h4>
            <p>🕒 Lunes a Viernes</p>
            <p>08:00 hs a 16:00 hs</p>
            <p>🕒 Sábado</p>
            <p>08:00 hs a 12:00 hs</p>
        </div>
        <div class="footer-column">
            <h4>Redes Sociales</h4>
            <div style="display: flex; justify-content: center; gap: 20px; margin-top: 15px;">
                <!-- WhatsApp SVG -->
                <a href="https://api.whatsapp.com/send?phone=5493765370973" target="_blank" style="color: #ffffff;">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51h-.57c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
                    </svg>
                </a>
                <!-- Instagram SVG -->
                <a href="https://www.instagram.com/grupo_pinhero" target="_blank" style="color: #ffffff;">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z"/>
                    </svg>
                </a>
                <!-- Facebook SVG -->
                <a href="https://www.facebook.com/Grupopinhero" target="_blank" style="color: #ffffff;">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M22.675 0h-21.35c-.732 0-1.325.593-1.325 1.325v21.351c0 .731.593 1.324 1.325 1.324h11.495v-9.294h-3.128v-3.622h3.128v-2.671c0-3.1 1.893-4.788 4.659-4.788 1.325 0 2.463.099 2.795.143v3.24l-1.918.001c-1.504 0-1.795.715-1.795 1.763v2.312h3.587l-.467 3.622h-3.12v9.293h6.116c.73 0 1.323-.593 1.323-1.325v-21.35c0-.732-.593-1.325-1.325-1.325z"/>
                    </svg>
                </a>
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)
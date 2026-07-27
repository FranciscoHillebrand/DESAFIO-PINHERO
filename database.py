# ==========================================
# EN ESTE ARCHIVO SE ENCUENTRAN TODAS LAS FUNCIONES QUE INTERACTÚAN CON LA BASE DE DATOS
# ==========================================
import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = 'gestion_integrada.db'

def get_conexion():
    """Abre y retorna una conexión a la base de datos."""
    return sqlite3.connect(DB_NAME)

# ==========================================
# MÓDULO U360 / GRUPO PIÑHERO (Lotes)
# ==========================================

def obtener_lotes():
    """Retorna todos los lotes como un DataFrame de Pandas."""
    conexion = get_conexion()
    query = "SELECT * FROM lotes"
    # pd.read_sql_query ejecuta el SELECT y transforma el resultado en DataFrame automáticamente
    df = pd.read_sql_query(query, conexion)
    conexion.close()
    return df

def registrar_venta_lote(id_lote, nombre, apellido, dni, metodo, cuotas, fecha):
    """Actualiza un lote de 'Disponible' a 'Vendido' con los datos del cliente."""
    conexion = get_conexion()
    cursor = conexion.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        UPDATE lotes 
        SET estado = 'Vendido',
            nombre_cliente = ?,
            apellido_cliente = ?,
            dni_cliente = ?,
            metodo_financiacion = ?,
            cuotas_pagadas = ?,
            fecha_venta = ?,
            ultima_actualizacion = ?
        WHERE id = ?
    ''', (nombre, apellido, dni, metodo, cuotas, fecha, now, id_lote))
    
    conexion.commit()
    conexion.close()

def actualizar_cuotas_lote(id_lote, cuotas_pagadas):
    """Actualiza únicamente la cantidad de cuotas pagadas de un lote vendido."""
    conexion = get_conexion()
    cursor = conexion.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        UPDATE lotes 
        SET cuotas_pagadas = ?,
            ultima_actualizacion = ?
        WHERE id = ?
    ''', (cuotas_pagadas, now, id_lote))
    
    conexion.commit()
    conexion.close()

# ==========================================
# MÓDULO EMANA (Operaciones Móviles)
# ==========================================

def obtener_maquinas():
    """Retorna todas las máquinas como un DataFrame de Pandas."""
    conexion = get_conexion()
    query = "SELECT * FROM maquinas_perforadoras"
    df = pd.read_sql_query(query, conexion)
    conexion.close()
    return df

def actualizar_ubicacion_maquina(id_maquina, estado_operativo, latitud, longitud):
    """Actualiza el estado y las coordenadas de una máquina."""
    conexion = get_conexion()
    cursor = conexion.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        UPDATE maquinas_perforadoras 
        SET estado_operativo = ?,
            latitud = ?,
            longitud = ?,
            ultima_actualizacion = ?
        WHERE id = ?
    ''', (estado_operativo, latitud, longitud, now, id_maquina))
    
    conexion.commit()
    conexion.close()
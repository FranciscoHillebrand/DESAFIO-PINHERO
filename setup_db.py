# ==========================================
# EN ESTE ARCHIVO SE ENCUENTRAN LAS FUNCIONES NECESARIAS PARA CREAR Y POBLAR LA BASE DE DATOS
# ==========================================

import sqlite3
from datetime import datetime

def crear_base_datos():
    conexion = sqlite3.connect('gestion_integrada.db')
    cursor = conexion.cursor()

    # 1. Tabla para U360 / Grupo Piñhero (Loteos)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS lotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_lote TEXT NOT NULL,
        estado TEXT NOT NULL, -- "Disponible" o "Vendido"
        nombre_cliente TEXT,
        apellido_cliente TEXT,
        dni_cliente TEXT,
        metodo_financiacion TEXT,
        cuotas_pagadas INTEGER DEFAULT 0,
        fecha_venta TEXT,
        ultima_actualizacion TEXT
    )
    ''')

    # 2. Tabla para Emana (Operaciones Móviles)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS maquinas_perforadoras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_maquina TEXT NOT NULL,
        estado_operativo TEXT NOT NULL,
        latitud REAL,
        longitud REAL,
        ultima_actualizacion TEXT
    )
    ''')

    cursor.execute('DELETE FROM lotes')
    cursor.execute('DELETE FROM maquinas_perforadoras')

    # Generamos la fecha y hora actual para el mock data
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # --- INSERTAR DATOS DE PRUEBA PARA LOS LOTES ---
    lotes_mock = [
        ('L-101', 'Vendido', 'Juan', 'Pérez', '30123456', 'Metodo 1', 12, '2023-05-15', now),
        ('L-102', 'Disponible', None, None, None, None, 0, None, now),
        ('L-103', 'Vendido', 'María', 'Gómez', '35987654', 'Metodo 2', 5, '2023-11-20', now),
        ('L-104', 'Disponible', None, None, None, None, 0, None, now),
        ('L-105', 'Vendido', 'Carlos', 'López', '28456789', 'Metodo 1', 24, '2022-01-10', now),
        ('L-106', 'Disponible', None, None, None, None, 0, None, now),
        ('L-107', 'Disponible', None, None, None, None, 0, None, now),
    ]
    cursor.executemany('''
    INSERT INTO lotes (numero_lote, estado, nombre_cliente, apellido_cliente, dni_cliente, metodo_financiacion, cuotas_pagadas, fecha_venta, ultima_actualizacion)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', lotes_mock)

    # Datos Máquinas (Coordenadas en Posadas, Misiones)
    maquinas_mock = [
        ('PERF-001', 'Inactiva', -27.36708, -55.89608, now),
        ('PERF-002', 'Inactiva', -27.37500, -55.90000, now),
        ('PERF-003', 'Inactiva', -27.375179, -55.884356, now)
    ]
    cursor.executemany('''
    INSERT INTO maquinas_perforadoras (codigo_maquina, estado_operativo, latitud, longitud, ultima_actualizacion)
    VALUES (?, ?, ?, ?, ?)
    ''', maquinas_mock)

    conexion.commit()
    conexion.close()
    print("Base de datos 'gestion_integrada.db' actualizada y poblada con éxito.")

if __name__ == '__main__':
    crear_base_datos()
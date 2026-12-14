# Viajes Aventura

Sistema de escritorio en consola para administrar destinos turísticos, paquetes y reservas.

## Requisitos

- Python 3.10 o superior

## Ejecución

```bash
python main.py
```

La primera ejecución crea la base de datos SQLite `viajes_aventura.db`.

## Funciones

- Registro e inicio de sesión.
- Hash de contraseña PBKDF2-SHA256 con salt aleatorio y 600.000 iteraciones.
- CRUD de destinos.
- Creación y consulta de paquetes.
- Cálculo automático de costos.
- Creación y consulta del historial de reservas.
- Validación de fechas, costos, capacidad y entradas numéricas.

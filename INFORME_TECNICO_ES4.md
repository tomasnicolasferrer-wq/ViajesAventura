# Informe Técnico – Viajes Aventura

## 1. Descripción del problema
Viajes Aventura requiere controlar destinos, combinar destinos en paquetes turísticos, gestionar reservas y proteger los datos de los clientes. El sistema actual manual produce inconsistencias, falta de disponibilidad, errores de costo y riesgos sobre credenciales.

## 2. Requerimientos funcionales
| ID | Requerimiento | Prioridad |
|---|---|---|
| RF-01 | Registrar, listar, modificar y eliminar destinos. | Alta |
| RF-02 | Crear paquetes con múltiples destinos y fechas. | Alta |
| RF-03 | Consultar disponibilidad y calcular el costo total. | Alta |
| RF-04 | Registrar usuarios y autenticar credenciales. | Alta |
| RF-05 | Crear reservas de paquetes disponibles. | Alta |
| RF-06 | Consultar el historial de reservas del usuario. | Alta |
| RF-07 | Validar entradas, IDs, fechas, costos y capacidad. | Alta |

## 3. Requerimientos no funcionales
| ID | Requerimiento | Criterio |
|---|---|---|
| RNF-01 | Seguridad | PBKDF2-SHA256, salt aleatorio y comparación segura. |
| RNF-02 | Persistencia | Base SQLite con claves primarias y foráneas. |
| RNF-03 | Mantenibilidad | Separación entre presentación, repositorios, modelos y seguridad. |
| RNF-04 | Usabilidad | Menú textual y mensajes claros de error. |
| RNF-05 | Integridad | Restricciones para costos, capacidad y fechas. |
| RNF-06 | Prueba | Pruebas unitarias de registro, autenticación y CRUD. |

## 4. Modelado UML – diagrama de casos de uso
```text
Administrador/Usuario autenticado
  ├── Registrarse
  ├── Iniciar sesión
  ├── Gestionar destinos
  ├── Crear/consultar/modificar/eliminar paquetes
  ├── Crear reserva
  └── Consultar historial
```

## 5. Diagrama de clases UML
```text
User
  - id
  - name
  - email
  - role

Destination
  - id
  - name
  - country
  - description
  - cost

Package
  - id
  - name
  - start_date
  - end_date
  - base_cost
  - capacity
  - available
  + calculateCost(): float

Reservation
  - id
  - user_id
  - package_id
  - status
  - total_cost

UserRepository --> User
DestinationRepository --> Destination
PackageRepository --> Package
ReservationRepository --> Reservation
Package "*" -- "*" Destination
User "1" -- "*" Reservation
Package "1" -- "*" Reservation
```

## 6. BPMN – flujo de reserva
```text
Cliente inicia sesión
  -> Elige paquete
  -> Sistema verifica existencia y disponibilidad
  -> Sistema verifica cupos
  -> Sistema calcula base + costos de destinos
  -> Sistema crea la reserva
  -> Sistema confirma al cliente
```

## 7. Metodología ágil
Equipo de 3 estudiantes:
- Líder de proyecto: coordinación, reuniones y seguimiento.
- Desarrollo backend/persistencia: modelos, repositorios y SQLite.
- QA/documentación: pruebas, UML, BPMN, informe y defensa.

### Product Backlog
1. Configurar estructura y persistencia.
2. Implementar registro y login seguro.
3. Implementar destinos.
4. Implementar paquetes y cálculo de costo.
5. Implementar reservas e historial.
6. Probar, documentar y preparar defensa.

### Sprint propuesto
- Sprint 1: requisitos, modelos y base de datos.
- Sprint 2: seguridad, destinos y paquetes.
- Sprint 3: reservas, pruebas y correcciones.
- Sprint 4: integración documental y defensa.

## 8. Seguridad y persistencia
Las contraseñas no se almacenan en texto plano. Se utiliza un salt aleatorio por usuario y PBKDF2-SHA256 con 600.000 iteraciones. Las credenciales se comparan con `hmac.compare_digest`. SQLite aplica claves foráneas y restricciones de integridad. Se recomienda ejecutar la aplicación con permisos mínimos y agregar una clave de secreto en producción si se incorpora una interfaz web.

## 9. Uso crítico de herramientas de IA
La IA puede apoyar en diseño, generación inicial y documentación. Cada resultado fue revisado: se validaron consultas SQL, transacciones, restricciones, manejo de errores, hash de contraseñas y pruebas. No se aceptó código sin comprender su alcance ni se almacenaron contraseñas generadas por IA.

## 10. Trazabilidad
RF-01: DestinationRepository y menú de destinos.
RF-02/03: PackageRepository y cálculo de costos.
RF-04: UserRepository y security.py.
RF-05/06: ReservationRepository.
RNF-02: database.py y SQLite.

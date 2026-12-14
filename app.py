from datetime import date

from database import initialize_database
from repositories import (
    UserRepository,
    DestinationRepository,
    PackageRepository,
    ReservationRepository,
)


class TravelAgencyApp:
    def __init__(self):
        initialize_database()
        self.users = UserRepository()
        self.destinations = DestinationRepository()
        self.packages = PackageRepository()
        self.reservations = ReservationRepository()
        self.session = None

    def _integer(self, message, minimum=1):
        while True:
            try:
                value = int(input(message))
                if value >= minimum:
                    return value
            except ValueError:
                pass
            print(f"Ingrese un número entero mayor o igual a {minimum}.")

    def _float(self, message, minimum=0):
        while True:
            try:
                value = float(input(message))
                if value >= minimum:
                    return value
            except ValueError:
                pass
            print(f"Ingrese un número válido mayor o igual a {minimum}.")

    def _date(self, message):
        while True:
            try:
                return date.fromisoformat(input(message).strip())
            except ValueError:
                print("Ingrese una fecha ISO válida (AAAA-MM-DD).")

    def register(self):
        try:
            name = input("Nombre completo: ").strip()
            email = input("Email: ").strip()
            password = input("Contraseña (mínimo 8 caracteres): ")
            if not name or "@" not in email:
                raise ValueError("Nombre y email válido son obligatorios.")
            user_id = self.users.register(name, email, password)
            print(f"Usuario registrado con ID {user_id}.")
        except ValueError as exc:
            print(exc)

    def login(self):
        user = self.users.authenticate(input("Email: "), input("Contraseña: "))
        if user:
            self.session = user
            print(f"Bienvenido/a, {user['name']} ({user['role']}).")
        else:
            print("Credenciales incorrectas.")

    def logout(self):
        self.session = None
        print("Sesión cerrada.")

    def require_login(self):
        if not self.session:
            print("Debe iniciar sesión.")
            return False
        return True

    def destinations_menu(self):
        if not self.require_login():
            return
        print("\n1. Crear  2. Listar  3. Modificar  4. Eliminar")
        option = input("Seleccione: ").strip()
        if option == "1":
            try:
                destination_id = self.destinations.create(
                    input("Nombre: "),
                    input("País: "),
                    input("Descripción: "),
                    self._float("Costo: "),
                )
                print(f"Destino creado con ID {destination_id}.")
            except ValueError as exc:
                print(exc)
        elif option == "2":
            rows = self.destinations.list_all()
            for row in rows:
                print(dict(row))
            if not rows:
                print("No hay destinos registrados.")
        elif option == "3":
            try:
                destination_id = self._integer("ID del destino: ")
                updated = self.destinations.update(
                    destination_id,
                    input("Nuevo nombre: "),
                    input("Nuevo país: "),
                    input("Nueva descripción: "),
                    self._float("Nuevo costo: "),
                )
                print("Destino actualizado." if updated else "Destino no encontrado.")
            except ValueError as exc:
                print(exc)
        elif option == "4":
            destination_id = self._integer("ID del destino: ")
            print("Destino eliminado." if self.destinations.delete(destination_id) else "Destino no encontrado.")
        else:
            print("Opción no válida.")

    def packages_menu(self):
        if not self.require_login():
            return
        print("\n1. Crear  2. Consultar  3. Calcular costo  4. Modificar  5. Eliminar")
        option = input("Seleccione: ").strip()
        if option == "1":
            try:
                for row in self.destinations.list_all():
                    print(f"{row['id']}. {row['name']} ({row['country']})")
                raw_ids = input("IDs de destinos separados por coma: ")
                destination_ids = [int(value.strip()) for value in raw_ids.split(",") if value.strip()]
                package_id = self.packages.create(
                    input("Nombre del paquete: "),
                    self._date("Fecha inicio (AAAA-MM-DD): "),
                    self._date("Fecha fin (AAAA-MM-DD): "),
                    self._float("Costo base: "),
                    self._integer("Cupos: "),
                    destination_ids,
                )
                print(f"Paquete creado con ID {package_id}.")
            except (ValueError, TypeError) as exc:
                print(exc)
        elif option == "2":
            rows = self.packages.list_all()
            for row in rows:
                print(dict(row))
            if not rows:
                print("No hay paquetes registrados.")
        elif option == "3":
            package_id = self._integer("ID del paquete: ")
            cost = self.packages.calculate_cost(package_id)
            print("Paquete no encontrado." if cost is None else f"Costo total: ${cost:.2f}")
        elif option == "4":
            try:
                package_id = self._integer("ID del paquete: ")
                available = input("Disponible (si/no): ").strip().lower() in ("si", "sí", "1", "true")
                updated = self.packages.update(
                    package_id,
                    input("Nuevo nombre: "),
                    self._date("Nueva fecha inicio (AAAA-MM-DD): "),
                    self._date("Nueva fecha fin (AAAA-MM-DD): "),
                    self._float("Nuevo costo base: "),
                    self._integer("Nueva capacidad: "),
                    available,
                )
                print("Paquete actualizado." if updated else "Paquete no encontrado.")
            except ValueError as exc:
                print(exc)
        elif option == "5":
            package_id = self._integer("ID del paquete: ")
            print("Paquete eliminado." if self.packages.delete(package_id) else "Paquete no encontrado.")
        else:
            print("Opción no válida.")

    def reservations_menu(self):
        if not self.require_login():
            return
        print("\n1. Crear reserva  2. Consultar historial")
        option = input("Seleccione: ").strip()
        if option == "1":
            try:
                reservation_id = self.reservations.create(
                    self.session["id"], self._integer("ID del paquete: ")
                )
                print(f"Reserva creada con ID {reservation_id}.")
            except ValueError as exc:
                print(exc)
        elif option == "2":
            rows = self.reservations.history(self.session["id"])
            for row in rows:
                print(dict(row))
            if not rows:
                print("No hay reservas registradas.")
        else:
            print("Opción no válida.")

    def run(self):
        while True:
            print("\n=== Viajes Aventura ===")
            print("1. Registrarse")
            print("2. Iniciar sesión")
            print("3. Gestionar destinos")
            print("4. Gestionar paquetes")
            print("5. Gestionar reservas")
            print("6. Cerrar sesión")
            print("7. Salir")
            option = input("Seleccione una opción: ").strip()
            if option == "1":
                self.register()
            elif option == "2":
                self.login()
            elif option == "3":
                self.destinations_menu()
            elif option == "4":
                self.packages_menu()
            elif option == "5":
                self.reservations_menu()
            elif option == "6":
                self.logout()
            elif option == "7":
                print("Hasta pronto.")
                return
            else:
                print("Opción no válida.")

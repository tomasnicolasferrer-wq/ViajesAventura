from datetime import date

from database import get_connection
from security import hash_password, verify_password


class UserRepository:
    def register(self, name, email, password, role="client"):
        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    "INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
                    (name.strip(), email.strip().lower(), hash_password(password), role),
                )
                return cursor.lastrowid
        except Exception as exc:
            if "UNIQUE" in str(exc):
                raise ValueError("El email ya está registrado.")
            raise

    def authenticate(self, email, password):
        with get_connection() as connection:
            row = connection.execute(
                "SELECT id,name,email,password_hash,role FROM users WHERE email=?",
                (email.strip().lower(),),
            ).fetchone()
        if row and verify_password(password, row["password_hash"]):
            return {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}
        return None


class DestinationRepository:
    def create(self, name, country, description, cost):
        if cost < 0:
            raise ValueError("El costo no puede ser negativo.")
        with get_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO destinations(name,country,description,cost) VALUES(?,?,?,?)",
                (name.strip(), country.strip(), description.strip(), cost),
            )
            return cursor.lastrowid

    def list_all(self):
        with get_connection() as connection:
            return connection.execute(
                "SELECT id,name,country,description,cost FROM destinations ORDER BY id"
            ).fetchall()

    def update(self, destination_id, name, country, description, cost):
        if cost < 0:
            raise ValueError("El costo no puede ser negativo.")
        with get_connection() as connection:
            result = connection.execute(
                "UPDATE destinations SET name=?,country=?,description=?,cost=? WHERE id=?",
                (name.strip(), country.strip(), description.strip(), cost, destination_id),
            )
            return result.rowcount > 0

    def delete(self, destination_id):
        with get_connection() as connection:
            return connection.execute(
                "DELETE FROM destinations WHERE id=?", (destination_id,)
            ).rowcount > 0


class PackageRepository:
    def create(self, name, start_date, end_date, base_cost, capacity, destination_ids):
        if end_date < start_date:
            raise ValueError("La fecha final no puede ser anterior a la inicial.")
        if base_cost < 0 or capacity < 1:
            raise ValueError("El costo y la capacidad deben ser válidos.")
        if not destination_ids:
            raise ValueError("Debe seleccionar al menos un destino.")

        with get_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO packages(name,start_date,end_date,base_cost,capacity) VALUES(?,?,?,?,?)",
                (name, start_date.isoformat(), end_date.isoformat(), base_cost, capacity),
            )
            package_id = cursor.lastrowid
            connection.executemany(
                "INSERT INTO package_destinations(package_id,destination_id) VALUES(?,?)",
                [(package_id, destination_id) for destination_id in destination_ids],
            )
            return package_id

    def list_all(self):
        with get_connection() as connection:
            return connection.execute(
                """
                SELECT p.*, GROUP_CONCAT(d.name, ' | ') AS destinations,
                       COALESCE(SUM(d.cost),0) AS destinations_cost
                FROM packages p
                LEFT JOIN package_destinations pd ON pd.package_id=p.id
                LEFT JOIN destinations d ON d.id=pd.destination_id
                GROUP BY p.id
                ORDER BY p.id
                """
            ).fetchall()

    def calculate_cost(self, package_id):
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT p.base_cost, COALESCE(SUM(d.cost),0) AS destinations_cost
                FROM packages p
                LEFT JOIN package_destinations pd ON pd.package_id=p.id
                LEFT JOIN destinations d ON d.id=pd.destination_id
                WHERE p.id=?
                GROUP BY p.id
                """,
                (package_id,),
            ).fetchone()
        return None if row is None else row["base_cost"] + row["destinations_cost"]

    def update(self, package_id, name, start_date, end_date, base_cost, capacity, available):
        if end_date < start_date:
            raise ValueError("La fecha final no puede ser anterior a la inicial.")
        if base_cost < 0 or capacity < 1:
            raise ValueError("El costo y la capacidad deben ser válidos.")
        with get_connection() as connection:
            result = connection.execute(
                """
                UPDATE packages
                SET name=?,start_date=?,end_date=?,base_cost=?,capacity=?,available=?
                WHERE id=?
                """,
                (name, start_date.isoformat(), end_date.isoformat(), base_cost, capacity, int(available), package_id),
            )
            return result.rowcount > 0

    def delete(self, package_id):
        with get_connection() as connection:
            return connection.execute(
                "DELETE FROM packages WHERE id=?", (package_id,)
            ).rowcount > 0


class ReservationRepository:
    def create(self, user_id, package_id):
        with get_connection() as connection:
            package = connection.execute(
                "SELECT base_cost,capacity,available FROM packages WHERE id=?", (package_id,)
            ).fetchone()
            if not package or not package["available"]:
                raise ValueError("El paquete no existe o no está disponible.")
            reserved = connection.execute(
                "SELECT COUNT(*) AS total FROM reservations WHERE package_id=? AND status!='cancelled'",
                (package_id,),
            ).fetchone()["total"]
            if reserved >= package["capacity"]:
                raise ValueError("El paquete alcanzó su capacidad.")
            total = package["base_cost"]
            destination_cost = connection.execute(
                """
                SELECT COALESCE(SUM(d.cost),0) AS total
                FROM package_destinations pd
                JOIN destinations d ON d.id=pd.destination_id
                WHERE pd.package_id=?
                """,
                (package_id,),
            ).fetchone()["total"]
            cursor = connection.execute(
                "INSERT INTO reservations(user_id,package_id,status,total_cost) VALUES(?,?,?,?)",
                (user_id, package_id, "confirmed", total + destination_cost),
            )
            return cursor.lastrowid

    def history(self, user_id):
        with get_connection() as connection:
            return connection.execute(
                """
                SELECT r.id,p.name,r.status,r.total_cost,r.created_at
                FROM reservations r
                JOIN packages p ON p.id=r.package_id
                WHERE r.user_id=? ORDER BY r.created_at DESC
                """,
                (user_id,),
            ).fetchall()

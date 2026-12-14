import os
import gc
import tempfile
import unittest
from unittest.mock import patch

import database
from repositories import (
    UserRepository,
    DestinationRepository,
    PackageRepository,
    ReservationRepository,
)


class ViajesAventuraTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test.db")
        patcher = patch.object(database, "DB_PATH", self.db_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        database.initialize_database()

    def tearDown(self):
        gc.collect()
        self.temp_dir.cleanup()

    def test_register_authenticate_and_reject_wrong_password(self):
        users = UserRepository()
        user_id = users.register("Ana Perez", "ana@example.com", "Segura123!")
        self.assertGreater(user_id, 0)
        self.assertIsNotNone(users.authenticate("ANA@example.com", "Segura123!"))
        self.assertIsNone(users.authenticate("ana@example.com", "incorrecta"))

    def test_destination_crud(self):
        destinations = DestinationRepository()
        destination_id = destinations.create("San Pedro", "Chile", "Desierto", 100)
        self.assertEqual(len(destinations.list_all()), 1)
        self.assertTrue(destinations.update(destination_id, "Atacama", "Chile", "Desierto", 120))
        self.assertTrue(destinations.delete(destination_id))

    def test_package_cost_and_reservation_capacity(self):
        users = UserRepository()
        user_id = users.register("Cliente Prueba", "cliente@example.com", "Segura123!")
        destinations = DestinationRepository()
        destination_id = destinations.create("Valparaiso", "Chile", "Ciudad puerto", 50)
        packages = PackageRepository()
        package_id = packages.create(
            "Costa central",
            __import__("datetime").date(2026, 1, 10),
            __import__("datetime").date(2026, 1, 12),
            200,
            1,
            [destination_id],
        )
        self.assertEqual(packages.calculate_cost(package_id), 250)
        reservations = ReservationRepository()
        self.assertGreater(reservations.create(user_id, package_id), 0)


if __name__ == "__main__":
    unittest.main()

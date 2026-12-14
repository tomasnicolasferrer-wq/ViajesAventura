from dataclasses import dataclass
from datetime import date


@dataclass
class User:
    id: int
    name: str
    email: str
    role: str = "client"


@dataclass
class Destination:
    id: int
    name: str
    country: str
    description: str
    cost: float


@dataclass
class Package:
    id: int
    name: str
    start_date: date
    end_date: date
    base_cost: float
    capacity: int
    available: bool


@dataclass
class Reservation:
    id: int
    user_id: int
    package_id: int
    status: str
    total_cost: float

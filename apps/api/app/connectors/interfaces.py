from abc import ABC, abstractmethod

from app.schemas.contracts import BoltEvent, BoltSession, CcsFuelTx, RuptelaOdometer, WhatsappMsg, VrpBatch


class BoltConnector(ABC):
    @abstractmethod
    def fetch_ride_events(self) -> list[BoltEvent]: ...

    @abstractmethod
    def fetch_sessions(self) -> list[BoltSession]: ...


class RuptelaConnector(ABC):
    @abstractmethod
    def fetch_odometer(self) -> list[RuptelaOdometer]: ...


class CcsFuelConnector(ABC):
    @abstractmethod
    def fetch_transactions(self) -> list[CcsFuelTx]: ...


class WhatsappConnector(ABC):
    @abstractmethod
    def fetch_messages(self) -> list[WhatsappMsg]: ...


class VrpPoster(ABC):
    @abstractmethod
    def post(self, batch: VrpBatch) -> dict: ...

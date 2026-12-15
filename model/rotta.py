from dataclasses import dataclass
from model.magazzino import Magazzino
import datetime

@dataclass
class Rotta:
    m1: Magazzino
    m2: Magazzino
    distanza: float = 0.0
    tipo_strada: str = "autostrada"
    durata: datetime.time = datetime.time(0, 0, 0)

    def __str__(self):
        return (f"Rotta: {self.m1.nome} - {self.m2.nome}, "
                f"distanza: {self.distanza} km, tipo strada: {self.tipo_strada}, "
                f"tempo: {self.durata}")

    def __repr__(self):
        return (f"Rotta: {self.m1.nome} - {self.m2.nome}, "
                f"distanza: {self.distanza} km, tipo strada: {self.tipo_strada}, "
                f"tempo: {self.durata}")
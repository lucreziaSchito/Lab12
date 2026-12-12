from dataclasses import dataclass
from datetime import time
from model.magazzino import Magazzino


@dataclass
class Rotta:
    id : int
    magazzino1 : Magazzino
    magazzino2 : Magazzino
    distanza : float
    tipo_strada : str
    durata : time
    anno : int


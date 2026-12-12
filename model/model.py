from operator import attrgetter

import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()
        self.dizionario_magazzini = {}  # mapping
        self.lista_magazzini = []
        self.lista_rotte = []

    def get_magazzini(self):
        if len(self.lista_magazzini) == 0:
            self.lista_magazzini = DAO.read_all_magazzini()

        for magazzino in self.lista_magazzini:
            self.dizionario_magazzini[magazzino.id] = magazzino

        return self.lista_magazzini

    def get_rotte(self):
        if len(self.lista_rotte) == 0:
            self.lista_rotte = DAO.read_all_rotte(self.dizionario_magazzini)
        return self.lista_rotte

    def calcolo_fattore_strada(self, rotta):
        if rotta.tipo_strada == "autostrada" :
            fattore_strada = 1
        elif rotta.tipo_strada == "statale":
            fattore_strada = 1.5
        elif rotta.tipo_strada == "sterrata":
            fattore_strada = 2
        return fattore_strada

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear()
        if len(self.lista_rotte) == 0:
            self.get_magazzini()
            self.get_rotte()

        for rotta in self.lista_rotte:
            if rotta.anno <= year:
                peso = float(rotta.distanza) * self.calcolo_fattore_strada(rotta)
                self.G.add_edge(rotta.magazzino1, rotta.magazzino2, weight = peso)
        return self.G

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        # dalla documentazione di networkx ~=3.5
        self.archi = self.G.edges.data("weight") # lista di tuple (u,v,weight)
        arco_minimo = min(self.archi, key=lambda x : x[2])
        arco_massimo = max(self.archi, key=lambda x : x[2])
        return arco_minimo[2], arco_massimo[2]


    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        counter_minori = 0
        counter_maggiori = 0
        for arco in self.archi: # tuple di questo tipo (u,v,weight)
            if arco[2] < soglia:
                counter_minori += 1
            elif arco[2] > soglia:
                counter_maggiori += 1
        return counter_minori, counter_maggiori


    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

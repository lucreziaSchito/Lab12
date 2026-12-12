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
    def calcolo_cammino_minimo(self, soglia):

        # METODO NETWORKX
        a = self.get_cammino_minimo_dijkstra(soglia)

        # METODO RICORSIVO
        b = self.cammino_minimo_con_ricorsione(soglia)

        return b

    def get_cammino_minimo_dijkstra(self, soglia):
        self._pesoMigliore = float("inf")
        self._soluzioneMigliore = []

        # creo un grafo filtrato per rispettare i vincoli
        G_filtrato = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                G_filtrato.add_edge(u, v, weight=data["weight"])

        for source, (distances, paths) in nx.all_pairs_dijkstra(G_filtrato, weight="weight"):
        #La funzione calcola i cammini minimi usando l'attributo "weight" degli archi partendo da ogni nodo del grafo verso tutti gli altri,
        #ad ogni giro del ciclo restituisce il nodo di partenza e una tupla formata da due dizionari relativi a quella partenza:
        #distances: associa ad ogni nodo raggiungibile il costo totale minimo per arrivarci (es. {nodo_B: 51.7, nodo_C: 103.3}).
        #paths: associa ad ogni nodo raggiungibile la lista ordinata dei nodi attraversati (es. {nodo_B: [nodo_A, nodo_B], nodo_C: [nodo_A, nodo_B, nodo_C]}).
            for target, path in paths.items():
            #scorre tutte le possibili destinazioni raggiungibili da source, estraendo la rispettiva lista di nodi
                if len(path) >= 3:  # vincolo per evitare soluzioni banali
                    if distances[target] < self._pesoMigliore:
                        self._pesoMigliore = distances[target]
                        self._soluzioneMigliore = path  #pseudo-ricorsione
        return self._soluzioneMigliore

#nx.reconstruct_path("s", "v", predecessors)


    def cammino_minimo_con_ricorsione(self, soglia):
        self._pesoMigliore = float("inf")
        self._soluzioneMigliore = []

        for nodo in self.G.nodes():
            parziale = [nodo]
            self.ricorsione(parziale, soglia)

        return self._soluzioneMigliore


    def ricorsione(self, parziale, soglia):

        peso_attuale = self.calcolaPeso(parziale)
        if peso_attuale >= self._pesoMigliore:  # OTTIMIZZAZIONE: taglio a monte senza proseguire con la ricorsione
            return

        # condizione di termine
        if len(parziale) >= 3 :
            self._pesoMigliore = peso_attuale
            self._soluzioneMigliore = parziale.copy()
            return

        for vicino in self.G.neighbors(parziale[-1]):
            if self.G[parziale[-1]][vicino]["weight"] > soglia:
                if vicino not in parziale:
                    parziale.append(vicino)
                    self.ricorsione(parziale, soglia)
                    parziale.pop()
            else:
                pass



    # funzione implementata insieme in aula
    def calcolaPeso(self, cammino):
        peso = 0

        for i in range(len(cammino) - 1):
            luogo1 = cammino[i]
            luogo2 = cammino[i + 1]
            peso += self.G[luogo1][luogo2]["weight"]

        return peso
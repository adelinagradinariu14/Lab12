import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph() # grafo NON orientato (le rotte sono bidirezionali)
        self.lista_magazzini = []
        self.dizionario_magazzini = {} # id -> oggetto Magazzino
        self.rotte = None

        # Strutture per l'esercizio 2
        self._G_filtrato = None
        self._peso_minimo = float("inf")
        self._percorso_minimo = []

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear() # senza clear(), due clic con anni diversi sommerebbero gli archi

        # 1) dizionario id -> Magazzino: dalle rotte mi arrivano solo gli id
        self.lista_magazzini = DAO.get_all_magazzini()

        for m in self.lista_magazzini:
            self.dizionario_magazzini[m.id] = m

        self.rotte = DAO.get_all_rotte(year)

        # fattore per tipo di strada
        fattori_strada = {"autostrada" : 1,
                          "statale" : 1.5,
                          "sterrata" : 2}

        for c in self.rotte:
            s1 = self.dizionario_magazzini[c["id_magazzino1"]]
            s2 = self.dizionario_magazzini[c["id_magazzino2"]]

            distanza = float(c["distanza"]) # Decimal -> float
            fattore_strada = fattori_strada[c["tipo_strada"]]
            peso = distanza * fattore_strada

            # add_edge crea da solo i nodi mancanti: quindi nel grafo ci sono solo
            # i magazzini con almeno una rotta. Il peso è un ATTRIBUTO dell'arco.
            self.G.add_edge(s1, s2, weight=peso)

        print(self.G.number_of_nodes(), self.G.number_of_edges())

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

        pesi = []
        for a, b, w in self.G.edges(data="weight"): # ogni giro: (nodo1, nodo2, peso)
            pesi.append(w)

        if len(pesi) == 0:
            return None, None # grafo vuoto: min([]) darebbe errore. Il controller controlla "min_p is None"

        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

        minori = 0
        maggiori = 0

        for a, b, w in self.G.edges(data="weight"):
            if w < soglia:
                minori += 1
            elif w > soglia:
                maggiori += 1

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    # soluzione con NetworkX
    def costruisci_grafo_filtrato(self, soglia):
        """Copia in un nuovo grafo solo gli archi con peso > soglia."""

        G_filtrato = nx.Graph()

        for a, b, w in self.G.edges(data="weight"):
            if w > soglia: # strettamente maggiore, come da testo
                G_filtrato.add_edge(a, b, weight=w) # porto dietro il peso

        return G_filtrato

    def calcola_cammino_minimo_networkx(self, soglia):
        # Grafo con solo gli archi di peso > soglia (self.G resta intatto)
        G = self.costruisci_grafo_filtrato(soglia)

        # "Il peggio possibile": qualsiasi cammino reale lo batterà
        miglior_peso = float("inf")
        miglior_percorso = []  # lista vuota = nessun cammino trovato (per ora)

        # Idea: il cammino ottimo ha sempre 2 archi, cioè la forma  u - m - v.
        # Provo ogni nodo m come "centro" del cammino.
        for m in G.nodes:

            # G.degree(m) = numero di archi che toccano m.
            # Con meno di 2 archi non posso formare u - m - v: salto al nodo dopo.
            if G.degree(m) < 2:
                continue

            # G.edges(m, data="weight") dà le terne (m, vicino, peso) degli archi di m.
            # sorted(..., key=lambda e: e[2]) le ordina per peso crescente
            # (e[2] è il terzo elemento della terna, cioè il peso).
            # [:2] tiene solo le due più leggere.
            due = sorted(G.edges(m, data="weight"), key=lambda e: e[2])[:2]

            # due[0] e due[1] sono terne (m, vicino, peso):
            # due[0][2] = peso del primo arco, due[1][2] = peso del secondo
            peso = due[0][2] + due[1][2]

            # Classica ricerca del minimo: aggiorno se trovo un cammino più leggero
            if peso < miglior_peso:
                miglior_peso = peso
                # due[i][1] è il vicino: il cammino è vicino1 - m - vicino2
                miglior_percorso = [due[0][1], m, due[1][1]]

        if not miglior_percorso:
            return [], 0 # Se non ho trovato nulla restituisco peso 0, non "inf"

        return miglior_percorso, miglior_peso


    def calcola_cammino_minimo(self, soglia):
        self._G_filtrato = self.costruisci_grafo_filtrato(soglia)
        self._peso_minimo = float("inf") # "il peggio possibile": qualsiasi cammino lo batte
        self._percorso_minimo = []

        # Il testo non fissa partenza e arrivo: provo la ricorsione da ogni nodo
        for partenza in self._G_filtrato.nodes:
            self.ricorsione([partenza], 0)

        if not self._percorso_minimo:
            return [], 0 # nessun cammino valido
        return self._percorso_minimo, self._peso_minimo

    def ricorsione(self, parziale, peso_parziale):
        if peso_parziale >= self._peso_minimo:
            return

        # soluzione valida: almeno 3 nodi (= almeno 2 archi)
        if len(parziale) >= 3:
            self._peso_minimo = peso_parziale
            self._percorso_minimo = list(parziale) # COPIA: parziale continua a cambiare

        # provo ad allungare il cammino, aggiungo ogni vicino non ancora visitato
        ultimo = parziale[-1]
        for vicino in self._G_filtrato.neighbors(ultimo):
            if vicino not in parziale:
                peso_arco = self._G_filtrato[ultimo][vicino]["weight"]
                parziale.append(vicino)
                self.ricorsione(parziale, peso_parziale + peso_arco)
                parziale.pop() # BACKTRACKING: annullo la scelta



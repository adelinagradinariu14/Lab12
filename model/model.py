import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        """Creo tutte le strutture dati che il Model userà, con valori iniziali vuoti."""

        # Il GRAFO. nx.Graph() è NON orientato: un arco A-B vale anche come B-A.
        # Va bene perché una rotta stradale si percorre nei due versi.
        # Il nome DEVE essere "G": il controller fa getattr(model, "G", None)
        # e se non lo trova (o è None) esce subito e il pulsante "non fa niente".
        self.G = nx.Graph()

        # Lista di tutti i magazzini letti dal DB.
        self.lista_magazzini = []

        # Dizionario id -> oggetto Magazzino. Serve perché le rotte contengono gli ID
        # (numeri), ma io voglio i nodi come OGGETTI per poter stampare nome e città.
        # Con un dizionario passo da id a oggetto
        self.dizionario_magazzini = {}

        # Le rotte lette dal DB (lista di dizionari). None = non ancora lette.
        self.rotte = None

        # --- Strutture per l'esercizio 2 ---
        # Il grafo filtrato (solo archi con peso > soglia). Lo creo a ogni ricerca.
        self._G_filtrato = None
        # Miglior peso trovato dalla ricorsione. float("inf") = "infinito": un numero
        # più grande di qualsiasi altro, così il primo cammino trovato lo batte sempre.
        self._peso_minimo = float("inf")
        # Miglior cammino trovato (lista di magazzini). Vuota = nessuno trovato.
        self._percorso_minimo = []

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        # Svuoto il grafo. Senza clear(), se l'utente preme "Crea Grafo" due volte con
        # anni diversi, gli archi del secondo anno si SOMMEREREBBERO a quelli del primo.
        self.G.clear()

        # Azzero anche il dizionario, per ripartire da zero a ogni costruzione.
        self.dizionario_magazzini = {}

        # Leggo tutti i magazzini dal DB (una lista di oggetti Magazzino).
        self.lista_magazzini = DAO.get_all_magazzini()

        # Costruisco il dizionario id -> oggetto: per ogni magazzino m, la chiave è
        # il suo id e il valore è l'oggetto stesso.
        for m in self.lista_magazzini:
            self.dizionario_magazzini[m.id] = m

        # Leggo le rotte con anno <= year (lista di dizionari).
        self.rotte = DAO.get_all_rotte(year)

        # Dizionario dei fattori: tipo di strada (stringa del DB) -> moltiplicatore.
        # Valori dal README: autostrada 1, statale 1.5, sterrata 2.
        fattori_strada = {"autostrada": 1,
                          "statale": 1.5,
                          "sterrata": 2}

        # Ogni rotta diventa un arco del grafo.
        for c in self.rotte:
            # Dagli ID delle due estremità recupero gli oggetti Magazzino.
            # Saranno i NODI del grafo (quindi nome e città si vedranno nelle stampe).
            s1 = self.dizionario_magazzini[c["id_magazzino1"]]
            s2 = self.dizionario_magazzini[c["id_magazzino2"]]

            # La distanza arriva dal DB come Decimal: la converto in float, altrimenti
            # Decimal * float dà TypeError. Regola: i decimal di MySQL
            # vanno convertiti subito.
            distanza = float(c["distanza"])

            # Fattore del tipo di strada. Uso [] e non .get(): se arrivasse un tipo
            # sconosciuto, .get() restituirebbe None e la moltiplicazione esploderebbe
            # con un errore poco chiaro; con [] ottengo subito un KeyError esplicito.
            fattore_strada = fattori_strada[c["tipo_strada"]]

            # PESO dell'arco = distanza * fattore, come da testo.
            peso = distanza * fattore_strada

            # add_edge(nodo1, nodo2, attributo=valore):
            #  - se s1 o s2 non sono ancora nel grafo, NetworkX li AGGIUNGE da solo:
            #    per questo non faccio add_nodes_from, e nel grafo finiscono solo i
            #    magazzini che hanno almeno una rotta (come richiesto);
            #  - weight=peso salva il peso come ATTRIBUTO dell'arco. Il nome "weight"
            #    è la convenzione che le funzioni di NetworkX (es. Dijkstra) cercano.
            # Attenzione: se la stessa coppia comparisse in due rotte, la seconda
            # SOVRASCRIVEREBBE il peso della prima (un arco per coppia). Nel nostro DB
            # non ci sono coppie ripetute, quindi gli archi sono tanti quanto le rotte.
            self.G.add_edge(s1, s2, weight=peso)

        # Stampa di controllo (si può togliere): numero di nodi e di archi.
        print(self.G.number_of_nodes(), self.G.number_of_edges())

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

        # self.G.edges(data="weight") restituisce tutti gli archi come TERNE
        # (nodo1, nodo2, peso). Nel for le "spacchetto" in tre variabili: a e b sono
        # i due nodi (qui non mi servono ma devo nominarli per arrivare al terzo
        # valore), w è il peso.
        pesi = []
        for a, b, w in self.G.edges(data="weight"):
            pesi.append(w)
        # Ora "pesi" è una lista normale di numeri.

        # Grafo vuoto (non ancora creato, oppure anno senza rotte): la lista è vuota.
        # min([]) e max([]) darebbero errore, quindi restituisco (None, None).
        # Il controller controlla proprio "if min_p is None" per sapere
        # che deve dire all'utente di creare il grafo.
        if len(pesi) == 0:
            return None, None

        # min() e max() sono funzioni di Python che restituiscono il valore più
        # piccolo e più grande di una lista. Restituisco due valori (una tupla).
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        # Due contatori, partono da zero.
        minori = 0
        maggiori = 0

        # Scorro gli archi con il loro peso (stessa terna di prima).
        for a, b, w in self.G.edges(data="weight"):
            if w < soglia:
                minori += 1  # "+= 1" significa "aumenta di uno"
            elif w > soglia:
                # Uso elif con una condizione, NON un semplice else: se il peso è
                # UGUALE alla soglia, il testo chiede "< S" e "> S", quindi quell'arco
                # non va contato in nessuno dei due. Con "else" finirebbe tra i maggiori.
                maggiori += 1

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    # soluzione con NetworkX
    def costruisci_grafo_filtrato(self, soglia):
        """Restituisce un NUOVO grafo con solo gli archi di peso > soglia."""

        # Parto da un grafo vuoto, non orientato come l'originale.
        G_filtrato = nx.Graph()

        for a, b, w in self.G.edges(data="weight"):
            # Strettamente maggiore, come chiede il testo (peso > S).
            if w > soglia:
                # Riporto il peso nell'arco copiato, altrimenti il nuovo grafo non
                # avrebbe pesi e Dijkstra/ricorsione non potrebbero usarli.
                # add_edge crea anche i nodi: restano solo i magazzini che hanno
                # ancora almeno un arco valido.
                G_filtrato.add_edge(a, b, weight=w)

        return G_filtrato
        # PERCHÉ UNA COPIA e non cancellare archi da self.G? Perché l'utente può
        # cambiare soglia e premere di nuovo: se avessi cancellato gli archi di
        # self.G, non li ritroverei più. Così self.G resta intatto.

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
        # Costruisco il grafo con solo gli archi validi e lo salvo in un attributo,
        # così la funzione ricorsiva lo può usare senza ripassarlo a ogni chiamata.
        self._G_filtrato = self.costruisci_grafo_filtrato(soglia)

        # Azzero il "miglior risultato" a ogni ricerca (può rimanere quello di prima!).
        self._peso_minimo = float("inf")
        self._percorso_minimo = []

        # Il testo NON fissa partenza e arrivo: il cammino può unire QUALSIASI coppia
        # di magazzini. Quindi provo a far partire la ricorsione da ogni nodo.
        # "[partenza]" è il cammino parziale iniziale (solo il nodo di partenza) e
        # 0 è il peso accumulato finora (nessun arco ancora percorso).
        for partenza in self._G_filtrato.nodes:
            self.ricorsione([partenza], 0)

        # Se la lista è vuota (nessuna soluzione trovata), restituisco ([], 0).
        # Restituire inf al controller sarebbe scomodo; una lista vuota è un
        # segnale chiaro, e il controller controlla "if not percorso".
        if not self._percorso_minimo:
            return [], 0
        return self._percorso_minimo, self._peso_minimo

    def ricorsione(self, parziale, peso_parziale):
        """
        STATO della ricorsione (cosa mi porto dietro a ogni chiamata):
        - parziale: la lista dei magazzini del cammino costruito finora;
        - peso_parziale: la somma dei pesi degli archi di quel cammino.
        Il miglior risultato trovato fino ad ora è tenuto nel Model
        (self._peso_minimo e self._percorso_minimo), così lo vedono tutte le chiamate.
        """

        # I pesi sono tutti positivi, quindi aggiungere archi può
        # solo AUMENTARE il peso. Se il cammino parziale già non batte il migliore
        # trovato, nessuna sua estensione lo batterà: smetto di esplorare questo ramo.
        # Uso >= (e non >): se pareggia non lo sostituisco, tengo il primo trovato.
        # Questo ragionamento vale solo con pesi positivi: con pesi negativi un arco
        # successivo potrebbe far diminuire il totale, e il pruning sarebbe sbagliato.
        if peso_parziale >= self._peso_minimo:
            return

        # SOLUZIONE VALIDA: servono almeno 2 archi, cioè almeno 3 nodi nel cammino
        # (nodi = archi + 1). Se sono arrivato qui, il pruning mi ha già garantito
        # che peso_parziale è MIGLIORE di quello salvato, quindi aggiorno senza altri if.
        if len(parziale) >= 3:
            self._peso_minimo = peso_parziale
            # list(parziale) fa una COPIA. Se salvassi "parziale" direttamente,
            # salverei un riferimento alla stessa lista che continua a cambiare con
            # append/pop, e a fine ricerca conterrebbe un cammino sbagliato.
            self._percorso_minimo = list(parziale)

        # ESPANSIONE: provo ad allungare il cammino con ogni vicino dell'ultimo nodo.
        ultimo = parziale[-1]  # [-1] = ultimo elemento della lista
        for vicino in self._G_filtrato.neighbors(ultimo):
            # "not in parziale": non ripasso da un magazzino già visitato (niente cicli;
            # un cammino semplice non ripete i nodi).
            if vicino not in parziale:
                # Peso dell'arco ultimo-vicino. G[a][b] è il dizionario degli attributi
                # dell'arco a-b; ["weight"] ne estrae il peso.
                peso_arco = self._G_filtrato[ultimo][vicino]["weight"]

                parziale.append(vicino)  # 1) SCELGO
                self.ricorsione(parziale, peso_parziale + peso_arco)  # 2) ESPLORO
                parziale.pop()  # 3) ANNULLO
                # BACKTRACKING: "parziale" è la STESSA lista condivisa da tutte le
                # chiamate. Dopo aver esplorato quel vicino devo toglierlo, altrimenti
                # il vicino successivo partirebbe da un cammino sbagliato.



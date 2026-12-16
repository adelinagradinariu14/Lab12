# Una dataclass è una classe pensata per contenere dati. Python scrive
# i metodi noiosi (costruttore, confronto, rappresentazione testuale).
from dataclasses import dataclass

# @dataclass è un "decoratore": prende la classe scritta sotto e le aggiunge
# automaticamente __init__ (costruttore), __repr__ (come si stampa per debug)
# e __eq__ (confronto "==" tra due Magazzino, campo per campo).
@dataclass
class Magazzino:
    # Questi sono i CAMPI. Hanno gli stessi identici nomi delle colonne della
    # tabella `magazzino` del database: è fondamentale, perché nel DAO creo
    # l'oggetto con Magazzino(**row) e i nomi devono combaciare.
    id: int
    nome: str
    citta: str
    superficie: int
    capienza: int
    attivo: int

    def __str__(self):
        # __str__ decide cosa viene mostrato. Nell'interfaccia vedrò ad esempio
        # "[3] Magazzino Gamma (Sassoalto)".
        return f"[{self.id}] {self.nome} ({self.citta})"

    def __hash__(self):
        return hash(self.id)
    # Gli oggetti usati come NODI di un grafo NetworkX (o come chiavi di un
    # dizionario) devono essere "hashable", cioè avere un numero (hash) che li
    # identifica. NetworkX salva i nodi in dizionari, quindi serve.
    #
    # Perché lo scrivo a mano? Perché @dataclass, quando genera __eq__, imposta
    # in automatico __hash__ = None (oggetto NON hashable) se non ne trova uno
    # scritto da me. Scrivendolo io, la dataclass lo lascia com'è.
    #
    # Calcolo l'hash solo dall'id: l'id è univoco, quindi basta.
    # Regola da ricordare: due oggetti uguali (__eq__) devono avere lo stesso
    # hash. Un dizionario usa l'hash per scegliere il "cassetto" e poi usa
    # == (__eq__) per distinguere oggetti diversi finiti nello stesso cassetto.
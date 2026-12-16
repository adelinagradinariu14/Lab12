from dataclasses import dataclass

@dataclass
class Magazzino:
    # @dataclass genera da sola __init__, __repr__ e __eq__ a partire dai campi.
    # I nomi dei campi sono identici alle colonne della tabella `magazzino`:
    # per questo nel DAO posso scrivere Magazzino(**row).
    id: int
    nome: str
    citta: str
    superficie: int
    capienza: int
    attivo: int

    def __str__(self):
        # come viene stampato il nodo (nell'interfaccia: "[3] Magazzino Gamma (Sassoalto)")
        return f"[{self.id}] {self.nome} ({self.citta})"

    def __hash__(self):
        # Gli oggetti usati come nodi di un grafo (o chiavi di un dizionario) devono essere
        # "hashable". Hashare solo l'id basta perchè l'id è univoco.
        return hash(self.id)
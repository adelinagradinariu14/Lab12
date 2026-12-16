from database.DB_connect import DBConnect
from model.magazzino import Magazzino
# Mi serve la classe Magazzino per trasformare le righe del DB in oggetti.

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    """
        DAO = Data Access Object. Contiene SOLO le query al database:
        nessuna logica del problema (pesi, grafi, soglie...), quella sta nel Model.
    """

    # @staticmethod: il metodo non usa "self" (non serve un oggetto DAO).
    # Si chiama direttamente sulla classe: DAO.get_all_magazzini()
    @staticmethod
    def get_all_magazzini():
        # Chiedo una connessione al database. Se MySQL non è acceso restituisce
        # None, e la riga dopo darebbe "NoneType has no attribute cursor":
        # quell'errore significa "problema di connessione"
        conn = DBConnect.get_connection()

        # Il cursore è l'oggetto che esegue le query e scorre i risultati.
        # dictionary=True: ogni riga arriva come dizionario {colonna: valore},
        # per esempio {"id": 1, "nome": "Alfa", "citta": "Torino", ...}.
        cursore = conn.cursor(dictionary=True)

        # Questa query non ha parametri: prende tutte le colonne di tutti i magazzini.
        # (Non serve "anno": i magazzini esistono a prescindere dall'anno, sono le
        # ROTTE ad avere l'anno)
        query = """SELECT * FROM magazzino"""
        cursore.execute(query)

        lista_magazzini = []
        # Il cursore si può scorrere con un for: ogni giro è una riga (un dizionario).
        for row in cursore:
            # "**row" SPACCHETTA il dizionario in argomenti con nome:
            # Magazzino(**{"id": 1, "nome": "Alfa"}) equivale a Magazzino(id=1, nome="Alfa").
            # Funziona perché le chiavi sono uguali ai campi della dataclass.
            m = Magazzino(**row)
            lista_magazzini.append(m)

        # Chiudo cursore e connessione: con un pool di connessioni, close() non
        # distrugge la connessione ma la restituisce al pool per riutilizzarla.
        cursore.close()
        conn.close()

        return lista_magazzini

    @staticmethod
    def get_all_rotte(anno):
        conn = DBConnect.get_connection()
        cursore = conn.cursor(dictionary=True)

        # Seleziono SOLO le colonne che servono:
        #  - id_magazzino1 e id_magazzino2: i due estremi della rotta (diventano nodi);
        #  - distanza e tipo_strada: servono per calcolare il peso (distanza * fattore).
        # WHERE anno <= %s: tengo le rotte realizzate fino all'anno scelto (compreso).
        # %s è un SEGNAPOSTO: il valore vero lo passa execute()
        query = """SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada
                           FROM rotta
                           WHERE anno <= %s"""

        # I parametri vanno SEMPRE in una tupla (anno,)
        cursore.execute(query, (anno,))

        lista_rotte = []
        for row in cursore:
            # Qui non creo una classe: ogni rotta resta un dizionario con le chiavi
            # "id_magazzino1", "id_magazzino2", "distanza", "tipo_strada".
            lista_rotte.append(row)

        cursore.close()
        conn.close()

        return lista_rotte

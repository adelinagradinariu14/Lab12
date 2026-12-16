from database.DB_connect import DBConnect
from model.magazzino import Magazzino

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO

    @staticmethod
    def get_all_magazzini():
        # Prendo una connessione (può restituire None se il DB non risponde)
        conn = DBConnect.get_connection()
        cursore = conn.cursor(dictionary=True) # dictionary=True: ogni riga è un dizionario {colonna: valore}
        query = """SELECT * FROM magazzino"""
        cursore.execute(query)

        lista_magazzini = []
        for row in cursore:
            # row ha le chiavi id, nome, citta, ... uguali ai campi della dataclass
            m = Magazzino(**row)
            lista_magazzini.append(m)

        cursore.close()
        conn.close()

        return lista_magazzini

    @staticmethod
    def get_all_rotte(anno):
        conn = DBConnect.get_connection()
        cursore = conn.cursor(dictionary=True)

        # Servono distanza e tipo_strada perché il peso è distanza * fattore_strada.
        query = """ SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada
                    FROM rotta
                    WHERE anno <= %s"""

        cursore.execute(query, (anno,))

        lista_rotte = []
        for row in cursore:
            lista_rotte.append(row)

        cursore.close()
        conn.close()
        return lista_rotte

# test_dao.py: provo il DAO senza avviare l'interfaccia.
from database.dao import DAO

magazzini = DAO.get_all_magazzini()
print(len(magazzini))      # per questo DB devono essere 50
print(magazzini[0])        # stampa il primo magazzino usando il mio __str__

rotte = DAO.get_all_rotte(2024)
print(len(rotte))
print(rotte[0])

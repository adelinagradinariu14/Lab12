from database.dao import DAO

magazzini = DAO.get_all_magazzini()
print(len(magazzini))
print(magazzini[0])

rotte = DAO.get_all_rotte(2024)
print(len(rotte))
print(rotte[0])

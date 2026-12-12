from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO

    @staticmethod
    def read_all_magazzini():
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """SELECT id, nome, citta FROM magazzino"""
        cursor.execute(query)

        result = []
        for row in cursor:
            m = Magazzino(row["id"], row["nome"], row["citta"])
            result.append(m)
        return result

    @staticmethod
    def read_all_rotte(dizionario_magazzini):
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """SELECT * FROM rotta"""
        cursor.execute(query)

        result = []
        for row in cursor:
            magazzino1 = dizionario_magazzini[row["id_magazzino1"]]
            magazzino2 = dizionario_magazzini[row["id_magazzino2"]]
            r = Rotta(row["id"], magazzino1, magazzino2, row["distanza"], row["tipo_strada"], row["durata"], row["anno"])
            result.append(r)
        return result
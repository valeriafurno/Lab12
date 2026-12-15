from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_all_magazzini(year):
        """ Restituisce tutti i magazzini collegati da almeno una rotta fino all’anno selezionato. """
        cnx = DBConnect.get_connection()
        magazzini = {}

        cursor = cnx.cursor(dictionary=True)
        query= """ SELECT DISTINCT m.id, m.nome, m.citta, m.superficie, m.capienza, m.attivo
            FROM magazzino m, rotta r
            WHERE r.anno <= %s AND (m.id = r.id_magazzino1 or m.id = r.id_magazzino2)
            ORDER BY m.nome """
        cursor.execute(query, (year,))

        for riga in cursor:
            if magazzini.get(riga['id']) is None:
                magazzini[riga["id"]] = Magazzino(**riga)

        cursor.close()
        cnx.close()
        return magazzini

    @staticmethod
    def get_rotte(magazzini, year):
        """
        Restituisce tutte le rotte tra magazzini fino all'anno specificato."""
        cnx = DBConnect.get_connection()
        rotte = {}

        cursor = cnx.cursor(dictionary=True)
        query = """
                    SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada, durata
                    FROM rotta
                    WHERE anno <= %s
                    """
        cursor.execute(query, (year,))

        for riga in cursor:
            m1 = magazzini.get(riga["id_magazzino1"])
            m2 = magazzini.get(riga["id_magazzino2"])

            if m1 is not None and m2 is not None and (m1, m2) not in rotte:
                rotte[m1, m2] = Rotta(m1, m2, riga["distanza"], riga["tipo_strada"], riga["durata"])

        cursor.close()
        cnx.close()
        return rotte

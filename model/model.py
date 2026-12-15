import networkx as nx
from database.dao import DAO

# Mappatura tipo_strada -> fattore
FATTORE_STRADA = {
    'autostrada': 1.0,
    'statale': 1.5,
    'sterrata': 2.0 }

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.magazzini = None  # dizionario con tutti i magazzini(nodi) che rispettano `anno` <= year
        self.rotte = None  # dizionario con tutte le rotte
        self.G = nx.Graph()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        # prendo i magazzini coinvolti fino all'anno specificato
        self.magazzini = DAO.get_all_magazzini(year)

        # prendo le rotte fino all'anno specificato
        self.rotte = DAO.get_rotte(self.magazzini, year)

        # pulisco il grafo e lo ricreo
        self.G.clear()

        # aggiungo i nodi (oggetti Magazzino)
        self.G.add_nodes_from(self.magazzini.values())
        # Aggiungo gli archi pesati
        for r in self.rotte.values():
            m1, m2 = r.m1, r.m2
            peso = self._calcola_peso(r)
            if peso is not None:
                self.G.add_edge(m1, m2, weight=peso)

    def _calcola_peso(self, rotta):
        """
        Calcola il peso di un arco: distanza * fattore_strada.
        Se i dati non sono validi, ritorna None.
        :param rotta: arco del grafo
        :return: peso dell'arco
        """
        try:
            distanza = float(getattr(rotta, 'distanza'))
        except Exception:
            return None  # segnala che l'arco non deve essere inserito

        tipo_strada = getattr(rotta, 'tipo_strada', None)
        if tipo_strada not in FATTORE_STRADA:
            return None  # tipo_strada non valido

        fattore = FATTORE_STRADA[tipo_strada]
        return distanza * fattore

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        if self.G.number_of_edges() == 0:
            return None, None

        pesi = []
        for u, v, data in self.G.edges(data=True):
            pesi.append(data['weight'])

        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = sum(1 for _, _, d in self.G.edges(data=True) if d['weight'] < soglia)
        maggiori = sum(1 for _, _, d in self.G.edges(data=True) if d['weight'] > soglia)
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def shortest_path_dijkstra(self, soglia):
        """
        Restituisce la lista di archi del cammino minimo (somma dei pesi minima) il cui percorso è fatto solo da archi
        con peso > soglia (usa funzioni di NetworkX (Dijkstra)). Se non esiste alcun percorso valido restituisce [].
        :param soglia: il cammino minimo individuato deve essere fatto da archi il cui peso deve essere > soglia
        :return: il cammino minimo come lista di archi [(u,v,attr), ...] oppure []
        """
        # sottografo con soli archi validi
        edges_ok = [(u, v) for u, v, attr in self.G.edges(data=True) if attr.get('weight', 0.0) > soglia]
        if not edges_ok:
            return []

        H = self.G.edge_subgraph(edges_ok).copy()
        nodes = list(H.nodes)
        if len(nodes) < 2:
            return []

        best_cost = float('inf')
        best_edges = []

        for src in nodes:
            lengths, paths = nx.single_source_dijkstra(H, src, weight='weight')
            for dst, cost in lengths.items():
                if src.id >= dst.id or cost >= best_cost:
                    continue
                path_nodes = paths.get(dst)
                if not path_nodes or len(path_nodes) < 3:
                    continue
                # converti nodi -> archi con attributi
                edges_list = []
                for u, v in zip(path_nodes, path_nodes[1:]):
                    attr = H.get_edge_data(u, v) or self.G.get_edge_data(u, v)
                    edges_list.append((u, v, attr))
                best_cost = cost
                best_edges = edges_list

        return best_edges

    def shortest_path_recursive(self, soglia):
        """
        Restituisce la lista di archi del cammino minimo (somma dei pesi minima) il cui percorso è fatto solo da archi
        con peso > soglia (usa la ricorsione). Se non esiste alcun percorso valido restituisce [].
        :param soglia: il cammino minimo individuato deve essere fatto da archi il cui peso deve essere > soglia
        :return: il cammino minimo come lista di archi [(u,v,attr), ...] oppure []
        """
        # stato per la ricerca
        self.sol_best_edges = []  # lista di archi (u,v,attr) della migliore soluzione trovata
        self.best_cost = float('inf')  # costo minimo trovato

        # avvia ricerca da ogni nodo
        for n in self._get_nodes():
            partial = [n]
            partial_edges = []
            self._ricorsione(partial, partial_edges, soglia)

        return self.sol_best_edges

    def _ricorsione(self, partial_nodes, partial_edges, soglia):
        """
        Ricorsione che esplora percorsi semplici composti da archi con peso > soglia.
        :param partial_nodes: lista di nodi già considerati nel cammino
        :param partial_edges: lista di archi già considerati nel cammino
        :param soglia: la soglia oltre la quale deve essere il peso di ogni arco
        """
        # valuta SEMPRE il cammino corrente
        if partial_edges:
            cost = self._compute_weight_path(partial_edges)

            # pruning
            if cost >= self.best_cost:
                return

            # cammino valido come Dijkstra
            if len(partial_edges) >= 2:
                self.best_cost = cost
                self.sol_best_edges = partial_edges[:]

        n_last = partial_nodes[-1]
        neighs = self._get_admissible_neighbs(n_last, partial_nodes, soglia)

        for v in neighs:
            edge_attr = self.G.get_edge_data(n_last, v)
            partial_nodes.append(v)
            partial_edges.append((n_last, v, edge_attr))
            self._ricorsione(partial_nodes, partial_edges, soglia)
            partial_nodes.pop()
            partial_edges.pop()

    def _get_admissible_neighbs(self, node, partial_nodes, soglia):
        """
        Restituisce i vicini ammissibili:
        - non ancora visitati (evita cicli)
        - l'arco (node, v) esiste e ha 'weight' > soglia
        :param node: il nodo da considerare
        :param partial_nodes: lista di nodi già considerati nel cammino
        :param soglia: la soglia oltre la quale deve essere il peso di ogni arco
        :return: lista di vicini ammissibili
        """
        neighs = []
        for v in self.G.neighbors(node):
            if v in partial_nodes:
                continue
            attr = self.G.get_edge_data(node, v)
            if not attr:
                continue
            w = attr.get('weight', None)
            if w is None:
                continue
            # ora consideriamo solo archi con peso maggiore di soglia
            if w > soglia:
                neighs.append(v)
        return neighs

    def _compute_weight_path(self, edges):
        """
        Somma i pesi della lista 'edges' (elementi: (u,v,attr)).
        :param edges: lista di archi
        :return: la somma dei pesi di ogni arco
        """
        total = 0.0
        for _, _, attr in edges:
            if attr:
                total += float(attr.get('weight', 0.0))
        return total

    def _get_nodes(self):
        return self.G.nodes()

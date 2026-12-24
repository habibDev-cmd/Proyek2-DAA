import csv, heapq, sys, time, tracemalloc
from collections import deque



def baca_data():                # buat ngebaca 3 file csv barang, node, dan jalan
    node, graf = {}, {}
    for r in csv.DictReader(open("dataset/disaster_routing_nodes_L5_5000.csv")):
        n = int(r["node_id"])
        node[n] = (float(r["x"]), float(r["y"]))
        graf[n] =[]
    for r in csv.DictReader(open("dataset/disaster_routing_edges_L5_50000.csv")):
        graf[int(r["u"])].append((int(r["v"]), int(r["cost"])))
    barang = [(int(r["weight_kg"]), int(r["urgency_value"]))
              for r in csv.DictReader(open("dataset/disaster_allocation_items_S5_2000.csv"))]
    return node, graf, barang



def ambil_subgraf(node, graf, n):
    urut = []                         # titik yang dipilih
    sudah = {0}                      # titik yang sudah dikunjungi
    antre = deque([0])              # antrean dimulai lagi dari titik 0

    while antre and len(urut) < n:
        u = antre.popleft()
        urut.append(u)
        for v, _ in graf[u]:
            if v not in sudah:
                sudah.add(v)
                antre.append(v)

    pilih = set(urut)
    sub = {}                        # map simpul pada subgraf
    for u in urut:
        sub[u] = [(v, c) for v, c in graf[u] if v in pilih]

    def jauh(u):
        return (node[u][0] - node[0][0]) ** 2 + (node[u][1] - node[0][1]) ** 2

    tujuan = max(urut, key=jauh)    # titik yang paling jauh dari titik 0
    return sub, tujuan

def dijkstra(graf, asal, tujuan, wilayah):
    jarak = {asal: 0}             # biaya termurah yang sudah diketahui
    antrean = [(0, asal)]        # antrean prioritas (biaya, titik)

    while antrean:
        d, u = heapq.heappop(antrean)
        if u == tujuan:
            return d
        if d > jarak[u]:
            continue
        for v, c in graf[u]:
            if v in wilayah and d + c < jarak.get(v, float("inf")):
                jarak[v] = d + c
                heapq.heappush(antrean, (d + c, v))

                return float("inf")  # jika tidak ada jalur dari asal ke tujuan
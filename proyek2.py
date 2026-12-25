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

    while antre and len(urut) < n:      # untuk mengambil subgraf dari graf yang ada, dengan jumlah titik sebanyak n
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

def dijkstra(graf, asal, tujuan, wilayah):                  # inti dari segala prosesnya = mencari biaya termurah dari titik 0 ke titik tujuan, lewat jalan-jalan yang ada di data
    jarak = {asal: 0}             # biaya termurah yang sudah diketahui
    antrean = [(0, asal)]        # antrean (biaya, titik)

    while antrean:
        d, u = heapq.heappop(antrean)           # ambil titik dengan biaya termurah
        if u == tujuan:                         # jika sudah sampai tujuan, kembalikan biaya termurah
            return d                            
        if d > jarak[u]:                        
            continue
        for v, c in graf[u]:                    
            if v in wilayah and d + c < jarak.get(v, float("inf")):
                jarak[v] = d + c
                heapq.heappush(antrean, (d + c, v))

                return float("inf")  # jika tidak ada jalur dari asal ke tujuan

def knapsack_dp(barang, W):         # fungsi untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W menggunakan algoritma knapsack dinamis
    N = len(barang)                                         # jumlah barang
    dp = [[0] * (W + 1) for _ in range(N +1)]                # tabel dynamic programming

    for i in range(1, N + 1):                   # fungsi knapsack dinamis untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W
        berat, nilai = barang[i -1]
        for w in range(W +1):                   # membuat kondisi untuk setiap barang dan kapasitas yang tersedia
            dp[i][w] = dp[i - 1][w]
            if berat <= w:                      # jika berat barang lebih kecil atau sama dengan kapasitas, maka nilai maksimum bisa didapatkan dengan memilih barang tersebut atau tidak memilihnya
                dp[i][w] = max(dp[i][w], dp[i - 1][w - berat] + nilai)

    return dp[N][W]

def knapsack_bt(barang, W, batas_detik=10):         # inti dari fungsi knapsack backtracking untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W menggunakan algoritma knapsack backtracking
    terbaik = 0                     # nilai maksimum yang ditemukan sejauh ini
    selesai = True                  # menandakan apakah pencarian selesai atau tidak
    hitung = 0                      # jumlah node yang sudah dihitung
    akhir = time.perf_counter() + batas_detik           # batas waktu pencarian

    def coba(i, berat, nilai):                  # inti dari fungsi coba untuk menghitung nilai maksimum yang bisa didapatkan dengan kapasitas W menggunakan algoritma knapsack backtracking
        nonlocal terbaik, selesai, hitung           # nonlocal digunakan untuk mengakses variabel di luar fungsi coba
        hitung += 1
        if hitung % 1000 == 0 and time.perf_counter() > akhir:          # kondisi dimana jika jumlah node yang sudah dihitung lebih dari 1000 dan waktu pencarian sudah melebihi batas waktu, maka pencarian dihentikan
            selesai = False
        if not selesai:
            return

        if  i == len(barang):                   # kondisi dimana jika semua barang sudah dicoba, maka nilai maksimum yang ditemukan sejauh ini akan dibandingkan dengan nilai maksimum yang ditemukan sebelumnya
            terbaik = max(terbaik, nilai)
            return

        b, v = barang[i]
        if berat + b <= W:
            coba(i + 1, berat + b, nilai  + v)                  # proses untuk mencoba barang berikutnya dengan menambahkan berat dan nilai barang yang sedang dicoba
        coba(i + 1, berat, nilai)

    coba(0, 0, 0)
    return terbaik, selesai                                     # mengembalikan nilai maksimum yang ditemukan sejauh ini dan apakah pencarian selesai atau tidak   



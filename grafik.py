"""Grafik hasil uji (garis penuh) vs teori (putus-putus). Angka dari hasil.txt."""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(1, 3, figsize=(10, 3.4))

def gambar(a, x, y, teori, judul, label_teori, xlabel):
    k = y[-1] / teori[-1]
    a.plot(x, y, "o-", label="hasil uji")
    a.plot(x, [k * t for t in teori], "k--", label=label_teori)
    a.set(title=judul, xlabel=xlabel, ylabel="waktu (ms)", yscale="log")
    a.legend(fontsize=8)

edge = [49, 363, 2883, 50000]
node = [50, 250, 1000, 5000]
gambar(ax[0], node, [0.071, 0.499, 3.635, 71.949],
       [(v + e) * math.log2(v) for v, e in zip(node, edge)], "Dijkstra", "(V+E) log V", "node")
ax[0].set_xscale("log")
gambar(ax[1], [15, 100, 500, 2000], [0.400, 17.788, 446.662, 7530.411],
       [15 * 150, 100 * 1000, 500 * 5000, 2000 * 20000], "Dynamic Programming", "N x W", "barang")
ax[1].set_xscale("log")
n = [10, 15, 20, 22, 24, 26]
gambar(ax[2], n, [0.1, 4.8, 147.7, 602.9, 2250.5, 8947.2], [2 ** i for i in n],
       "Backtracking", "2^n", "barang")
plt.tight_layout()
plt.savefig("grafik.png", dpi=180)

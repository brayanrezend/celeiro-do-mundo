"""Exemplo de integridade topológica para a apresentação: o polígono de Barbalha (CE) na malha do IBGE
se autointersecta. Mostra onde fica o defeito no município real e, num esquema fora de escala (o laço real
tem cerca de meio metro de largura), o contorno antes e depois do make_valid. Também testa a dissolução
dos estados com e sem a correção.
Entrada: 01_raw_data/malha_municipios_BR_ibge.geojson · Saída: 04_outputs/figura_06_topologia_barbalha.png"""
import os, re
import geopandas as gpd, shapely
from shapely.validation import explain_validity
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(R, "04_outputs")
plt.rcParams.update({"font.family": ["Helvetica Neue", "DejaVu Sans"], "font.size": 10})
INK, MUTED = "#1f1f1f", "#5f5f5f"

m = gpd.read_file(os.path.join(R, "01_raw_data", "malha_municipios_BR_ibge.geojson"))
m["uf"] = m["codarea"].str[:2]
invalidos = m[~m.is_valid]
for _, r in invalidos.iterrows():
    print(r["codarea"], explain_validity(r.geometry))

# teste: dissolver os estados sem corrigir as geometrias
for uf, nome in [("23", "CE"), ("51", "MT")]:
    try:
        m[m.uf == uf].dissolve("uf"); print(nome, "dissolve sem correção: ok")
    except Exception as e:
        print(nome, "dissolve sem correção: ERRO", type(e).__name__, str(e).split(".")[0])

g = m.loc[m.codarea == "2301901", "geometry"].iloc[0]                     # Barbalha (CE)
x, y = map(float, re.findall(r"-?\d+\.?\d*", explain_validity(g).split("[")[1])[:2])
fixed = shapely.make_valid(g)
partes = [p for p in getattr(fixed, "geoms", [fixed]) if p.geom_type == "Polygon"]

from pyproj import Geod
GEOD = Geod(ellps="GRS80")
area_m2 = lambda geom: abs(GEOD.geometry_area_perimeter(geom)[0])
lasca = min(partes, key=lambda p: p.area)
# o laço é um triângulo-agulha: comprimento (maior lado) e largura média
lx0, ly0, lx1, ly1 = lasca.bounds
compr = GEOD.inv(lx0, ly0, lx1, ly1)[2]
larg = 2 * area_m2(lasca) / compr
br = lambda v, d=1: f"{v:,.{d}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
print(f"lasca: {area_m2(lasca):.0f} m², cerca de {compr:.0f} m de comprimento e {larg:.1f} m de largura")

plt.rcParams.update({"font.size": 13})
fig, axs = plt.subplots(1, 3, figsize=(13, 6.6), dpi=200, gridspec_kw={"width_ratios": [0.82, 1.1, 1.1]})
for ax in axs:
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_visible(False)

# 1) onde fica: o município real
axs[0].fill(*g.exterior.xy, color="#e9e4d8"); axs[0].plot(*g.exterior.xy, color="#555", lw=1)
axs[0].plot(x, y, "o", ms=20, mfc="none", mec="#d7191c", mew=2.5)
axs[0].set_aspect(1 / 0.991)   # cos(7,6°): escala correta em SIRGAS 2000 geográfico
axs[0].set_title("1. Barbalha (CE)", loc="left", fontweight="bold", color=INK)
legendas = [f"O defeito está no círculo:\num laço de {compr:.0f} m de\ncomprimento e {br(larg)} m de largura."]

# esquema fora de escala do trecho com defeito (pontos na ordem em que o contorno é desenhado)
A, B, C, D = (0.5, 1.0), (0.5, 0.30), (0.06, 0.50), (1.0, 0.22)
X = (0.5, C[1] + (D[1] - C[1]) * (0.5 - C[0]) / (D[0] - C[0]))
principal = [A, X, D, (1.0, 1.0)]
laco = [B, C, X]
for ax in axs[1:]:
    ax.set_xlim(-0.02, 1.04); ax.set_ylim(0.05, 1.04); ax.set_aspect("equal")

# 2) antes
ax = axs[1]
ax.fill(*zip(*principal), color="#f6d5d3")
ax.fill(*zip(*laco), facecolor="#ffffff", edgecolor="#d7191c", hatch="///", lw=0)
for (p0, p1) in [(A, B), (B, C), (C, D)]:
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color="#c51b8a", lw=2.4, mutation_scale=18))
for k, (pt, dx, dy) in enumerate([(A, 0.03, -0.02), (B, 0.02, -0.07), (C, -0.02, 0.04), (D, -0.05, -0.08)], 1):
    ax.plot(*pt, "o", color="#c51b8a", ms=8); ax.text(pt[0] + dx, pt[1] + dy, str(k), fontweight="bold", color="#c51b8a")
ax.plot(*X, "o", ms=22, mfc="none", mec="#d7191c", mew=2.5)
ax.text(0.56, 0.42, "a linha cruza\na si mesma", color="#d7191c", fontweight="bold")
ax.text(0.0, 0.13, "laço: dentro ou fora?", color=INK)
ax.set_title("2. Antes: contorno inválido", loc="left", fontweight="bold", color=INK)
legendas.append("O contorno desce (1→2), volta para\noeste (2→3) e retorna cruzando\na própria linha (3→4).")

# 3) depois
ax = axs[2]
ax.fill(*zip(*principal), color="#c6dbef", edgecolor="#08519c", lw=2)
ax.fill(*zip(*laco), color="#08519c", edgecolor="#08519c", lw=2)
ax.text(0.62, 0.72, f"parte principal\n{br(area_m2(g)/1e6)} km²", color=INK, fontweight="bold")
ax.text(0.0, 0.60, f"o laço vira uma\npeça à parte ({area_m2(lasca):.0f} m²)", color="#08519c", fontweight="bold")
ax.set_title("3. Depois do make_valid", loc="left", fontweight="bold", color=INK)
legendas.append(f"Os dois pedaços são válidos e a\nárea do município não muda\n(is_valid = {fixed.is_valid}).")

fig.text(0.995, 0.01, "Painéis 2 e 3: esquema fora de escala", ha="right", fontsize=10, color=MUTED)
for ax in axs: ax.set_anchor("N")
plt.tight_layout(rect=[0, 0.2, 1, 1])
fig.canvas.draw()
for ax, t in zip(axs, legendas):
    fig.text(ax.get_position().x0, 0.17, t, va="top", color=MUTED)
plt.savefig(os.path.join(OUT, "figura_06_topologia_barbalha.png"), facecolor="white"); plt.close()
print("ok")

"""Item e — análise exploratória de dados espaciais (AEDE):
matriz de vizinhança (contiguidade rainha), I de Moran global (univariado e bivariado),
LISA bivariado (% commodities x vulnerabilidade), mapa bivariado e comparação de grupos.
Entrada: 02_processed_data/municipios_indicadores.gpkg · Saída: 04_outputs/*"""
import os, numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from libpysal.weights import Queen, KNN
from libpysal.weights.util import attach_islands

R = os.path.join(os.path.dirname(__file__), "..")
PROC, OUT = os.path.join(R, "02_processed_data"), os.path.join(R, "04_outputs")
rng = np.random.default_rng(42); PERM = 999
log = []
def nota(t): print(t); log.append(str(t))

g = gpd.read_file(os.path.join(PROC, "municipios_indicadores.gpkg"))   # SIRGAS 2000 geográfico (EPSG:4674), sem projeção
nota(f"SRC: {g.crs.to_string()}")
uf = g.assign(uf=g["cod_ibge"].str[:2]).dissolve("uf")[["geometry"]]
a = g[g["pct_commodity"].notna() & g["ivul"].notna()].reset_index(drop=True)
nota(f"Municípios na análise: {len(a)} (excluídos {len(g)-len(a)} sem produção agrícola)")

# ---------- matriz de vizinhança ----------
w = Queen.from_dataframe(a, use_index=False)
nota(f"Contiguidade rainha: média de {w.mean_neighbors:.2f} vizinhos; ilhas sem vizinho: {len(w.islands)}")
if w.islands:
    w = attach_islands(w, KNN.from_dataframe(a, k=1))
    nota("Ilhas ligadas ao vizinho mais próximo (k=1)")
w.transform = "r"
W = w.sparse

def z(v): v = np.asarray(v, float); return (v - v.mean()) / v.std()
def moran(x, y=None):
    zx = z(x); zy = zx if y is None else z(y)
    obs = zx @ (W @ zy) / len(zx)
    sims = np.array([zx @ (W @ rng.permutation(zy)) / len(zx) for _ in range(PERM)])
    p = (np.sum(np.abs(sims) >= abs(obs)) + 1) / (PERM + 1)
    return obs, p

for nome, x, y in [("I de Moran — % commodities", a.pct_commodity, None), ("I de Moran — índice de vulnerabilidade", a.ivul, None),
                   ("I de Moran bivariado — % commodities x vulnerabilidade dos vizinhos", a.pct_commodity, a.ivul)]:
    i, p = moran(x, y); nota(f"{nome}: I = {i:.3f}; p = {p:.3f}")

# ---------- LISA bivariado ----------
zx, zy = z(a.pct_commodity), z(a.ivul)
lag = W @ zy
Ii = zx * lag
card = np.asarray(W.getnnz(axis=1)).ravel()
idx_all = np.arange(len(a)); p_loc = np.ones(len(a))
for i in range(len(a)):
    k = card[i]; outros = np.delete(idx_all, i)
    amostra = zy[rng.choice(outros, size=(PERM, k))].mean(axis=1)   # pesos linha-padronizados
    sims = zx[i] * amostra
    p_loc[i] = (np.sum(np.abs(sims) >= abs(Ii[i])) + 1) / (PERM + 1)
quad = np.select([(zx > 0) & (lag > 0), (zx < 0) & (lag < 0), (zx > 0) & (lag < 0), (zx < 0) & (lag > 0)], ["Alto-Alto", "Baixo-Baixo", "Alto-Baixo", "Baixo-Alto"], "Não significativo")
a["lisa"] = np.where(p_loc < 0.05, quad, "Não significativo"); a["lisa_p"] = p_loc
cont = a["lisa"].value_counts(); nota("LISA bivariado (p<0,05): " + str(cont.to_dict()))
hh = a[a.lisa == "Alto-Alto"]
nota(f"Alto-Alto por UF: {hh['municipio_uf'].str[-2:].value_counts().head(8).to_dict()}")
nota(f"Alto-Alto com menos de 50 mil habitantes: {int(hh['pequeno'].sum())} de {len(hh)}")
hh.sort_values("ivul", ascending=False)[["cod_ibge","municipio_uf","pop","pct_commodity","ivul","pct_ate_quarto_sm","renda_mediana_pc"]].head(15).to_csv(os.path.join(OUT, "tabela_alto_alto_top15.csv"), index=False)

# ---------- comparação de grupos (H1 e H2) ----------
grp = a.groupby("tipo_producao").agg(municipios=("cod_ibge","count"), vp_per_capita_mediana=("vp_per_capita","median"),
        ivul_media=("ivul","mean"), pct_ate_quarto_sm_mediana=("pct_ate_quarto_sm","median"), renda_mediana_pc=("renda_mediana_pc","median")).round(3)
grp_peq = a[a.pequeno].groupby("tipo_producao").agg(municipios=("cod_ibge","count"), vp_per_capita_mediana=("vp_per_capita","median"),
        ivul_media=("ivul","mean"), pct_ate_quarto_sm_mediana=("pct_ate_quarto_sm","median")).round(3)
nota("Grupos (todos):\n" + grp.to_string()); nota("Grupos (< 50 mil hab.):\n" + grp_peq.to_string())
grp.to_csv(os.path.join(OUT, "tabela_grupos_todos.csv")); grp_peq.to_csv(os.path.join(OUT, "tabela_grupos_pequenos.csv"))
nota(f"Correlação de Spearman (% commodities x IVUL): {a[['pct_commodity','ivul']].corr(method='spearman').iloc[0,1]:.3f}")
# H2 — diversificação (índice de Shannon) x vulnerabilidade
nota(f"Correlação de Spearman (diversificação Shannon x IVUL): {a[['shannon','ivul']].corr(method='spearman').iloc[0,1]:.3f}")
qs = pd.qcut(a["shannon"], 4, labels=["1º quartil (menos diversificado)", "2º quartil", "3º quartil", "4º quartil (mais diversificado)"])
nota("IVUL médio por quartil de diversificação:\n" + a.groupby(qs, observed=True)["ivul"].agg(["count", "mean"]).round(3).to_string())

# ---------- mapas ----------
def base(ax, titulo):
    ax.set_axis_off(); ax.set_title(titulo, fontsize=12, loc="left")
    uf.boundary.plot(ax=ax, color="#333", linewidth=0.4)

def coropletico(ax, col, cmap, titulo_leg, fmt):
    """Quintis calculados manualmente (sem mapclassify) + legenda própria."""
    q = np.quantile(a[col], [0, .2, .4, .6, .8, 1])
    cls = np.clip(np.searchsorted(q[1:-1], a[col], side="right"), 0, 4)
    paleta = plt.get_cmap(cmap)(np.linspace(0.15, 0.95, 5))
    a.plot(color=[paleta[c] for c in cls], linewidth=0, ax=ax)
    ax.legend(handles=[Patch(color=paleta[i], label=f"{fmt.format(q[i])} – {fmt.format(q[i+1])}") for i in range(5)],
              title=titulo_leg, loc="lower left", fontsize=8, title_fontsize=9)

fig, axs = plt.subplots(1, 2, figsize=(14, 7.5))
coropletico(axs[0], "pct_commodity", "YlGn", "% commodities no valor", "{:.0f}")
base(axs[0], "Participação das commodities no valor da produção (média 2023–2025)")
coropletico(axs[1], "ivul", "OrRd", "Índice de vulnerabilidade (0–1)", "{:.2f}")
base(axs[1], "Índice de vulnerabilidade (Censo 2022)")
plt.tight_layout(); plt.savefig(os.path.join(OUT, "mapa_01_indicadores.png"), dpi=160); plt.close()

# mapa bivariado 3x3 (tercis)
cores = [["#e8e8e8","#ace4e4","#5ac8c8"],["#dfb0d6","#a5add3","#5698b9"],["#be64ac","#8c62aa","#3b4994"]]  # [vuln][commodity]
xc = pd.qcut(a.pct_commodity.rank(method="first"), 3, labels=False); yc = pd.qcut(a.ivul.rank(method="first"), 3, labels=False)
a["biv_cor"] = [cores[j][i] for i, j in zip(xc, yc)]
fig, ax = plt.subplots(figsize=(9, 9))
a.plot(color=a["biv_cor"], linewidth=0, ax=ax); base(ax, "Mapa bivariado: commodities × vulnerabilidade (tercis)")
lx = fig.add_axes([0.13, 0.13, 0.17, 0.17])
for i in range(3):
    for j in range(3): lx.add_patch(plt.Rectangle((i, j), 1, 1, color=cores[j][i]))
lx.set_xlim(0,3); lx.set_ylim(0,3); lx.set_xticks([]); lx.set_yticks([])
lx.set_xlabel("% commodities →", fontsize=9); lx.set_ylabel("vulnerabilidade →", fontsize=9)
plt.savefig(os.path.join(OUT, "mapa_02_bivariado.png"), dpi=160, bbox_inches="tight"); plt.close()

# mapa LISA bivariado
cl = {"Alto-Alto":"#d7191c","Baixo-Baixo":"#2c7bb6","Alto-Baixo":"#fdae61","Baixo-Alto":"#abd9e9","Não significativo":"#eeeeee"}
fig, ax = plt.subplots(figsize=(9, 9))
a.plot(color=a["lisa"].map(cl), linewidth=0, ax=ax); base(ax, "LISA bivariado: % commodities × vulnerabilidade dos vizinhos (p < 0,05)")
ax.legend(handles=[Patch(color=c, label=f"{k} ({int(cont.get(k,0))})") for k, c in cl.items()], loc="lower left", fontsize=9, title="Agrupamento")
plt.savefig(os.path.join(OUT, "mapa_03_lisa_bivariado.png"), dpi=160, bbox_inches="tight"); plt.close()

# diagrama de dispersão de Moran bivariado
i_biv, _ = moran(a.pct_commodity, a.ivul)
fig, ax = plt.subplots(figsize=(6, 5.5))
ax.scatter(zx, lag, s=4, alpha=0.35, color="#3b4994"); ax.axhline(0, color="k", lw=0.6); ax.axvline(0, color="k", lw=0.6)
b = np.polyfit(zx, lag, 1); xs = np.linspace(zx.min(), zx.max(), 10); ax.plot(xs, np.polyval(b, xs), color="#d7191c", lw=1.5)
ax.set_xlabel("% commodities (padronizado)"); ax.set_ylabel("Vulnerabilidade média dos vizinhos (padronizada)")
ax.set_title(f"Diagrama de Moran bivariado (I = {i_biv:.3f})", fontsize=11)
for t, (px, py) in {"Alto-Alto":(0.97,0.97),"Baixo-Baixo":(0.03,0.03),"Alto-Baixo":(0.97,0.03),"Baixo-Alto":(0.03,0.97)}.items():
    ax.text(px, py, t, transform=ax.transAxes, ha="right" if px>0.5 else "left", va="top" if py>0.5 else "bottom", fontsize=9, color="#555")
plt.tight_layout(); plt.savefig(os.path.join(OUT, "grafico_04_moran_bivariado.png"), dpi=160); plt.close()

# boxplot por grupo
ordem = ["Especializado em commodities", "Misto / outros", "Predomínio de alimentos da mesa"]
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.boxplot([a.loc[a.tipo_producao == t, "ivul"] for t in ordem], tick_labels=["Commodities\n(≥ 50% do valor)", "Misto /\noutros", "Alimentos da mesa\n(≥ 50% do valor)"], showfliers=False)
ax.set_ylabel("Índice de vulnerabilidade"); ax.set_title("Vulnerabilidade por perfil produtivo do município", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(OUT, "grafico_05_boxplot_grupos.png"), dpi=160); plt.close()

a.drop(columns=["biv_cor"]).to_file(os.path.join(PROC, "municipios_lisa.gpkg"), layer="lisa", driver="GPKG")
open(os.path.join(OUT, "log_analise.txt"), "w").write("\n".join(log))

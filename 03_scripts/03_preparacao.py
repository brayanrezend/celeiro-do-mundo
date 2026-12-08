"""Item d — limpeza, padronização, indicadores e integração (join) com a malha municipal.
Entrada: 01_raw_data/*  ·  Saída: 02_processed_data/municipios_indicadores.gpkg e .csv"""
import os, json
import numpy as np, pandas as pd, geopandas as gpd

R = os.path.join(os.path.dirname(__file__), "..")
RAW, PROC = os.path.join(R, "01_raw_data"), os.path.join(R, "02_processed_data")
log = []
def nota(t): print(t); log.append(t)

# ---------- (i) limpeza: símbolos do SIDRA ----------
def para_num(s):
    """'-' = zero absoluto; '...', '..', 'X' = sem dado/sigilo -> NaN."""
    s = s.astype(str).str.strip()
    out = pd.to_numeric(s.where(~s.isin(["-", "...", "..", "X", ""]), None), errors="coerce")
    return out.where(s != "-", 0.0)

pam = pd.read_csv(os.path.join(RAW, "pam_5457_valor_producao_2023_2025.csv"), dtype={"cod_ibge": str, "cod_produto": str})
pam["valor"] = para_num(pam["valor_mil_reais_bruto"])
nota(f"PAM: {len(pam):,} linhas; símbolos: " + str(pam['valor_mil_reais_bruto'].astype(str).str.strip().isin(['-']).sum()) + " '-' (zero), "
     + str(pam['valor_mil_reais_bruto'].astype(str).str.strip().isin(['...','..','X']).sum()) + " sem dado")
# média 2023-2025 por município e produto (suaviza quebras de safra)
pam_m = pam.groupby(["cod_ibge", "cod_produto", "produto"], as_index=False)["valor"].mean()

ppm = pd.read_csv(os.path.join(RAW, "ppm_74_valor_leite_ovos_2023_2025.csv"), dtype={"cod_ibge": str})
ppm["valor"] = para_num(ppm["valor_bruto"])
ppm_m = ppm.groupby(["cod_ibge", "categoria"], as_index=False)["valor"].mean()
ppm_w = ppm_m.pivot(index="cod_ibge", columns="categoria", values="valor").rename(columns={"Leite": "v_leite", "Ovos de galinha": "v_ovos"}).fillna(0)

# ---------- classificação das culturas ----------
COMMODITY = {"40124": "Soja", "40122": "Milho (em grão)", "40099": "Algodão herbáceo", "40130": "Algodão arbóreo", "40106": "Cana-de-açúcar"}
MESA = {"40102","40112","40119","40104","40105","83394","40107","40100","40126","83388","83389","83391","83392","83393","83397","83398",
        "40129","40092","45982","83399","40136","40142","40148","40149","83401","83400","40151","40152","40260","40261","40262","40263",
        "40264","40120","40121","83396","40267","40268","40271","40274","40145","40330"}
prod = pam_m[pam_m["cod_produto"] != "0"].copy()
prod["grupo"] = np.where(prod["cod_produto"].isin(COMMODITY), "commodity", np.where(prod["cod_produto"].isin(MESA), "mesa", "outros"))
g = prod.pivot_table(index="cod_ibge", columns="grupo", values="valor", aggfunc="sum").fillna(0).add_prefix("v_")
ind = g.join(ppm_w, how="outer").fillna(0)
ind["v_mesa_total"] = ind["v_mesa"] + ind["v_leite"] + ind["v_ovos"]
ind["v_total"] = ind[["v_commodity", "v_mesa", "v_outros", "v_leite", "v_ovos"]].sum(axis=1)

# diversificação: entropia de Shannon sobre a participação de cada produto (PAM + leite + ovos)
itens = prod.pivot_table(index="cod_ibge", columns="cod_produto", values="valor", aggfunc="sum").fillna(0).join(ppm_w, how="outer").fillna(0)
sh = itens.div(itens.sum(axis=1), axis=0)
ind["shannon"] = -(sh.where(sh > 0) * np.log(sh.where(sh > 0))).sum(axis=1)

# ---------- população e vulnerabilidade (Censo 2022) ----------
pop = pd.read_csv(os.path.join(RAW, "censo2022_4709_populacao.csv"), dtype={"cod_ibge": str}).assign(pop=lambda d: para_num(d["valor_bruto"]))[["cod_ibge", "municipio_uf", "pop"]]
r4 = pd.read_csv(os.path.join(RAW, "censo2022_10296_renda_ate_quarto_sm.csv"), dtype={"cod_ibge": str}); r4["v"] = para_num(r4["valor_bruto"])
r4 = r4.groupby("cod_ibge", as_index=False)["v"].sum().rename(columns={"v": "pct_ate_quarto_sm"})   # até 1/4 SM + sem rendimento
med = pd.read_csv(os.path.join(RAW, "censo2022_10295_renda_mediana_pc.csv"), dtype={"cod_ibge": str}).assign(renda_mediana_pc=lambda d: para_num(d["valor_bruto"]))[["cod_ibge", "renda_mediana_pc"]]

df = pop.merge(r4, on="cod_ibge", how="left").merge(med, on="cod_ibge", how="left").merge(ind.reset_index(), on="cod_ibge", how="left")
for c in ["v_commodity", "v_mesa_total", "v_outros", "v_total"]: df[c] = df[c].fillna(0)
df["pct_commodity"] = np.where(df["v_total"] > 0, 100 * df["v_commodity"] / df["v_total"], np.nan)
df["pct_mesa"] = np.where(df["v_total"] > 0, 100 * df["v_mesa_total"] / df["v_total"], np.nan)
df["vp_per_capita"] = 1000 * df["v_total"] / df["pop"]          # R$ por habitante

def minmax(s): return (s - s.min()) / (s.max() - s.min())
df["ivul"] = (minmax(df["pct_ate_quarto_sm"]) + (1 - minmax(df["renda_mediana_pc"]))) / 2   # 0 = menor, 1 = maior vulnerabilidade
df["pequeno"] = df["pop"] < 50000
df["tipo_producao"] = np.select([df["pct_commodity"] >= 50, df["pct_mesa"] >= 50], ["Especializado em commodities", "Predomínio de alimentos da mesa"], "Misto / outros")
df.loc[df["pct_commodity"].isna(), "tipo_producao"] = "Sem produção agrícola"

# ---------- (iv) integração: join com a malha municipal ----------
malha = gpd.read_file(os.path.join(RAW, "malha_municipios_BR_ibge.geojson")).rename(columns={"codarea": "cod_ibge"})
malha["cod_ibge"] = malha["cod_ibge"].astype(str)
nota(f"Malha: {len(malha)} polígonos; CRS de origem: {malha.crs}")
# validação topológica (unidade 2): polígonos inválidos (autointerseção, anéis mal formados)
from shapely.validation import explain_validity
invalidos = ~malha.is_valid
nota(f"Geometrias inválidas na malha: {int(invalidos.sum())}")
for _, r in malha[invalidos].head(5).iterrows(): nota(f"  {r['cod_ibge']}: {explain_validity(r.geometry)}")
malha["geometry"] = malha.geometry.make_valid()
malha = malha.explode(index_parts=False)
malha = malha[malha.geom_type.isin(["Polygon", "MultiPolygon"])].dissolve("cod_ibge").reset_index()
nota(f"Após make_valid: inválidas = {int((~malha.is_valid).sum())}; polígonos = {len(malha)}")
sem_par_tab = set(df["cod_ibge"]) - set(malha["cod_ibge"]); sem_par_malha = set(malha["cod_ibge"]) - set(df["cod_ibge"])
nota(f"Join por cod_ibge: {len(set(df['cod_ibge']) & set(malha['cod_ibge']))} correspondências; sem par na malha: {len(sem_par_tab)}; sem par nas tabelas: {len(sem_par_malha)}")
gdf = malha.merge(df, on="cod_ibge", how="left")
gdf = gdf.set_crs("EPSG:4674", allow_override=True)   # malha do IBGE em SIRGAS 2000 geográfico

# ---------- (ii) sistema de coordenadas: tudo em SIRGAS 2000 geográfico (EPSG:4674) ----------
# Nenhuma projeção é aplicada. A área é calculada direto sobre o elipsoide GRS80 do SIRGAS 2000
# (área geodésica), o que dispensa escolher uma projeção e mantém o dado reprodutível em EPSG:4674.
from pyproj import Geod
GEOD = Geod(ellps="GRS80")
gdf["area_km2"] = [abs(GEOD.geometry_area_perimeter(geom)[0]) / 1e6 for geom in gdf.geometry]
nota(f"SRC de todas as camadas: {gdf.crs.to_string()} (SIRGAS 2000 geográfico)")
nota(f"Área total (geodésica, elipsoide GRS80): {gdf['area_km2'].sum():,.0f} km² (área oficial do IBGE: cerca de 8,51 milhões de km²)")
nota(f"Municípios sem produção agrícola registrada: {(gdf['tipo_producao']=='Sem produção agrícola').sum()}")
nota(f"Municípios com IVUL ausente: {gdf['ivul'].isna().sum()}")
nota(str(gdf["tipo_producao"].value_counts().to_dict()))

gdf.to_file(os.path.join(PROC, "municipios_indicadores.gpkg"), layer="municipios", driver="GPKG")
gdf.drop(columns="geometry").to_csv(os.path.join(PROC, "municipios_indicadores.csv"), index=False)
open(os.path.join(PROC, "log_preparacao.txt"), "w").write("\n".join(log))

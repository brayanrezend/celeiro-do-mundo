"""Baixa da API do IBGE (SIDRA) o valor da produção (mil R$) de cada produto
da Produção Agrícola Municipal (tabela 5457), para todos os municípios, 2023-2025.
Saída: 01_raw_data/pam_5457_valor_producao_2023_2025.csv (formato longo)."""
import csv, json, os, time, urllib.request

BASE = os.path.join(os.path.dirname(__file__), "..", "01_raw_data")
ANOS = "2023|2024|2025"
meta = json.load(open(os.path.join(BASE, "pam_5457_metadados.json")))
produtos = meta["classificacoes"][0]["categorias"]

out = os.path.join(BASE, "pam_5457_valor_producao_2023_2025.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["cod_ibge", "municipio_uf", "cod_produto", "produto", "ano", "valor_mil_reais_bruto"])
    for p in produtos:
        url = (f"https://servicodados.ibge.gov.br/api/v3/agregados/5457/periodos/{ANOS}"
               f"/variaveis/215?localidades=N6[all]&classificacao=782[{p['id']}]")
        for tentativa in range(3):
            try:
                dados = json.load(urllib.request.urlopen(url, timeout=180)); break
            except Exception as e:
                print("erro", p["nome"], e); time.sleep(3)
        for s in dados[0]["resultados"][0]["series"]:
            for ano, v in s["serie"].items():
                w.writerow([s["localidade"]["id"], s["localidade"]["nome"], p["id"], p["nome"], ano, v])
        print("ok", p["id"], p["nome"], flush=True)

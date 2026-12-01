"""Baixa da API do IBGE:
- PPM (tabela 74): valor da produção de leite e ovos de galinha, 2023-2025;
- Censo 2022 (tabela 10296): % de moradores com rendimento domiciliar per capita até 1/4 SM e sem rendimento;
- Censo 2022 (tabela 10295): rendimento domiciliar per capita mediano;
- Censo 2022 (tabela 4709): população residente."""
import csv, json, os, urllib.request
BASE = os.path.join(os.path.dirname(__file__), "..", "01_raw_data")
API = "https://servicodados.ibge.gov.br/api/v3/agregados"

def baixa(nome, caminho):
    dados = json.load(urllib.request.urlopen(f"{API}/{caminho}", timeout=300))
    out = os.path.join(BASE, nome)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["cod_ibge", "municipio_uf", "variavel", "categoria", "ano", "valor_bruto"])
        for var in dados:
            for r in var["resultados"]:
                cat = " / ".join(list(c["categoria"].values())[0] for c in r["classificacoes"])
                for s in r["series"]:
                    for ano, v in s["serie"].items():
                        w.writerow([s["localidade"]["id"], s["localidade"]["nome"], var["variavel"], cat, ano, v])
    print("ok", nome)

baixa("ppm_74_valor_leite_ovos_2023_2025.csv",
      "74/periodos/2023|2024|2025/variaveis/215?localidades=N6[all]&classificacao=80[2682,2685]")
baixa("censo2022_10296_renda_ate_quarto_sm.csv",
      "10296/periodos/2022/variaveis/1013604?localidades=N6[all]&classificacao=386[9681,9692]|2[6794]|86[95251]")
baixa("censo2022_10295_renda_mediana_pc.csv",
      "10295/periodos/2022/variaveis/13534?localidades=N6[all]&classificacao=2[6794]|86[95251]|58[95253]")
baixa("censo2022_4709_populacao.csv", "4709/periodos/2022/variaveis/93?localidades=N6[all]")

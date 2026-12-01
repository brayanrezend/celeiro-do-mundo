"""Baixa da API do IBGE a malha municipal do Brasil (GeoJSON, qualidade intermediária)
e os metadados da Produção Agrícola Municipal (tabela 5457), usados pelo script 01."""
import os, urllib.request
RAW = os.path.join(os.path.dirname(__file__), "..", "01_raw_data")
os.makedirs(RAW, exist_ok=True)
arquivos = {
    "malha_municipios_BR_ibge.geojson": "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=municipio&formato=application/vnd.geo+json&qualidade=intermediaria",
    "pam_5457_metadados.json": "https://servicodados.ibge.gov.br/api/v3/agregados/5457/metadados",
}
for nome, url in arquivos.items():
    urllib.request.urlretrieve(url, os.path.join(RAW, nome)); print("ok", nome)

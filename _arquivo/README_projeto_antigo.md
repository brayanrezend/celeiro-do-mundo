# Celeiro do mundo, prato vazio — pasta de reprodutibilidade

Execute os scripts na ordem, a partir de `03_scripts/`:

1. `01_download_pam.py` — Produção Agrícola Municipal (IBGE, tabela 5457), valor por produto, 2023–2025.
2. `02_download_ppm_censo.py` — Pecuária Municipal (tabela 74: leite e ovos) e Censo 2022 (tabelas 10296, 10295 e 4709).
3. `03_preparacao.py` — limpeza, classificação das culturas, indicadores, validação topológica, projeções e join com a malha.
4. `04_analise_espacial.py` — matriz de vizinhança, I de Moran, LISA bivariado, mapas e tabelas.

Os scripts 1 e 2 rodam com Python 3 puro. Os scripts 3 e 4 usam geopandas e libpysal (ambiente Python do QGIS 4.2).
A malha municipal (`01_raw_data/malha_municipios_BR_ibge.geojson`) vem da API de malhas do IBGE, qualidade intermediária.

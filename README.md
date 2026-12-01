# Celeiro do mundo, prato vazio

**Produzir muito alimento garante que a população local coma bem?**

Trabalho Orientado da disciplina Gerenciamento de Dados Geoespaciais.
PUC Minas · Especialização em Engenharia de Dados · Prof. Rafael Lara Mazoni Andrade.

**Integrantes:** Brayan Rezende, Virgilio de Araujo, Eduardo Atente e Pablo Luiz.

## Pergunta e hipóteses

Municípios especializados em commodities agrícolas têm menor vulnerabilidade alimentar do que municípios com produção diversificada de alimentos da mesa?

- **H1:** a especialização em commodities eleva o valor da produção por habitante, mas não reduz na mesma proporção a vulnerabilidade da população local.
- **H2:** municípios com produção mais diversificada e mais agricultura familiar são menos vulneráveis.
- **H3:** existem aglomerados de municípios com muita commodity e alta vulnerabilidade, sobretudo no Matopiba e no Norte.

## Resultados preliminares

| Medida | Valor |
|---|---|
| I de Moran, % de commodities | 0,791 (p = 0,001) |
| I de Moran, índice de vulnerabilidade | 0,884 (p = 0,001) |
| I de Moran bivariado, commodities × vulnerabilidade | −0,318 (p = 0,001) |
| Municípios Alto-Alto no LISA bivariado | 264, sendo 240 com menos de 50 mil habitantes |

- **H1 e H2:** não se confirmam em escala nacional. Municípios de commodities são, em média, menos vulneráveis.
- **H3:** se confirma. Os aglomerados Alto-Alto ficam na fronteira da soja, no Maranhão e no Piauí, e na zona canavieira de Pernambuco, Alagoas e Paraíba.

![LISA bivariado](04_outputs/mapa_03_lisa_bivariado.png)

## Estrutura da pasta

```
├── 01_raw_data/          dados originais baixados do IBGE
├── 02_processed_data/    dados tratados: indicadores e resultado do LISA (GeoPackage e CSV)
├── 03_scripts/           scripts Python, numerados na ordem de execução
├── 04_outputs/           mapas, gráficos e tabelas finais
├── entregas/             PDFs entregues no Canvas e o HTML de origem
├── referencias/          bibliografia do estado da arte
└── _arquivo/             material descartado, guardado como histórico
```

As pastas de 01 a 04 seguem a estrutura de reprodutibilidade pedida pelo professor.

## Como reproduzir

1. Instale as dependências. A alternativa é usar o Python que vem com o QGIS 4.2, que já tem geopandas e libpysal.
   ```
   pip install -r requirements.txt
   ```
2. Rode os scripts na ordem, a partir da pasta `03_scripts`.
   ```
   python 00_download_malha.py       # malha municipal e metadados da PAM
   python 01_download_pam.py         # produção agrícola, 86 produtos, 2023–2025 (cerca de 2 min)
   python 02_download_ppm_censo.py   # leite, ovos, renda e população (Censo 2022)
   python 03_preparacao.py           # limpeza, indicadores, validação topológica, projeções e join
   python 04_analise_espacial.py     # vizinhança, Moran, LISA bivariado, mapas e tabelas
   ```

O arquivo `01_raw_data/pam_5457_valor_producao_2023_2025.csv` tem 80 MB e não vai para o GitHub. O script 01 recria esse arquivo.

Para ver os resultados no QGIS, abra `02_processed_data/municipios_lisa.gpkg` e use simbologia categorizada pelo campo `lisa`.

## Dados

| Base | Fonte | Uso |
|---|---|---|
| Produção Agrícola Municipal, tabela 5457 | IBGE, API SIDRA | Valor da produção de 86 produtos, média de 2023 a 2025 |
| Pesquisa da Pecuária Municipal, tabela 74 | IBGE, API SIDRA | Valor da produção de leite e ovos, média de 2023 a 2025 |
| Censo 2022, tabelas 10296, 10295 e 4709 | IBGE, API SIDRA | Renda per capita até 1/4 de salário mínimo, renda mediana e população |
| Malha municipal | IBGE, API de malhas | Polígonos dos 5.570 municípios |

## Decisões de método

- **Commodities:** soja, milho em grão, algodão e cana-de-açúcar.
- **Alimentos da mesa:** 42 produtos da PAM, como arroz, feijão, mandioca, hortaliças e frutas, mais leite e ovos.
- **Índice de vulnerabilidade:** média de dois indicadores do Censo 2022 padronizados pelo método máximo-mínimo. O primeiro é o percentual com renda até 1/4 de salário mínimo ou sem renda. O segundo é a renda mediana, invertida.
- **Projeção:** Albers de áreas iguais, em SIRGAS 2000, para áreas e mapas.
- **Vizinhança:** contiguidade do tipo rainha, padronizada por linha. As 2 ilhas foram ligadas ao vizinho mais próximo.
- **Significância:** 999 permutações, com p < 0,05.

## Limitações e próximos passos

- **Sem dado direto de fome por município:** o índice usa renda do Censo 2022. O próximo passo é acrescentar o Cadastro Único e a desnutrição infantil do SISVAN, que exigem download manual.
- **Associação não é causa:** a análise mostra associação espacial, e não relação de causa e efeito.
- **Análises a fazer:** repetir o LISA dentro de cada região, testar a diversificação com o índice de Shannon e sobrepor a delimitação oficial do Matopiba.

## Cronograma

| Entrega | Data | Arquivo |
|---|---|---|
| 1. Problema, motivação e estado da arte | 17/11 | `entregas/01_estado_da_arte/` |
| 2. Dados a serem utilizados | 24/11 | `entregas/02_dados/` |
| 3. Preparação dos dados e metodologia | 02/12 | `entregas/03_metodologia/` |
| 4. Apresentação final | 10/12 | `entregas/04_apresentacao/` |

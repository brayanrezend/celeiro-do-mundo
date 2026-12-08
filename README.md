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

## Resultados

| Medida | Valor |
|---|---|
| I de Moran, % de commodities | 0,791 (p = 0,001) |
| I de Moran, índice de vulnerabilidade | 0,884 (p = 0,001) |
| I de Moran bivariado, commodities × vulnerabilidade | −0,318 (p = 0,001) |
| Municípios Alto-Alto no LISA bivariado | 264, sendo 240 com menos de 50 mil habitantes |
| Correlação de Spearman, diversificação (Shannon) × vulnerabilidade | 0,045 (sem relação) |

- **H1:** em parte. Municípios de commodities são, em média, menos vulneráveis. Mas o valor produzido por habitante é 11 vezes maior que nos municípios de alimentos da mesa, enquanto o índice de vulnerabilidade é só 22% menor.
- **H2:** não se confirma. O índice de diversificação de Shannon não tem relação com a vulnerabilidade, e o grupo de alimentos da mesa é o mais vulnerável.
- **H3:** se confirma, mas no Nordeste. 240 dos 264 municípios Alto-Alto estão lá, e só 19 no Norte. Eles formam três blocos: soja e milho no Maranhão e no Piauí, cana-de-açúcar em Pernambuco, Alagoas e Paraíba, e milho no agreste da Bahia e de Sergipe.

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
   python 03_preparacao.py           # limpeza, indicadores, validação topológica, área geodésica e join
   python 04_analise_espacial.py     # vizinhança, Moran, LISA bivariado, mapas e tabelas
   python 05_figura_topologia.py     # figura do polígono inválido de Barbalha (CE)
   ```

O arquivo `01_raw_data/pam_5457_valor_producao_2023_2025.csv` tem 80 MB e não vai para o GitHub. O script 01 recria esse arquivo.

Para ver os resultados no QGIS, abra o projeto `04_outputs/celeiro_do_mundo.qgz`. Ele já traz a camada do LISA com as cores do mapa.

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
- **Sistema de referência:** todas as camadas em SIRGAS 2000 geográfico (EPSG:4674), o sistema oficial do IBGE, sem reprojeção. A área de cada município é calculada de forma geodésica, sobre o elipsoide GRS80, e soma 8.497.221 km². A vizinhança rainha depende só de quais polígonos se tocam, então o resultado não muda com o sistema de coordenadas.
- **Integridade topológica:** 3 polígonos da malha do IBGE são inválidos: Nhamundá (AM), Barbalha (CE) e Juína (MT). Foram corrigidos com `make_valid`. Sem a correção, dissolver os municípios do CE e do MT em estados falha com erro de topologia. Ver `04_outputs/figura_06_topologia_barbalha.png`.
- **Vizinhança:** contiguidade do tipo rainha, padronizada por linha. As 2 ilhas foram ligadas ao vizinho mais próximo.
- **Significância:** 999 permutações, com p < 0,05.

## Limitações e próximos passos

- **Sem dado direto de fome por município:** o índice usa a renda do Censo 2022 como aproximação da vulnerabilidade alimentar.
- **Pecuária de corte fora do valor agrícola:** a PAM e a PPM não trazem o valor do boi abatido. Um município pecuarista com pequena lavoura de subsistência pode cair no grupo de alimentos da mesa.
- **Associação não é causa:** a análise mostra associação espacial, e não relação de causa e efeito.
- **Problema da unidade de área modificável:** os resultados valem para a escala municipal e podem mudar em outra divisão do território.
- **Próximos passos:** repetir o LISA dentro de cada região, sobrepor a delimitação oficial do Matopiba e incluir o rebanho bovino da PPM como variável de controle.

## Cronograma

| Entrega | Data | Arquivo |
|---|---|---|
| 1. Problema, motivação e estado da arte | 17/11 | `entregas/01_estado_da_arte/` |
| 2. Dados a serem utilizados | 24/11 | `entregas/02_dados/` |
| 3. Preparação dos dados e metodologia | 02/12 | `entregas/03_metodologia/` |
| 4. Apresentação final | 10/12 | `entregas/04_apresentacao/` |

## Créditos

Análise feita com Python (geopandas, libpysal, shapely, pyproj, matplotlib) e QGIS 4.2. Dados abertos do IBGE.

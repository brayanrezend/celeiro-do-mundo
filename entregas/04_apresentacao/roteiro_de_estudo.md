# Roteiro de estudo: apresentação final

Material interno do grupo para ensaiar a apresentação de 10/12 e responder às perguntas da turma e do professor. As falas de cada slide também estão nas notas do apresentador do deck.

## 1. Divisão sugerida (20 minutos)

| Bloco | Slides | Tempo | Quem |
|---|---|---|---|
| Problema, pergunta e estado da arte | 1 a 4 | 4min30 | [nome] |
| Dados, preparação e topologia | 5 a 7 | 5 min | [nome] |
| Método e resultados nacionais | 8 a 10 | 5 min | [nome] |
| LISA, políticas, limitações e reprodutibilidade | 11 a 14 | 5min30 | [nome] |

Tempo por slide: capa 30 s · problema 1min30 · pergunta 1 min · estado da arte 1min30 · dados 1min30 · preparação 2 min · topologia 1min30 · método 2 min · mapas 1 min · relação 2 min · LISA 2 min · políticas 2 min · limitações 1 min · reprodutibilidade 30 s.

## 2. Números que todo mundo precisa saber de cor

| O quê | Valor |
|---|---|
| Lares com algum grau de insegurança alimentar (PNADC 2024) | 24,2% (3,2% grave) |
| Insegurança grave rural × urbana | 4,6% × 3,0% |
| Municípios na malha / na análise | 5.570 / 5.535 (35 sem produção agrícola) |
| Área total, geodésica, em EPSG:4674 | 8.497.221 km² |
| Polígonos inválidos | 3: Nhamundá (AM), Barbalha (CE), Juína (MT) |
| Moran: commodities / vulnerabilidade | 0,791 / 0,884 (p = 0,001) |
| Moran bivariado | −0,318 (p = 0,001) |
| Alto-Alto / Baixo-Baixo / Alto-Baixo / Baixo-Alto / não significativo | 264 / 520 / 800 / 1.228 / 2.723 |
| Alto-Alto com menos de 50 mil habitantes | 240 de 264 |
| Alto-Alto por estado | MA 69, PI 53, BA 30, PE 24, SE 23, AL 18, PB 11, PA 7, CE 7, RR 6 e outros 16 |
| Alto-Alto por região | Nordeste 240, Norte 19, Sudeste 4, Centro-Oeste 1 |
| Commodity principal nos Alto-Alto | MA: soja (63 de 69) · PI: milho e soja · BA: milho (18 de 30) · SE: milho e cana · PE, AL, PB: cana |
| Alto-Baixo por região | Sul 407, Sudeste 304, Centro-Oeste 89 |
| Spearman commodities × vulnerabilidade | −0,34 |
| Spearman diversificação (Shannon) × vulnerabilidade | 0,045 |
| Valor da produção por habitante (mediana): commodities × mesa | R$ 18.773 × R$ 1.711 (cerca de 11 vezes) |
| Vulnerabilidade média: commodities × misto × mesa | 0,387 × 0,410 × 0,497 |

## 3. O que cada etapa faz, em linguagem simples

**Sistema de referência (SRC).** Um SRC diz como as coordenadas de um mapa se ligam a pontos reais da Terra. O EPSG:4674 é o SIRGAS 2000 geográfico: latitude e longitude em graus, sobre o elipsoide GRS80. É o sistema oficial do Brasil e o formato em que o IBGE entrega a malha. Seguimos a orientação do professor e deixamos tudo nele, sem reprojetar, o que facilita a reprodução por qualquer pessoa.

**Área geodésica.** Graus não são uma unidade de área, então não dá para pedir a área direto ao polígono. A biblioteca pyproj (`Geod(ellps="GRS80").geometry_area_perimeter`) calcula a área sobre o elipsoide, sem projeção. O resultado foi de 8.497.221 km², igual ao da projeção de Albers que usávamos antes. A diferença de 0,15% para a área oficial vem da malha de qualidade intermediária, que é simplificada.

**Por que não UTM.** A UTM divide o mundo em fusos de 6°, e o Brasil ocupa oito deles (do 18 ao 25). Numa projeção de um fuso só, as áreas longe dele ficam distorcidas.

**Integridade topológica.** Um polígono é válido quando o contorno é fechado e não cruza a si mesmo. O `is_valid` do shapely acusou 3 municípios com autointerseção. Em Barbalha, a borda volta 278 m para oeste e retorna por cima do próprio traçado, formando um laço de 72 m² com só meio metro de largura. Por isso o laço não aparece no mapa em escala real, e os painéis 2 e 3 da figura são um esquema ampliado. O `make_valid` separa o laço em outra peça e mantém a área do município, que é de 608,3 km². Sem essa correção, a dissolução dos municípios do CE e do MT em estados falhava com `TopologyException: side location conflict`.

**Join por atributo.** As tabelas do SIDRA e a malha foram ligadas pelo código do IBGE de 7 dígitos, tratado como texto. Houve 5.570 correspondências e nenhum registro sem par. Não foi preciso geocodificar, porque não há endereços: os dados já vêm por município.

**Limpeza dos símbolos do SIDRA.** O “-” é zero absoluto e foi convertido em 0 (947.464 células). Já “...”, “..” e “X” significam dado inexistente ou sigiloso e viraram ausente (278.914 células).

**Índice de vulnerabilidade (IVUL).** É a média de dois indicadores do Censo 2022, cada um levado à escala de 0 a 1 pelo método máximo-mínimo:
- o % de moradores com renda per capita de até 1/4 de salário mínimo ou sem renda;
- a renda mediana per capita, invertida (1 − valor), para que mais renda signifique menos vulnerabilidade.

**Tipologia.** O município é de commodities se soja, milho, algodão e cana somam 50% ou mais do valor da produção. É de alimentos da mesa se esses alimentos somam 50% ou mais. Os demais são mistos.

**Índice de Shannon.** Mede o quanto a produção é diversificada: H = −Σ pᵢ·ln(pᵢ), em que pᵢ é a fatia de cada produto no valor total. Fica em 0 quando há um único produto e cresce com o número de produtos e com o equilíbrio entre eles.

**Vizinhança rainha (queen).** Dois municípios são vizinhos se compartilham ao menos um ponto da borda, mesmo que só um vértice. Na vizinhança torre (rook), é preciso compartilhar um trecho de borda. A média foi de 5,9 vizinhos. As 2 ilhas sem vizinho foram ligadas ao município mais próximo (k = 1). A matriz é padronizada por linha, então o “lag” espacial é a média dos vizinhos. Como essa matriz depende só de quem toca quem, o SRC não altera o resultado.

**I de Moran global.** Mede se valores parecidos ficam perto uns dos outros:
- perto de +1: aglomeração;
- perto de 0: padrão aleatório;
- negativo: vizinhos opostos.

No bivariado, compara-se o % de commodities de cada município com a vulnerabilidade média dos vizinhos dele.

**Permutações e p-valor.** Os valores são embaralhados 999 vezes entre os municípios, e conta-se quantas vezes o acaso gera um I tão extremo quanto o real. O menor p possível é 1/(999+1) = 0,001. Por isso todos os resultados globais aparecem com p = 0,001.

**LISA bivariado.** É o Moran calculado município a município. Cada município significativo (p < 0,05) recebe um rótulo:
- **Alto-Alto:** muita commodity no município e vizinhos com vulnerabilidade alta;
- **Baixo-Baixo:** pouca commodity e vizinhos pouco vulneráveis;
- **Alto-Baixo:** muita commodity e vizinhos pouco vulneráveis;
- **Baixo-Alto:** pouca commodity e vizinhos vulneráveis.

Atenção: o segundo termo é a vulnerabilidade dos **vizinhos**, não a do próprio município.

**Spearman.** É uma correlação por postos, que mede se uma variável sobe quando a outra sobe, sem exigir relação linear. Usamos Spearman porque o % de commodities é muito assimétrico, com muitos municípios perto de 0% e muitos perto de 100%.

## 4. O que cada script faz

| Script | Faz |
|---|---|
| 00_download_malha.py | Baixa a malha municipal e os metadados da PAM pela API do IBGE |
| 01_download_pam.py | Baixa o valor da produção dos 86 produtos da PAM, de 2023 a 2025 (cerca de 2 min) |
| 02_download_ppm_censo.py | Baixa leite e ovos (PPM) e a renda e a população (Censo 2022) |
| 03_preparacao.py | Limpa, calcula os indicadores, valida e corrige a topologia, calcula a área geodésica e faz o join |
| 04_analise_espacial.py | Monta a vizinhança, calcula o Moran e o LISA, compara os grupos, testa o Shannon e gera os mapas e as tabelas |
| 05_figura_topologia.py | Gera a figura de Barbalha e testa a dissolução com e sem correção |
| 06_projeto_qgis.py | Monta o projeto QGIS `04_outputs/celeiro_do_mundo.qgz`, com o LISA estilizado e caminhos relativos |

## 5. Perguntas prováveis e como responder

**“Por que vocês trocaram a projeção?”** O professor recomendou o SIRGAS 2000 geográfico (EPSG:4674) por reprodutibilidade, já que é o sistema em que o IBGE publica. Calculamos a área de forma geodésica, e ela praticamente não mudou. O Moran e o LISA também não mudaram, porque usam vizinhança e não distância.

**“O Moran bivariado é negativo. Então onde está o paradoxo?”** Na média nacional, mais commodity anda com menos vulnerabilidade. O paradoxo é local: 264 municípios fogem dessa regra, e 240 deles estão no Nordeste, em três blocos: soja e milho no Maranhão e no Piauí, cana em Pernambuco, Alagoas e Paraíba, e milho no agreste da Bahia e de Sergipe. Além disso, o valor produzido é 11 vezes maior, mas a vulnerabilidade é só 22% menor. É o “paradoxo estrutural” Norte-Sul que o professor mencionou: o mesmo modelo produtivo convive com resultados opostos conforme a região.

**“A diversificação não protege?”** No nosso teste, não: o Spearman foi de 0,045, e a vulnerabilidade média por quartil de diversificação oscila entre 0,43 e 0,48, sem tendência. Isso não prova que diversificar seja inútil. Muitos municípios de alimentos da mesa praticam agricultura de subsistência em regiões pobres, e a pecuária de corte não aparece na conta.

**“E a pecuária?”** A PAM só cobre lavouras, e a PPM traz leite e ovos, mas não o valor do boi abatido. Por isso, um município pecuarista com uma pequena roça pode cair no grupo de alimentos da mesa. Está nas limitações, e o próximo passo é usar o rebanho bovino como controle.

**“A H3 falava em Matopiba e Norte. Ela se confirma?”** Os aglomerados existem e são significativos, então sim. Mas 240 dos 264 estão no Nordeste e só 19 no Norte. Para afirmar que é exatamente o Matopiba, falta sobrepor a delimitação oficial, que está nos próximos passos.

**“O log diz que a malha veio em EPSG:4326. Vocês não reprojetaram?”** Todo GeoJSON é lido como WGS 84 (EPSG:4326) por padrão, porque o arquivo não declara o sistema. As coordenadas do IBGE já estão em SIRGAS 2000, então o script só declara o sistema certo (`set_crs("EPSG:4674")`), sem transformar nada. Na prática, SIRGAS 2000 e WGS 84 diferem em poucos centímetros.

**“O I de Moran vai mesmo de −1 a +1?”** Aproximadamente. Na prática fica nessa faixa, mas não é um limite matemático exato como o da correlação de Pearson. Para gestores, a simplificação basta.

**“Por que milho é commodity?”** A maior parte do milho vira ração e exportação, e não comida para a população local. A decisão foi declarada desde a Entrega 1.

**“Por que renda e não fome?”** Não existe dado de fome por município: a PNAD só sai por região. Usar a renda como aproximação segue a lógica de Pereira et al. e de Bezerra et al.

**“Por que não usaram CadÚnico ou SISVAN?”** Exigem download manual em painéis do governo, e o professor orientou que o Censo 2022 já sustenta a discussão.

**“Isso prova que a soja causa pobreza?”** Não. É associação espacial, não causa. A leitura correta é que, nesses lugares, a riqueza agrícola não está resolvendo a vulnerabilidade.

**“Com 5.535 testes a 5%, alguns Alto-Alto não podem ser falso positivo?”** Sim, esse é o problema das comparações múltiplas. Uma correção como a de Bonferroni ou a FDR reduziria o número de municípios significativos. Mesmo assim, os blocos grandes do Maranhão e do Piauí são contínuos e não somem. Vale citar como refinamento possível.

**“Por que média de 2023 a 2025?”** Para suavizar quebras de safra, como seca ou preço baixo, que distorceriam um ano isolado.

**“Por que 35 municípios ficaram de fora?”** Não têm nenhuma produção agrícola registrada na PAM, como capitais e cidades muito urbanas. Sem valor de produção, o % de commodities não existe.

**“O que é MAUP?”** É o problema da unidade de área modificável: o resultado depende da divisão do território. Com microrregiões no lugar de municípios, os aglomerados poderiam mudar.

**“Por que make_valid e não buffer(0)?”** O `buffer(0)` também corrige, mas pode apagar partes do polígono em silêncio. O `make_valid` preserva toda a área e separa o laço em outra peça.

## 6. Arquivos desta pasta

- `roteiro_de_estudo.md`: este roteiro.
- O deck é editado no Claude, onde está o link. Para entregar, baixe em PDF ou PowerPoint pelo botão de exportar e salve nesta pasta.

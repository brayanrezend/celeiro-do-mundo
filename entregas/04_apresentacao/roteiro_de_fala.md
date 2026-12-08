# Roteiro de fala: Celeiro do mundo, prato vazio

Apresentação de 10/12. São 14 slides e 20 minutos, divididos em 4 partes de cerca de 5 minutos.

**Como usar:**
- O texto abaixo é a fala de cada parte. Não precisa decorar palavra por palavra: entenda a ideia de cada parágrafo e fale do seu jeito.
- Os trechos em **negrito** são o que não pode faltar.
- No fim de cada parte há uma frase de passagem para o próximo colega.
- As perguntas prováveis, com as respostas, estão em `roteiro_de_estudo.md`.

Lembrete: o público imaginado é de gestores públicos, não de técnicos. Toda vez que aparecer um termo técnico (Moran, LISA, SRC), diga em seguida o que ele significa na prática.

| Parte | Slides | Tempo | Apresentador |
|---|---|---|---|
| 1. O problema | 1 a 4 | 4min30 | [nome] |
| 2. Os dados | 5 a 7 | 5 min | [nome] |
| 3. Método e resultado nacional | 8 a 10 | 5 min | [nome] |
| 4. O paradoxo e o que fazer | 11 a 14 | 5min30 | [nome] |

---

## Parte 1: O problema (slides 1 a 4, 4min30)

### Slide 1: Capa (30 s)

> Boa noite. Nós somos o grupo do trabalho “Celeiro do mundo, prato vazio”. O título resume a pergunta que nos guiou: **o Brasil produz muito alimento, mas isso garante que a população que vive onde ele é produzido coma bem?** A apresentação foi pensada para gestores públicos: vamos mostrar mais mapas do que fórmulas e, no final, o que dá para fazer com o resultado.

### Slide 2: Problema e motivação (1min30)

> Começando pelo problema. Segundo a PNAD Contínua do IBGE, em 2024, **24,2% dos domicílios brasileiros tinham algum grau de insegurança alimentar**, ou seja, um em cada quatro lares. E 3,2% estavam em insegurança grave, que é passar fome de fato: são cerca de 2,5 milhões de lares.
>
> Dois números chamam atenção. Primeiro, **a insegurança grave é maior no campo, com 4,6%, do que nas cidades, com 3,0%**. É justamente no campo que a comida é produzida, e é daí que vem a nossa pergunta. Segundo, a desigualdade regional: 6,3% no Norte e 4,8% no Nordeste, contra 1,7% no Sul.
>
> E aqui está o problema prático para o gestor: **o IBGE só divulga esse dado para o Brasil e para as grandes regiões.** Um prefeito ou secretário estadual não sabe onde, dentro da sua região, o problema se concentra. O nosso trabalho tenta montar esse mapa, município por município, com dados que já existem.

### Slide 3: Pergunta de pesquisa (1 min)

> A pergunta que fizemos foi esta: **municípios especializados em commodities agrícolas têm menor vulnerabilidade alimentar do que os que produzem alimentos da mesa?**
>
> Por commodities entendemos soja, milho, algodão e cana: produtos de exportação, que geram muito valor, mas cuja produção sai do território. Por alimentos da mesa, arroz, feijão, mandioca, hortaliças, frutas, leite e ovos, num total de 44 produtos, em geral da agricultura familiar.
>
> Testamos três hipóteses:
> - **H1:** as commodities trazem muito dinheiro por habitante, mas não reduzem a vulnerabilidade na mesma proporção.
> - **H2:** quem produz de forma mais diversificada é menos vulnerável.
> - **H3:** existem aglomerados de municípios onde muita commodity convive com muita pobreza.

### Slide 4: Estado da arte (1min30)

> Antes de começar, olhamos o que já foi estudado. Destacamos três trabalhos, que usam a mesma família de técnicas que nós.
>
> Lobo, em 2019, numa dissertação do IPEA, estudou os 337 municípios do Matopiba, a fronteira agrícola entre Maranhão, Tocantins, Piauí e Bahia. Ela mostrou que **soja, milho e algodão dividiram a região em “duas realidades”**, uma rica e dinâmica e outra pouco desenvolvida, e que a relação com o IDH foi fraca.
>
> Pereira e colegas criaram um índice de vulnerabilidade alimentar para os 1.794 municípios do Nordeste. Encontraram **bolsões vulneráveis cercados por municípios ricos do Matopiba**.
>
> Bezerra e colegas, na escala dos estados, mostraram que a insegurança alimentar acompanha a pobreza e a vulnerabilidade de renda.
>
> Os três apontam na mesma direção: **riqueza agrícola não vira, sozinha, segurança alimentar.** Mas existe uma lacuna: **nenhum deles separa commodities de alimentos da mesa, e nenhum cobre todos os municípios do país.** É isso que o nosso trabalho faz.

**Passagem:** “Para responder a essa pergunta precisamos de dados por município. O [nome] vai mostrar quais usamos e como preparamos.”

---

## Parte 2: Os dados (slides 5 a 7, 5 min)

### Slide 5: Dados (1min30)

> Usamos **só dados abertos do IBGE, todos por município e todos baixados por API**, sem nenhum download manual. São quatro bases:
> - **A Produção Agrícola Municipal (PAM)**, com o valor em reais de 86 lavouras. Usamos a média de 2023 a 2025 para não depender de uma safra boa ou ruim.
> - **A Pesquisa da Pecuária Municipal (PPM)**, de onde vêm o leite e os ovos, que contam como alimentos da mesa.
> - **O Censo 2022**, com a renda dos moradores e a população. É daí que sai o nosso índice de vulnerabilidade.
> - **A malha municipal**, que são os contornos dos 5.570 municípios. É ela que transforma uma tabela em mapa.
>
> Cada base tem uma limitação, que está na tabela. A principal, que o professor nos pediu para destacar, é que **a PAM e a PPM não trazem o valor do boi de corte**. Voltamos a isso nas limitações.

### Slide 6: Preparação (2 min)

> A preparação teve quatro passos.
>
> **Primeiro, a limpeza.** O IBGE usa símbolos nas tabelas: o traço quer dizer zero de verdade, e reticências ou “X” querem dizer que o dado não existe ou é sigiloso. Tratamos os dois casos separadamente: **947 mil células viraram zero e 279 mil ficaram vazias.** Se confundíssemos os dois, o resultado mudaria.
>
> **Segundo, o sistema de coordenadas.** Seguindo a orientação do professor, **deixamos tudo em SIRGAS 2000 geográfico, o EPSG:4674**, que é o sistema oficial do Brasil e o mesmo em que o IBGE publica a malha. Assim, qualquer pessoa que baixar os dados chega ao mesmo resultado, sem precisar escolher uma projeção. A área foi calculada direto sobre o elipsoide e deu **8.497.221 km²**, praticamente a área oficial do país.
>
> **Terceiro, a geocodificação.** Aqui não foi preciso, porque não temos endereços: todas as bases já vêm por município.
>
> **Quarto, a integração.** Unimos todas as tabelas à malha pelo código do município do IBGE: **5.570 de 5.570, sem nenhum município sem par.** Depois montamos a matriz de vizinhança, que diz quem faz divisa com quem, com cerca de 6 vizinhos em média. Ela é a base de toda a análise espacial.

### Slide 7: Integridade topológica (1min30)

> Neste ponto encontramos algo que o professor pediu para mostrarmos. O contorno de cada município é uma linha fechada, desenhada ponto a ponto, e **ele só é válido se a linha não cruzar a si mesma.** Testamos os 5.570 municípios e **três falharam: Barbalha, no Ceará, Nhamundá, no Amazonas, e Juína, em Mato Grosso.**
>
> Na figura, à esquerda, está Barbalha. O defeito fica no círculo vermelho e é minúsculo: um laço de 278 metros de comprimento e meio metro de largura. No meio está um esquema ampliado: a linha desce do ponto 1 ao 2, volta para oeste até o 3 e retorna ao 4 passando por cima de si mesma. Forma-se um laço, e o computador não sabe se ele fica dentro ou fora do município.
>
> Parece um detalhe, mas **quando tentamos juntar os municípios do Ceará e de Mato Grosso para desenhar os estados, o programa travou com erro.** A correção é uma função chamada `make_valid`, à direita: ela separa o laço numa peça à parte, e a área do município não muda.
>
> A mensagem para o gestor é que **até dado oficial precisa ser validado antes de ser usado.**

**Passagem:** “Com os dados limpos e validados, o [nome] vai explicar como fizemos a análise e o primeiro resultado.”

---

## Parte 3: Método e resultado nacional (slides 8 a 10, 5 min)

### Slide 8: Metodologia (2 min)

> A técnica que usamos se chama análise exploratória de dados espaciais. Ela tem quatro passos.
>
> **Medir.** Para cada município, calculamos dois números. O primeiro é que fatia do valor agrícola vem de commodities. O segundo é um índice de vulnerabilidade de 0 a 1, que junta dois dados de renda do Censo 2022: o percentual de moradores que vivem com até um quarto de salário mínimo e a renda mediana. 1 é o município mais vulnerável do país.
>
> **Mapear.** Antes de calcular qualquer coisa, olhamos os mapas.
>
> **I de Moran.** É um número que responde a uma pergunta simples: **municípios vizinhos se parecem?** Perto de 1 quer dizer que valores parecidos ficam juntos; perto de zero, que o padrão é aleatório. Na versão bivariada, comparamos as commodities de um município com a vulnerabilidade dos vizinhos dele.
>
> **LISA.** É o mesmo Moran, só que calculado município a município, e **mostra onde estão os aglomerados.** Para garantir que o padrão não é sorte, embaralhamos os dados 999 vezes e só ficamos com o que foge do acaso.
>
> Para as hipóteses H1 e H2, também comparamos três grupos de municípios: de commodities, de alimentos da mesa e mistos. E medimos a diversificação com o índice de Shannon.

### Slide 9: Os dois mapas (1 min)

> Este é o primeiro resultado, só olhando. À esquerda, em verde, onde a agricultura é dominada por commodities: Centro-Oeste, Sul e a fronteira agrícola do Matopiba. À direita, em vermelho, onde a população é mais vulnerável: Norte e Nordeste.
>
> **Um mapa é quase o negativo do outro.** E o I de Moran confirma que não é impressão: **0,79 para as commodities e 0,88 para a vulnerabilidade.** As duas coisas têm região: nem a produção nem a pobreza estão espalhadas ao acaso.

### Slide 10: A relação no país (2 min)

> Agora cruzando as duas coisas. No gráfico, cada ponto é um município. A reta desce: **na média do Brasil, mais commodity anda junto com menos vulnerabilidade.** O Moran bivariado é negativo, de −0,32.
>
> A tabela mostra os três grupos. Os municípios de commodities produzem, em mediana, **18,8 mil reais por habitante por ano**; os de alimentos da mesa, **1,7 mil**. E os de alimentos da mesa são os mais vulneráveis.
>
> O que isso diz das hipóteses:
> - **H1 se confirma em parte.** As commodities estão, sim, associadas a menos vulnerabilidade. Mas **a riqueza gerada é 11 vezes maior, e a vulnerabilidade é só 22% menor.** Muito dinheiro produzido para pouco efeito na renda de quem mora ali.
> - **H2 não se confirma.** A diversificação não tem relação com a vulnerabilidade: a correlação é praticamente zero, 0,045. No Brasil, “alimentos da mesa” muitas vezes é agricultura de subsistência em região pobre.
>
> Mas a média nacional esconde uma parte importante da história.

**Passagem:** “E essa parte escondida está no próximo mapa. O [nome] vai mostrar onde a regra quebra.”

---

## Parte 4: O paradoxo e o que fazer (slides 11 a 14, 5min30)

### Slide 11: O paradoxo tem endereço (2 min)

> Este é o resultado mais importante do trabalho. Na média, commodity anda com menos vulnerabilidade, mas o LISA mostra onde essa regra quebra. **Em vermelho estão 264 municípios que produzem muita commodity e estão cercados de municípios vulneráveis.** E 240 deles têm menos de 50 mil habitantes: são cidades pequenas, onde a produção local deveria pesar mais na vida das pessoas.
>
> Eles formam três blocos, cada um com uma commodity:
> - **Soja e milho, no Maranhão e no Piauí.** Um exemplo é Buriti, no Maranhão: 97% do valor agrícola vem de commodities, e mais da metade dos moradores vive com até um quarto de salário mínimo.
> - **Cana-de-açúcar, na zona da mata de Pernambuco, Alagoas e Paraíba.**
> - **Milho, no agreste da Bahia e de Sergipe.**
>
> A H3 se confirma, com um ajuste honesto: esperávamos esses aglomerados também no Norte, mas **240 dos 264 estão no Nordeste.**
>
> E o mapa mostra o contraste com o restante do país. No Sul, no Sudeste e no Centro-Oeste, em laranja, muita commodity convive com pouca vulnerabilidade. **É o paradoxo estrutural: o mesmo modelo produtivo tem efeitos opostos conforme a região.**

### Slide 12: Implicações para políticas públicas (2 min)

> O que isso significa para quem toma decisão?
>
> **O que aprendemos:** o agronegócio exportador, sozinho, não garante que a população local saia da vulnerabilidade. Riqueza produzida não é renda distribuída.
>
> **Por que importa:** o estudo transforma um dado que só existia por região numa **lista de 264 municípios onde agir primeiro.** Com orçamento limitado, focalizar é essencial.
>
> **O que o gestor pode fazer:**
> - **Focalizar.** Priorizar esses municípios na busca ativa do Cadastro Único e nos programas de segurança alimentar.
> - **Comprar local.** Programas como o PAA e o PNAE, que é a merenda escolar, compram da agricultura familiar. Direcionar essas compras para a fronteira agrícola ajuda a renda a ficar no município.
> - **Monitorar.** Todo o processo é automático e usa dados abertos, então pode virar um painel que se atualiza a cada nova PAM e a cada Censo.
>
> Um cuidado importante: **é associação, não causa.** Não estamos dizendo que a soja causa pobreza, e sim que, nesses lugares, ela não está resolvendo o problema.

### Slide 13: Limitações e próximos passos (1 min)

> Todo estudo tem limites, e os nossos são quatro:
> 1. **Não existe dado de fome por município.** Usamos a renda do Censo como aproximação.
> 2. **A pecuária de corte ficou fora da conta**, porque o IBGE não publica o valor do boi abatido por município nessas pesquisas. Um município que vive de gado, com uma pequena roça de mandioca, pode aparecer como “alimentos da mesa”.
> 3. **Associação não é causa.**
> 4. **Os resultados valem para a escala municipal.** Com outra divisão do território, os aglomerados poderiam mudar.
>
> Como próximos passos, queremos:
> - repetir a análise dentro de cada região;
> - sobrepor a delimitação oficial do Matopiba;
> - usar o rebanho bovino para corrigir a classificação dos municípios pecuaristas.

### Slide 14: Reprodutibilidade (30 s)

> Por fim, todo o trabalho pode ser refeito por qualquer pessoa. A pasta segue a estrutura pedida: dados brutos, dados processados, scripts e resultados. **São 7 scripts em Python que vão do download no IBGE até os mapas**, além de um projeto do QGIS que já abre com as camadas coloridas. Está tudo no GitHub.
>
> Obrigado. Ficamos à disposição para perguntas.

---

## Dicas para o ensaio

- **Cronometre cada parte.** Se passar de 5min30, corte detalhes, não slides. Os números em negrito ficam.
- **Na hora das perguntas**, quem apresentou a parte responde primeiro. Se travar, o próximo complementa.
- **Três perguntas quase certas:**
  - por que trocamos a projeção;
  - por que o Moran é negativo se falamos em paradoxo;
  - a pecuária de corte.

  As respostas estão em `roteiro_de_estudo.md`, seção 5.
- **Aponte para o mapa enquanto fala.** No slide 11, mostre com a mão o Maranhão, a zona da mata e o agreste.

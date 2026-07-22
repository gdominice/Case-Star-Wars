# Teste técnico — Engenharia de Dados (estágio)

## Cenário

A área de **Licenciamento & Produtos** está avaliando lançar uma nova linha
de produtos (action figures, pôsteres, canecas, réplicas...) baseada em
personagens de Star Wars. Antes de decidir quais personagens priorizar, um
**analista de BI** vai montar um dashboard para a diretoria cruzando três
coisas:

1. Quão relevante o personagem é no universo Star Wars (em quantos filmes
   aparece, quantas naves diferentes pilota).
2. Dados cadastrais do personagem (planeta natal, espécie, gênero).
3. O desempenho comercial já registrado internamente para produtos
   existentes desses personagens — vindo de uma planilha de vendas
   exportada manualmente de outro sistema (e, como toda exportação manual,
   cheia de inconsistências).

O analista de BI **não vai tratar dado nenhum**: ele só vai plugar a tabela
final numa ferramenta de BI (Power BI, Looker, Tableau, tanto faz) e montar
os gráficos. **O seu trabalho é entregar essa tabela pronta, na camada
gold.**

Para chegar lá, você vai construir um pequeno **data lake em camadas
(bronze → silver → gold)**, em Python, que:

1. Ingere as duas planilhas fornecidas.
2. Ingere dados da [SWAPI](https://swapi.dev/documentation) (API pública de
   Star Wars) para enriquecer cada personagem.
3. Cruza as três fontes, tratando os problemas de qualidade das planilhas.
4. Entrega, na gold, a tabela que o analista de BI vai usar no dashboard.

Pode usar IA para ajudar a escrever o código. Na entrevista técnica você vai
explicar as decisões que tomou — então entenda o que o código faz, não só
que ele roda.

## Fontes de dados

- **Planilha 1 — `personagens_solicitados.csv`** (já está nesta pasta).
  Colunas: `id, nome_personagem, solicitado_por, prioridade, observacao`.
  Lista de personagens de interesse, preenchida manualmente.
- **Planilha 2 — `vendas_produtos.csv`** (já está nesta pasta). Colunas:
  `id, nome_personagem, produto, unidades_vendidas, receita_reais,
  mes_referencia`. Vendas de produtos já existentes, exportadas de um
  sistema interno. Assim como a planilha 1, tem nomes de personagens
  inconsistentes (não necessariamente os mesmos problemas) e valores
  numéricos/datas em formatos variados.
- **API — SWAPI**: use `https://swapi.dev/api/people/?search=<nome>` para
  buscar um personagem pelo nome. A resposta de cada personagem traz
  `homeworld`, `species`, `films` e `starships` como **URLs** para outros
  recursos da própria API — você vai precisar buscar essas URLs para saber,
  por exemplo, o nome do planeta ou o título de um filme (ex.:
  `https://swapi.dev/api/planets/1/`, `https://swapi.dev/api/films/1/`,
  `https://swapi.dev/api/starships/12/`).

## O que construir

Estruture o projeto em pastas por camada (`bronze/`, `silver/`, `gold/`).

### Bronze — dados crus

- Salve as duas planilhas e as respostas da API **exatamente como vieram**,
  sem limpar nem transformar nada (a resposta da API pode ser salva como
  JSON).
- Adicione metadados de ingestão (de onde veio, quando foi buscado).
- Rodar a ingestão de novo não deve corromper nem duplicar o que já foi
  salvo.

### Silver — dados limpos e cruzados

- Trate os problemas de qualidade de **ambas** as planilhas (duplicatas,
  espaços, maiúsculas/minúsculas, digitação, números e datas em formatos
  diferentes) — decida um critério e aplique de forma consistente.
- Cruze cada nome de personagem com o registro correspondente na SWAPI
  (planeta natal, espécie, gênero, filmes, naves).
- Cruze também a planilha de vendas com os mesmos personagens — pelo nome,
  reaproveitando o mesmo critério de normalização usado no passo anterior.
- Decida o que fazer com nomes que **não são encontrados** (seja na SWAPI,
  seja entre os dois arquivos). Não precisa acertar 100% dos nomes com erro
  de digitação, mas registre e justifique o que fez com o que não bateu.
- Resultado: uma tabela por personagem, já enriquecida (nome, altura,
  massa, gênero, planeta natal, espécie, quantidade de filmes, quantidade
  de naves distintas que pilota, e as vendas associadas a ele).

### Gold — a tabela para o dashboard

Este é o entregável principal: uma tabela **pronta para um analista de BI
plugar direto numa ferramenta de dashboard**, sem precisar tratar mais
nada. Pensando nisso:

- **Grão**: uma linha por personagem (dos que foram encontrados na SWAPI).
- **Colunas sugeridas**: nome, planeta natal, espécie, gênero, altura,
  massa, quantidade de filmes, quantidade de naves distintas, unidades
  vendidas (total) e receita total — mais o que você achar relevante para
  responder "em quais personagens vale a pena investir".
- **Tipos corretos**: números como número (não `"R$ 1.234,56"` como
  texto), datas em formato consistente. Pense em quem vai abrir isso numa
  ferramenta de BI, não em outro script Python.
- **Sem dado ausente ambíguo**: decida e documente o que significa "sem
  vendas" (zero? célula vazia?) — e seja consistente.
- Como bônus (não obrigatório), agregações prontas (contagem por planeta,
  por espécie, por gênero) e um resumo de qualidade (quantos personagens
  foram solicitados, encontrados, não encontrados, duplicatas removidas)
  ajudam bastante o analista, mas a tabela principal acima é o que importa.

## Restrições

- Python. Bibliotecas são livres (pandas, requests, ou só stdlib) — você vai
  justificar sua escolha na entrevista.
- Rodar o pipeline mais de uma vez não pode duplicar dados nem quebrar.
- Organize em pastas por camada, com um código razoavelmente legível.

## Entrega

- Código-fonte.
- As pastas `bronze/`, `silver/` e `gold/` já geradas (rodou o pipeline
  pelo menos uma vez).


## Na entrevista

Leve o código. Vamos conversar sobre as decisões que você tomou em cada
camada. Não existe "resposta certa" única; o que importa é você
entender e defender o que construiu.

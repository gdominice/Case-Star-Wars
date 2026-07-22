# Case Técnico - Engenharia de Dados (Star Wars)

Pipeline em camadas (bronze -> silver -> gold) que cruza a planilha de
personagens solicitados, a planilha de vendas e a SWAPI (API pública de
Star Wars), pra entregar uma tabela pronta pra dashboard de priorização de
personagens.

## Visão Geral do Pipeline (Fluxograma)

![Fluxograma do Pipeline](Fluxograma.jpeg)

## Estrutura de pastas

```
data/
  bronze/
    personagens_solicitados.csv
    vendas_produtos.csv
    swapi/
      pessoas/
      planetas/
      especies/
      filmes/
      naves/

  silver/
    solicitacoes_limpas.csv
    vendas_limpas.csv
    personagens_enriquecidos.csv
    personagens_com_vendas.csv

  gold/
    personagens_gold.csv
    agregacao_por_planeta.csv
    agregacao_por_especie.csv
    agregacao_por_genero.csv
    resumo_qualidade.csv

src/
  00_ingestao_bronze.py
  01_limpeza_personagens.py
  02_limpeza_vendas.py
  03_ingestao_swapi_bronze.py
  04_cruzamento_swapi.py
  05_cruzamento_vendas.py
  06_gold.py
```

## Como rodar

De dentro da pasta src/, nessa ordem:

```
python 00_ingestao_bronze.py
python 01_limpeza_personagens.py
python 02_limpeza_vendas.py
python 03_ingestao_swapi_bronze.py
python 04_cruzamento_swapi.py
python 05_cruzamento_vendas.py
python 06_gold.py
```

Pode rodar quantas vezes quiser sem duplicar nada - os scripts checam o que
já existe antes de gravar de novo.

## Principais decisões

**Bronze**: só salvo o dado cru + data de quando peguei, sem tratar nada.
Na SWAPI, cada personagem e cada recurso (planeta, espécie, filme, nave) fica
salvo em arquivo próprio, e só busco de novo se ainda não tiver salvo.

**Silver**: aqui entram as etapas de limpeza e cruzamento, uma por parte:

**Personagens solicitados**: corrigi espaço/caixa/digitação, tirei linha sem
nome e tirei duplicata (mantendo a primeira que aparece).

**Vendas**: problema era outro - espaço/caixa no nome, valor por extenso
("cem"), valor negativo (virou nulo), moeda em 3 formatos diferentes, data em
3 formatos diferentes. Padronizei tudo. Duplicata aqui só conta se a linha
inteira for igual, porque o mesmo personagem pode ter várias vendas legítimas.

**Cruzamento com SWAPI**: 4 dos 16 personagens não existem na base porque a
SWAPI só cobre os 6 filmes clássicos (Rey Skywalker, Ahsoka Tano, Din Djarin
e Grogu são de conteúdo mais recente). Quando a espécie vinha vazia, assumi
"Human", que é a própria convenção da SWAPI.

**Cruzamento com vendas**: o Kylo Ren tem venda registrada mas não estava nos
16 solicitados, então nunca foi buscado na SWAPI. Decidi manter ele na tabela
(esconder receita real não fazia sentido), com os campos da SWAPI vazios e
uma coluna "encontrado_na_swapi" pra sinalizar isso. "Sem venda" virou 0, não
célula vazia.

**Gold**: garanti que os números tão como número mesmo, renomeei colunas,
ordenei por receita. Como bônus, gerei contagem por planeta/espécie/gênero e
um resumo mostrando quantos personagens foram pedidos, achados na SWAPI, não
achados, e quantos vieram só de vendas.

## Ferramentas

Python + pandas (mesma lógica de TRIM, GROUP BY e JOIN do SQL) e requests
pra consumir a SWAPI.

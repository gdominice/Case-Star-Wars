import pandas as pd
import requests
import json
import os
import time
from datetime import datetime

CAMINHO_PERSONAGENS_SILVER = "../data/silver/solicitacoes_limpas.csv"
PASTA_BRONZE_SWAPI = "../data/bronze/swapi"

PASTAS = {
    "pessoas": os.path.join(PASTA_BRONZE_SWAPI, "pessoas"),
    "planetas": os.path.join(PASTA_BRONZE_SWAPI, "planetas"),
    "especies": os.path.join(PASTA_BRONZE_SWAPI, "especies"),
    "filmes": os.path.join(PASTA_BRONZE_SWAPI, "filmes"),
    "naves": os.path.join(PASTA_BRONZE_SWAPI, "naves"),
}
for pasta in PASTAS.values():
    os.makedirs(pasta, exist_ok=True)

BASE_URL = "https://swapi.dev/api"


def nome_para_arquivo(nome):

    return nome.strip().lower().replace(" ", "_").replace("/", "-")


def url_para_id(url):

    return url.rstrip("/").split("/")[-1]


def salvar_json(caminho, conteudo):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(conteudo, f, ensure_ascii=False, indent=2)


def buscar_recurso_por_url(url, pasta_destino, prefixo):

    id_recurso = url_para_id(url)
    caminho_arquivo = os.path.join(pasta_destino, f"{prefixo}_{id_recurso}.json")

    if os.path.exists(caminho_arquivo):
        with open(caminho_arquivo, "r", encoding="utf-8") as f:
            return json.load(f)["resposta_api"]

    resposta = requests.get(url)
    dado = {
        "url_consultada": url,
        "data_ingestao": datetime.now().isoformat(),
        "status_code": resposta.status_code,
        "resposta_api": resposta.json() if resposta.status_code == 200 else None,
    }
    salvar_json(caminho_arquivo, dado)
    time.sleep(0.3) 
    return dado["resposta_api"]


def buscar_personagem(nome):

    nome_arquivo = nome_para_arquivo(nome)
    caminho_arquivo = os.path.join(PASTAS["pessoas"], f"{nome_arquivo}.json")

    if os.path.exists(caminho_arquivo):
        print(f"[CACHE] {nome} já foi buscado antes, reaproveitando.")
        with open(caminho_arquivo, "r", encoding="utf-8") as f:
            return json.load(f)

    url_busca = f"{BASE_URL}/people/?search={nome}"
    resposta = requests.get(url_busca)
    resultado_bruto = resposta.json() if resposta.status_code == 200 else None

    dado = {
        "personagem_buscado": nome,
        "url_consultada": url_busca,
        "data_ingestao": datetime.now().isoformat(),
        "status_code": resposta.status_code,
        "resposta_api": resultado_bruto,
    }
    salvar_json(caminho_arquivo, dado)
    time.sleep(0.3)
    print(f"[OK] {nome} buscado na SWAPI.")
    return dado


def ingerir_swapi():
    df = pd.read_csv(CAMINHO_PERSONAGENS_SILVER)
    nomes = df["nome_personagem"].dropna().unique()
    print(f"Total de personagens a buscar na SWAPI: {len(nomes)}\n")

    nao_encontrados = []

    for nome in nomes:
        dado_pessoa = buscar_personagem(nome)
        resultados = (dado_pessoa.get("resposta_api") or {}).get("results", [])

        if not resultados:
            print(f"  [NÃO ENCONTRADO] {nome} não teve resultado na SWAPI.")
            nao_encontrados.append(nome)
            continue

        pessoa = resultados[0]

        if pessoa.get("homeworld"):
            buscar_recurso_por_url(pessoa["homeworld"], PASTAS["planetas"], "planeta")

        for url_especie in pessoa.get("species", []):
            buscar_recurso_por_url(url_especie, PASTAS["especies"], "especie")

        for url_filme in pessoa.get("films", []):
            buscar_recurso_por_url(url_filme, PASTAS["filmes"], "filme")

        for url_nave in pessoa.get("starships", []):
            buscar_recurso_por_url(url_nave, PASTAS["naves"], "nave")

    print(f"\n[RESUMO] {len(nomes) - len(nao_encontrados)} de {len(nomes)} "
          f"personagens encontrados na SWAPI.")
    if nao_encontrados:
        print(f"[RESUMO] Não encontrados: {nao_encontrados}")


if __name__ == "__main__":
    ingerir_swapi()

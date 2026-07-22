import pandas as pd
import json
import os

PASTA_BRONZE_SWAPI = "../data/bronze/swapi"
PASTAS = {
    "pessoas": os.path.join(PASTA_BRONZE_SWAPI, "pessoas"),
    "planetas": os.path.join(PASTA_BRONZE_SWAPI, "planetas"),
    "especies": os.path.join(PASTA_BRONZE_SWAPI, "especies"),
}
CAMINHO_SILVER = "../data/silver/personagens_enriquecidos.csv"

os.makedirs(os.path.dirname(CAMINHO_SILVER), exist_ok=True)


def id_da_url(url):

    return url.rstrip("/").split("/")[-1]


def carregar_recurso_do_cache(url, pasta, prefixo):

    id_recurso = id_da_url(url)
    caminho = os.path.join(pasta, f"{prefixo}_{id_recurso}.json")
    if not os.path.exists(caminho):
        return None
    with open(caminho, "r", encoding="utf-8") as f:
        dado = json.load(f)
    return dado.get("resposta_api")


def limpar_numero_swapi(valor):

    if valor is None:
        return pd.NA
    texto = str(valor).strip()
    if texto.lower() in ("unknown", "n/a", ""):
        return pd.NA
    texto = texto.replace(",", "")
    try:
        return float(texto)
    except ValueError:
        return pd.NA


def montar_linha_personagem(nome_solicitado, pessoa):

    planeta_nome = pd.NA
    if pessoa.get("homeworld"):
        planeta = carregar_recurso_do_cache(
            pessoa["homeworld"], PASTAS["planetas"], "planeta"
        )
        if planeta:
            planeta_nome = planeta.get("name")

    urls_especies = pessoa.get("species", [])
    if not urls_especies:
        especie_nome = "Human" 
    else:
        nomes = []
        for url_especie in urls_especies:
            especie = carregar_recurso_do_cache(
                url_especie, PASTAS["especies"], "especie"
            )
            if especie:
                nomes.append(especie.get("name"))
        especie_nome = ", ".join(nomes) if nomes else pd.NA

    return {
        "nome_personagem": nome_solicitado,  
        "nome_swapi": pessoa.get("name"),  
        "altura_cm": limpar_numero_swapi(pessoa.get("height")),
        "massa_kg": limpar_numero_swapi(pessoa.get("mass")),
        "genero": pessoa.get("gender"),
        "planeta_natal": planeta_nome,
        "especie": especie_nome,
        "qtd_filmes": len(pessoa.get("films", [])),
        "qtd_naves_distintas": len(set(pessoa.get("starships", []))),
    }


def cruzar_swapi():
    linhas = []
    nao_encontrados = []

    arquivos_pessoas = sorted(os.listdir(PASTAS["pessoas"]))
    print(f"Arquivos de personagens na bronze: {len(arquivos_pessoas)}")

    for arquivo in arquivos_pessoas:
        caminho = os.path.join(PASTAS["pessoas"], arquivo)
        with open(caminho, "r", encoding="utf-8") as f:
            dado = json.load(f)

        nome_solicitado = dado.get("personagem_buscado")
        resultados = (dado.get("resposta_api") or {}).get("results", [])

        if not resultados:
            nao_encontrados.append(nome_solicitado)
            continue

        pessoa = resultados[0]
        linha = montar_linha_personagem(nome_solicitado, pessoa)
        linhas.append(linha)

    df_final = pd.DataFrame(linhas)

    print(f"\n[RESUMO] {len(df_final)} personagens enriquecidos com sucesso.")
    if nao_encontrados:
        print(f"[RESUMO] Não encontrados na SWAPI (não entram nesta tabela): "
              f"{nao_encontrados}")

    df_final.to_csv(CAMINHO_SILVER, index=False)
    print(f"\n[SUCESSO] Tabela salva em {CAMINHO_SILVER}")

    return df_final


if __name__ == "__main__":
    cruzar_swapi()

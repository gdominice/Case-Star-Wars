import pandas as pd
import os

CAMINHO_SOLICITADOS = "../data/silver/solicitacoes_limpas.csv"
CAMINHO_ENRIQUECIDOS = "../data/silver/personagens_enriquecidos.csv"
CAMINHO_COM_VENDAS = "../data/silver/personagens_com_vendas.csv"

PASTA_GOLD = "../data/gold"
os.makedirs(PASTA_GOLD, exist_ok=True)


def montar_tabela_gold():
    df = pd.read_csv(CAMINHO_COM_VENDAS)

    colunas_numericas = [
        "altura_cm", "massa_kg", "qtd_filmes", "qtd_naves_distintas",
        "unidades_vendidas_total", "receita_total", "qtd_vendas_registradas",
    ]
    for col in colunas_numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["receita_total"] = df["receita_total"].round(2)

    df_gold = df.rename(columns={
        "nome_personagem": "personagem",
        "nome_swapi": "nome_original_swapi",
        "unidades_vendidas_total": "unidades_vendidas",
        "receita_total": "receita_total_reais",
    })

    df_gold = df_gold.sort_values("receita_total_reais", ascending=False).reset_index(drop=True)

    caminho_saida = os.path.join(PASTA_GOLD, "personagens_gold.csv")
    df_gold.to_csv(caminho_saida, index=False)
    print(f"[SUCESSO] Tabela gold principal salva em {caminho_saida}")
    print(f"          {len(df_gold)} personagens, {len(df_gold.columns)} colunas.\n")

    return df_gold


def gerar_agregacoes(df_gold):

    agregacoes = {
        "agregacao_por_planeta": "planeta_natal",
        "agregacao_por_especie": "especie",
        "agregacao_por_genero": "genero",
    }

    for nome_arquivo, coluna in agregacoes.items():
        agrupado = (
            df_gold.dropna(subset=[coluna])
            .groupby(coluna)
            .size()
            .reset_index(name="qtd_personagens")
            .sort_values("qtd_personagens", ascending=False)
        )
        caminho = os.path.join(PASTA_GOLD, f"{nome_arquivo}.csv")
        agrupado.to_csv(caminho, index=False)
        print(f"[BÔNUS] {nome_arquivo}.csv salvo ({len(agrupado)} grupos).")


def gerar_resumo_qualidade(df_gold):

    total_solicitados = len(pd.read_csv(CAMINHO_SOLICITADOS))
    total_encontrados_swapi = len(pd.read_csv(CAMINHO_ENRIQUECIDOS))
    total_nao_encontrados_swapi = total_solicitados - total_encontrados_swapi
    total_vendas_sem_swapi = int((df_gold["encontrado_na_swapi"] == False).sum())
    total_gold = len(df_gold)

    resumo = pd.DataFrame([{
        "personagens_solicitados": total_solicitados,
        "encontrados_na_swapi": total_encontrados_swapi,
        "nao_encontrados_na_swapi": total_nao_encontrados_swapi,
        "personagens_com_venda_mas_sem_swapi": total_vendas_sem_swapi,
        "total_personagens_na_tabela_gold": total_gold,
    }])

    caminho = os.path.join(PASTA_GOLD, "resumo_qualidade.csv")
    resumo.to_csv(caminho, index=False)

    print(f"\n[BÔNUS] Resumo de qualidade salvo em {caminho}")
    print(resumo.to_string(index=False))


if __name__ == "__main__":
    df_gold = montar_tabela_gold()
    gerar_agregacoes(df_gold)
    gerar_resumo_qualidade(df_gold)
    print("\n[PIPELINE COMPLETO] Camada gold gerada com sucesso.")

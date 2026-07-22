import pandas as pd
import os

CAMINHO_PERSONAGENS = "../data/silver/personagens_enriquecidos.csv"
CAMINHO_VENDAS = "../data/silver/vendas_limpas.csv"
CAMINHO_SILVER = "../data/silver/personagens_com_vendas.csv"

os.makedirs(os.path.dirname(CAMINHO_SILVER), exist_ok=True)


def cruzar_vendas():
    df_personagens = pd.read_csv(CAMINHO_PERSONAGENS)
    df_vendas = pd.read_csv(CAMINHO_VENDAS)

    print(f"Personagens enriquecidos (SWAPI): {len(df_personagens)}")
    print(f"Linhas de venda (transações): {len(df_vendas)}")

    agregado = df_vendas.groupby("nome_personagem").agg(
        unidades_vendidas_total=("unidades_vendidas", "sum"),
        receita_total=("receita_reais", "sum"),
        qtd_vendas_registradas=("produto", "count"),
    ).reset_index()

    print(f"Personagens distintos com venda: {len(agregado)}")

    df_final = df_personagens.merge(
        agregado, on="nome_personagem", how="outer", indicator=True
    )

    vendas_sem_swapi = df_final[df_final["_merge"] == "right_only"]["nome_personagem"].tolist()
    if vendas_sem_swapi:
        print(f"\n[ATENÇÃO] Personagens com venda mas sem dado da SWAPI: {vendas_sem_swapi}")
        print("           (fora da lista de solicitados, ou fora da cobertura da SWAPI)")

    df_final["encontrado_na_swapi"] = df_final["_merge"] != "right_only"
    df_final = df_final.drop(columns=["_merge"])

    colunas_venda = ["unidades_vendidas_total", "receita_total", "qtd_vendas_registradas"]
    df_final[colunas_venda] = df_final[colunas_venda].fillna(0)

    print(f"\n[SUCESSO] Tabela final com {len(df_final)} personagens salva em {CAMINHO_SILVER}")
    df_final.to_csv(CAMINHO_SILVER, index=False)

    return df_final


if __name__ == "__main__":
    cruzar_vendas()

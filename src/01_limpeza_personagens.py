import pandas as pd
import os

CAMINHO_BRONZE = "../data/bronze/personagens_solicitados.csv"
CAMINHO_SILVER = "../data/silver/solicitacoes_limpas.csv"

os.makedirs(os.path.dirname(CAMINHO_SILVER), exist_ok=True)

MAPA_TYPOS = {
    "han sollo": "Han Solo",
    "leia organna": "Leia Organa",
    "chewbaca": "Chewbacca",
    "dart vader": "Darth Vader",
}


def limpar_personagens():
    df = pd.read_csv(CAMINHO_BRONZE)
    total_original = len(df)
    print(f"Total de linhas lidas da bronze: {total_original}")

    df["nome_personagem"] = df["nome_personagem"].astype(str).str.strip()

    df["nome_personagem"] = df["nome_personagem"].str.lower().replace(MAPA_TYPOS)

    df["nome_personagem"] = df["nome_personagem"].str.title()

    df["nome_personagem"] = df["nome_personagem"].replace({"Nan": pd.NA, "": pd.NA})

    df = df.dropna(subset=["nome_personagem"])
    total_sem_nulos = len(df)
    print(f"Linhas após remover nulos/vazios: {total_sem_nulos} "
          f"({total_original - total_sem_nulos} removidas)")

    df = df.drop_duplicates(subset=["nome_personagem"], keep="first")
    total_final = len(df)
    print(f"Linhas após remover duplicatas: {total_final} "
          f"({total_sem_nulos - total_final} duplicatas removidas)")

    df.to_csv(CAMINHO_SILVER, index=False)
    print(f"\n[SUCESSO] {total_final} personagens únicos salvos em {CAMINHO_SILVER}")

    return df

if __name__ == "__main__":
    limpar_personagens()

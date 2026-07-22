import pandas as pd
from datetime import datetime
import os

PASTA_RAW = "../data/raw"
PASTA_BRONZE = "../data/bronze"

ARQUIVOS = [
    {
        "origem": os.path.join(PASTA_RAW, "personagens_solicitados.csv"),
        "destino": os.path.join(PASTA_BRONZE, "personagens_solicitados.csv"),
        "nome_fonte": "planilha_personagens_solicitados",
    },
    {
        "origem": os.path.join(PASTA_RAW, "vendas_produtos.csv"),
        "destino": os.path.join(PASTA_BRONZE, "vendas_produtos.csv"),
        "nome_fonte": "planilha_vendas_produtos",
    },
]


def ingerir(origem, destino, nome_fonte):

    df = pd.read_csv(origem)

    if os.path.exists(destino):
        df_existente = pd.read_csv(destino)
        data_ingestao = df_existente["_data_ingestao"].iloc[0]
        print(f"[INFO] {destino} já existe. Mantendo data de ingestão original: {data_ingestao}")
    else:
        data_ingestao = datetime.now().isoformat()
        print(f"[INFO] Primeira ingestão de {origem}. Data registrada: {data_ingestao}")

    df["_fonte"] = nome_fonte
    df["_data_ingestao"] = data_ingestao

    df.to_csv(destino, index=False)
    print(f"[OK] {len(df)} linhas salvas em {destino}\n")

if __name__ == "__main__":
    for arquivo in ARQUIVOS:
        ingerir(arquivo["origem"], arquivo["destino"], arquivo["nome_fonte"])

    print("[SUCESSO] Ingestão bronze concluída para todos os arquivos.")

import pandas as pd
import re
import os

CAMINHO_BRONZE = "../data/bronze/vendas_produtos.csv"
CAMINHO_SILVER = "../data/silver/vendas_limpas.csv"

os.makedirs(os.path.dirname(CAMINHO_SILVER), exist_ok=True)

PALAVRAS_NUMERICAS = {
    "cem": "100",
}

MESES_PT = {
    "janeiro": "01", "fevereiro": "02", "marco": "03", "março": "03",
    "abril": "04", "maio": "05", "junho": "06", "julho": "07",
    "agosto": "08", "setembro": "09", "outubro": "10",
    "novembro": "11", "dezembro": "12",
}


def limpar_unidades(valor):
    """Converte unidades_vendidas para inteiro. Valores negativos ou
    não reconhecidos viram NaN (não fazem sentido como quantidade vendida)."""
    if pd.isna(valor):
        return pd.NA

    texto = str(valor).strip().lower()
    texto = PALAVRAS_NUMERICAS.get(texto, texto)

    try:
        numero = int(texto)
    except ValueError:
        return pd.NA 

    if numero < 0:
        return pd.NA 

    return numero


def limpar_receita(valor):
    if pd.isna(valor):
        return pd.NA

    texto = str(valor).strip().replace("R$", "").strip()

    if "," in texto:
        texto = texto.replace(".", "")
        texto = texto.replace(",", ".")

    try:
        return float(texto)
    except ValueError:
        return pd.NA


def limpar_mes(valor):
    if pd.isna(valor):
        return pd.NA

    texto = str(valor).strip()

    if re.match(r"^\d{4}-\d{2}$", texto):
        return texto

    m = re.match(r"^(\d{2})/(\d{4})$", texto)
    if m:
        mes, ano = m.groups()
        return f"{ano}-{mes}"

    m = re.match(r"^([A-Za-zçÇãÃ]+)/(\d{4})$", texto)
    if m:
        nome_mes, ano = m.groups()
        numero_mes = MESES_PT.get(nome_mes.lower())
        if numero_mes:
            return f"{ano}-{numero_mes}"

    return pd.NA


def limpar_vendas():
    df = pd.read_csv(CAMINHO_BRONZE)
    total_original = len(df)
    print(f"Total de linhas lidas da bronze: {total_original}")

    df["nome_personagem"] = df["nome_personagem"].astype(str).str.strip().str.title()
    df["nome_personagem"] = df["nome_personagem"].str.replace(r"\s+", " ", regex=True)

    df["produto"] = df["produto"].astype(str).str.strip()

    df["unidades_vendidas"] = df["unidades_vendidas"].apply(limpar_unidades)

    df["receita_reais"] = df["receita_reais"].apply(limpar_receita)

    df["mes_referencia"] = df["mes_referencia"].apply(limpar_mes)

    sem_info = df["unidades_vendidas"].isna() & df["receita_reais"].isna()
    print(f"Linhas sem unidades E sem receita (removidas): {sem_info.sum()}")
    df = df[~sem_info]

    colunas_chave = ["nome_personagem", "produto", "unidades_vendidas",
                      "receita_reais", "mes_referencia"]
    antes = len(df)
    df = df.drop_duplicates(subset=colunas_chave, keep="first")
    print(f"Duplicatas exatas removidas: {antes - len(df)}")

    total_final = len(df)
    print(f"\n[SUCESSO] {total_final} linhas de venda salvas em {CAMINHO_SILVER}")

    df.to_csv(CAMINHO_SILVER, index=False)
    return df

if __name__ == "__main__":
    limpar_vendas()

"""
ClearBank - Análise Financeira com pandas (versão alternativa / opcional)

Este script refaz a leitura e o agrupamento mensal usando pandas,
para comparar com o resultado da solução nativa em desafio_final.py.
"""

import pandas as pd

ARQUIVO_ENTRADA = "transacoes.csv"
LIMITE_SUSPEITO = 10000.00


def carregar_dados(caminho_arquivo):
    df = pd.read_csv(caminho_arquivo)

    # validações equivalentes às da solução nativa
    df["id"] = pd.to_numeric(df["id"], errors="coerce")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")

    total_lidas = len(df)

    df_valido = df[
        df["id"].notna()
        & df["cliente_id"].notna()
        & (df["cliente_id"].astype(str).str.strip() != "")
        & df["tipo"].isin(["credito", "debito"])
        & df["data"].notna()
        & df["valor"].notna()
        & (df["valor"] > 0)
    ].copy()

    # descarta duplicatas por id, mantendo a primeira ocorrência
    # (equivalente ao comportamento de ler_transacoes() na solução nativa)
    df_valido = df_valido.drop_duplicates(subset="id", keep="first")

    total_invalidas = total_lidas - len(df_valido)
    return df_valido, total_lidas, total_invalidas


def agrupar_por_mes(df_valido):
    df_valido["mes"] = df_valido["data"].dt.strftime("%Y-%m")

    credito = df_valido[df_valido["tipo"] == "credito"].groupby("mes")["valor"].sum()
    debito = df_valido[df_valido["tipo"] == "debito"].groupby("mes")["valor"].sum()

    resumo = df_valido.groupby("mes").agg(
        quantidade=("valor", "count"),
        maior_valor=("valor", "max"),
        menor_valor=("valor", "min"),
    )
    resumo["total_credito"] = credito
    resumo["total_debito"] = debito
    resumo[["total_credito", "total_debito"]] = resumo[
        ["total_credito", "total_debito"]
    ].fillna(0)
    resumo["saldo"] = resumo["total_credito"] - resumo["total_debito"]
    resumo["media"] = (resumo["total_credito"] + resumo["total_debito"]) / resumo["quantidade"]

    return resumo.round(2)


def main():
    df_valido, total_lidas, total_invalidas = carregar_dados(ARQUIVO_ENTRADA)

    print("===== ANÁLISE COM PANDAS =====")
    print(f"Total de linhas lidas: {total_lidas}")
    print(f"Linhas válidas: {len(df_valido)}")
    print(f"Linhas inválidas: {total_invalidas}\n")

    resumo = agrupar_por_mes(df_valido)
    print(resumo)

    suspeitas = df_valido[df_valido["valor"] > LIMITE_SUSPEITO]
    print("\n===== TRANSAÇÕES SUSPEITAS (pandas) =====")
    if suspeitas.empty:
        print("Nenhuma transação suspeita encontrada.")
    else:
        print(suspeitas[["id", "cliente_id", "data", "valor"]].to_string(index=False))


if __name__ == "__main__":
    main()

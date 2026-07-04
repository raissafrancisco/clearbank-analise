"""
ClearBank - Análise Financeira com Python
Desafio final do módulo de fundamentos de Python.
"""

import csv
import json
from datetime import datetime

# ============================================================
# CONSTANTES
# ============================================================
ARQUIVO_ENTRADA = "transacoes.csv"
ARQUIVO_SAIDA_JSON = "relatorio.json"
FORMATO_DATA = "%Y-%m-%d"
TIPOS_VALIDOS = ("credito", "debito")
LIMITE_SUSPEITO = 10000.00


# ============================================================
# FUNÇÕES AUXILIARES DE VALIDAÇÃO
# ============================================================
def validar_data(data_texto):
    """Tenta converter uma string para datetime. Retorna o objeto datetime
    em caso de sucesso, ou None se a data for inválida."""
    try:
        return datetime.strptime(data_texto, FORMATO_DATA)
    except (ValueError, TypeError):
        return None


def validar_valor(valor_texto):
    """Tenta converter uma string para float positivo. Retorna o float
    em caso de sucesso, ou None se o valor for inválido."""
    try:
        valor = float(valor_texto)
    except (ValueError, TypeError):
        return None
    if valor <= 0:
        return None
    return valor


# ============================================================
# FUNÇÃO: validar_transacao
# ============================================================
def validar_transacao(linha):
    """
    Valida uma única linha (dict) vinda do CSV.
    Retorna um dicionário com o registro já limpo/convertido em caso de
    sucesso, ou None se a linha deve ser descartada.
    """
    # id: obrigatório e numérico
    id_texto = (linha.get("id") or "").strip()
    if not id_texto.isdigit():
        return None

    # cliente_id: não pode ser vazio
    cliente_id = (linha.get("cliente_id") or "").strip()
    if not cliente_id:
        return None

    # tipo: precisa ser credito ou debito
    tipo = (linha.get("tipo") or "").strip().lower()
    if tipo not in TIPOS_VALIDOS:
        return None

    # data: precisa estar no formato AAAA-MM-DD
    data_texto = (linha.get("data") or "").strip()
    data_convertida = validar_data(data_texto)
    if data_convertida is None:
        return None

    # valor: precisa ser numérico e maior que zero
    valor_texto = (linha.get("valor") or "").strip()
    valor_convertido = validar_valor(valor_texto)
    if valor_convertido is None:
        return None

    return {
        "id": int(id_texto),
        "data": data_convertida,
        "cliente_id": cliente_id,
        "tipo": tipo,
        "valor": valor_convertido,
        "descricao": (linha.get("descricao") or "").strip(),
        "categoria": (linha.get("categoria") or "").strip(),
    }


# ============================================================
# FUNÇÃO: ler_transacoes
# ============================================================
def ler_transacoes(caminho_arquivo):
    """
    Lê o CSV de transações usando o módulo csv nativo e retorna uma tupla
    (transacoes_validas, total_lidas, total_invalidas, total_duplicadas).

    Além da validação de campos, descarta silenciosamente transações
    duplicadas: linhas com um 'id' que já apareceu antes em um registro
    válido.
    """
    transacoes_validas = []
    ids_ja_vistos = set()
    total_lidas = 0
    total_invalidas = 0
    total_duplicadas = 0

    try:
        with open(caminho_arquivo, mode="r", encoding="utf-8") as arquivo:
            leitor = csv.DictReader(arquivo)
            for linha in leitor:
                total_lidas += 1
                registro = validar_transacao(linha)
                if registro is None:
                    total_invalidas += 1
                    continue

                if registro["id"] in ids_ja_vistos:
                    total_duplicadas += 1
                    continue

                ids_ja_vistos.add(registro["id"])
                transacoes_validas.append(registro)
    except FileNotFoundError:
        print(f"Erro: o arquivo '{caminho_arquivo}' não foi encontrado.")
        return [], 0, 0, 0

    print("===== LEITURA E VALIDAÇÃO =====")
    print(f"Total de linhas lidas: {total_lidas}")
    print(f"Linhas válidas: {len(transacoes_validas)}")
    print(f"Linhas inválidas: {total_invalidas}")
    print(f"Linhas duplicadas descartadas: {total_duplicadas}")
    print()

    return transacoes_validas, total_lidas, total_invalidas, total_duplicadas


# ============================================================
# FORMATAÇÃO DE MOEDA (padrão brasileiro)
# ============================================================
def formatar_moeda(valor):
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


# ============================================================
# FUNÇÃO: gerar_relatorio
# ============================================================
def gerar_relatorio(transacoes):
    """
    Agrupa as transações por mês e calcula as métricas financeiras.
    Também identifica transações suspeitas (acima de LIMITE_SUSPEITO).
    Retorna um dicionário com o resumo mensal, a lista de suspeitas e o
    período analisado (data mais antiga e mais recente).
    """
    resumo = {}
    suspeitas = []

    for transacao in transacoes:
        mes = transacao["data"].strftime("%Y-%m")

        if mes not in resumo:
            resumo[mes] = {
                "quantidade": 0,
                "total_credito": 0.0,
                "total_debito": 0.0,
                "maior_valor": None,
                "menor_valor": None,
            }

        dados_mes = resumo[mes]
        dados_mes["quantidade"] += 1

        if transacao["tipo"] == "credito":
            dados_mes["total_credito"] += transacao["valor"]
        else:
            dados_mes["total_debito"] += transacao["valor"]

        if dados_mes["maior_valor"] is None or transacao["valor"] > dados_mes["maior_valor"]:
            dados_mes["maior_valor"] = transacao["valor"]
        if dados_mes["menor_valor"] is None or transacao["valor"] < dados_mes["menor_valor"]:
            dados_mes["menor_valor"] = transacao["valor"]

        if transacao["valor"] > LIMITE_SUSPEITO:
            suspeitas.append(transacao)

    # calcula saldo e média de cada mês
    for mes, dados_mes in resumo.items():
        dados_mes["saldo"] = dados_mes["total_credito"] - dados_mes["total_debito"]
        dados_mes["media"] = (
            dados_mes["total_credito"] + dados_mes["total_debito"]
        ) / dados_mes["quantidade"]

    # período analisado
    datas = [t["data"] for t in transacoes]
    periodo = None
    dias_entre = None
    if datas:
        data_mais_antiga = min(datas)
        data_mais_recente = max(datas)
        dias_entre = (data_mais_recente - data_mais_antiga).days
        periodo = (data_mais_antiga, data_mais_recente)

    return {
        "resumo_mensal": resumo,
        "suspeitas": suspeitas,
        "periodo": periodo,
        "dias_entre": dias_entre,
    }


# ============================================================
# FUNÇÃO: exibir_relatorio
# ============================================================
def exibir_relatorio(relatorio, total_validas, total_invalidas, total_duplicadas=0):
    resumo = relatorio["resumo_mensal"]
    suspeitas = relatorio["suspeitas"]
    periodo = relatorio["periodo"]

    print("===== RELATÓRIO MENSAL =====\n")
    for mes in sorted(resumo.keys()):
        dados_mes = resumo[mes]
        print(f"Mês: {mes}")
        print(f"  Transações: {dados_mes['quantidade']}")
        print(f"  Total crédito: {formatar_moeda(dados_mes['total_credito'])}")
        print(f"  Total débito:  {formatar_moeda(dados_mes['total_debito'])}")
        print(f"  Saldo:         {formatar_moeda(dados_mes['saldo'])}")
        print(f"  Média:         {formatar_moeda(dados_mes['media'])}")
        print(f"  Maior valor:   {formatar_moeda(dados_mes['maior_valor'])}")
        print(f"  Menor valor:   {formatar_moeda(dados_mes['menor_valor'])}")
        print()

    print("===== TRANSAÇÕES SUSPEITAS =====")
    if suspeitas:
        for transacao in suspeitas:
            data_formatada = transacao["data"].strftime(FORMATO_DATA)
            print(
                f"ID: {transacao['id']} | Cliente: {transacao['cliente_id']} "
                f"| Data: {data_formatada} | Valor: {formatar_moeda(transacao['valor'])}"
            )
    else:
        print("Nenhuma transação suspeita encontrada.")
    print()

    print("===== PERÍODO E TOTAIS =====")
    if periodo:
        data_antiga, data_recente = periodo
        print(
            f"Período analisado: {data_antiga.strftime(FORMATO_DATA)} → "
            f"{data_recente.strftime(FORMATO_DATA)} "
            f"({relatorio['dias_entre']} dias)"
        )
    print(f"Total de transações válidas:    {total_validas}")
    print(f"Total de transações inválidas:  {total_invalidas}")
    print(f"Total de transações duplicadas: {total_duplicadas}")
    print()


# ============================================================
# FUNÇÃO: salvar_json
# ============================================================
def salvar_json(relatorio, total_validas, total_invalidas, total_duplicadas, caminho_saida):
    resumo_serializavel = {}
    for mes, dados_mes in relatorio["resumo_mensal"].items():
        resumo_serializavel[mes] = {
            "quantidade": dados_mes["quantidade"],
            "total_credito": round(dados_mes["total_credito"], 2),
            "total_debito": round(dados_mes["total_debito"], 2),
            "saldo": round(dados_mes["saldo"], 2),
            "media": round(dados_mes["media"], 2),
            "maior_valor": round(dados_mes["maior_valor"], 2),
            "menor_valor": round(dados_mes["menor_valor"], 2),
        }

    suspeitas_serializaveis = [
        {
            "id": t["id"],
            "cliente_id": t["cliente_id"],
            "data": t["data"].strftime(FORMATO_DATA),
            "valor": round(t["valor"], 2),
        }
        for t in relatorio["suspeitas"]
    ]

    dados_finais = {
        "gerado_em": datetime.now().strftime(FORMATO_DATA),
        "total_transacoes_validas": total_validas,
        "total_transacoes_invalidas": total_invalidas,
        "total_transacoes_duplicadas": total_duplicadas,
        "resumo_mensal": resumo_serializavel,
        "transacoes_suspeitas": suspeitas_serializaveis,
    }

    try:
        with open(caminho_saida, mode="w", encoding="utf-8") as arquivo:
            json.dump(dados_finais, arquivo, ensure_ascii=False, indent=2)
        print(f"Relatório salvo com sucesso em '{caminho_saida}'.")
    except OSError as erro:
        print(f"Erro ao salvar o arquivo JSON: {erro}")


# ============================================================
# CÉLULA DE EXECUÇÃO PRINCIPAL
# ============================================================
def main():
    transacoes, total_lidas, total_invalidas, total_duplicadas = ler_transacoes(ARQUIVO_ENTRADA)
    total_validas = len(transacoes)

    relatorio = gerar_relatorio(transacoes)
    exibir_relatorio(relatorio, total_validas, total_invalidas, total_duplicadas)
    salvar_json(relatorio, total_validas, total_invalidas, total_duplicadas, ARQUIVO_SAIDA_JSON)


if __name__ == "__main__":
    main()

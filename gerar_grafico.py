"""
ClearBank - Gráfico de saldo mensal (crédito - débito) com matplotlib.
Requisito opcional RO2.
"""

import matplotlib.pyplot as plt
from desafio_final import ler_transacoes, gerar_relatorio, ARQUIVO_ENTRADA


def gerar_grafico_saldo_mensal(resumo, caminho_saida="grafico.png"):
    meses = sorted(resumo.keys())
    saldos = [resumo[mes]["saldo"] for mes in meses]
    cores = ["#2e7d32" if saldo >= 0 else "#c62828" for saldo in saldos]

    fig, ax = plt.subplots(figsize=(8, 5))
    barras = ax.bar(meses, saldos, color=cores)

    ax.set_title("Saldo Mensal (Crédito - Débito) - ClearBank")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Saldo (R$)")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for barra, saldo in zip(barras, saldos):
        ax.annotate(
            f"R$ {saldo:,.2f}",
            xy=(barra.get_x() + barra.get_width() / 2, saldo),
            xytext=(0, 5 if saldo >= 0 else -15),
            textcoords="offset points",
            ha="center",
            fontsize=8,
        )

    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=150)
    print(f"Gráfico salvo em '{caminho_saida}'.")


if __name__ == "__main__":
    transacoes, _, _, _ = ler_transacoes(ARQUIVO_ENTRADA)
    relatorio = gerar_relatorio(transacoes)
    gerar_grafico_saldo_mensal(relatorio["resumo_mensal"])

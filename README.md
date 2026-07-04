# ClearBank - Análise Financeira com Python

Projeto desenvolvido como desafio final do módulo de fundamentos de Python aplicados à análise de dados. Simula o trabalho de um analista de dados júnior na fintech ClearBank, que precisa ler, validar e analisar o histórico mensal de transações dos clientes.

## O que o projeto faz

- Lê o arquivo `transacoes.csv` usando o módulo `csv` nativo do Python (sem pandas).
- Valida cada linha (id, cliente, tipo, data e valor) e descarta silenciosamente os registros inválidos.
- Descarta silenciosamente registros **duplicados** (mesmo `id` já processado anteriormente).
- Converte as datas com `datetime` e agrupa as transações por mês.
- Calcula, por mês: quantidade de transações, total de crédito, total de débito, saldo, média, maior e menor valor.
- Identifica transações suspeitas (valor acima de `LIMITE_SUSPEITO = R$ 10.000,00`).
- Exibe um relatório formatado no terminal, com valores no padrão monetário brasileiro.
- Salva o resultado em `relatorio.json`.
- **Opcional:** refaz a leitura e o agrupamento com `pandas` (`analise_pandas.py` e célula equivalente no notebook) e gera um gráfico de saldo mensal com `matplotlib` (`grafico.png`).

## Como executar

1. Abra `desafio_final.ipynb` no Google Colab ou no Jupyter Notebook local (Python 3.10+).
2. Garanta que o arquivo `transacoes.csv` esteja na mesma pasta do notebook.
3. Execute todas as células em ordem (`Ambiente de execução > Executar tudo` no Colab, ou `Run All` no Jupyter).
4. Ao final da execução, o notebook exibirá o relatório completo no terminal e gerará os arquivos `relatorio.json` e `grafico.png`.

Para rodar localmente fora do notebook:

```bash
pip install pandas matplotlib
python desafio_final.py       # solução principal (nativa)
python analise_pandas.py      # análise alternativa com pandas
python gerar_grafico.py       # gera o gráfico de saldo mensal
```

## Estrutura do repositório

```
clearbank-analise/
├── desafio_final.ipynb     # notebook principal, com saídas salvas
├── desafio_final.py        # mesma lógica em script .py (referência)
├── analise_pandas.py       # requisito opcional: análise com pandas
├── gerar_grafico.py        # requisito opcional: gráfico com matplotlib
├── transacoes.csv          # dados de entrada (19 válidas, 6 inválidas, 2 duplicadas)
├── relatorio.json          # saída gerada pela análise
├── grafico.png             # gráfico de saldo mensal
└── README.md
```

## O que o notebook gera como saída

- Relatório mensal completo impresso no terminal (transações, totais, saldo, média, maior/menor valor por mês).
- Lista de transações suspeitas (acima de R$ 10.000,00).
- Arquivo `relatorio.json` com o resumo estruturado.
- Arquivo `grafico.png` com o gráfico de barras do saldo mensal.

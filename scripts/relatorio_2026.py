import pandas as pd
from pathlib import Path

# Caminhos do projeto
PASTA = Path(__file__).resolve().parent.parent
DADOS = PASTA / "dados"
RELATORIOS = PASTA / "relatorios"

RELATORIOS.mkdir(exist_ok=True)

# Ler os arquivos
produtos = pd.read_csv(DADOS / "produtos.csv")
mov = pd.read_csv(DADOS / "movimentacoes_2026.csv")

# Preparar datas
mov["data"] = pd.to_datetime(mov["data"])
mov["mes"] = mov["data"].dt.to_period("M").astype(str)

# Separar movimentacoes
compras = mov[mov["tipo_movimento"] == "ENTRADA"].copy()
consumo = mov[mov["tipo_movimento"] == "CONSUMO_INTERNO"].copy()
producao = mov[mov["tipo_movimento"] == "PRODUCAO"].copy()
vendas = mov[mov["tipo_movimento"] == "VENDA"].copy()

# Indicadores gerais
total_compras = compras["valor_custo"].abs().sum()
custo_consumo = consumo["valor_custo"].abs().sum()
custo_producao = producao["valor_custo"].abs().sum()

faturamento = vendas["valor_venda"].abs().sum()
quantidade_vendida = vendas["quantidade"].abs().sum()

# Custo estimado dos produtos vendidos
custo_vendas = (
    vendas["quantidade"].abs() *
    vendas["custo_unitario"].abs()
).sum()

resultado_bruto = faturamento - custo_vendas

# Resumo financeiro
resumo = pd.DataFrame({
    "Indicador": [
        "Total de compras",
        "Custo do consumo interno",
        "Custo registrado na producao",
        "Faturamento das vendas",
        "Quantidade vendida",
        "Custo estimado dos produtos vendidos",
        "Resultado bruto estimado"
    ],
    "Valor": [
        total_compras,
        custo_consumo,
        custo_producao,
        faturamento,
        quantidade_vendida,
        custo_vendas,
        resultado_bruto
    ]
})

# Resumo mensal
mensal = mov.groupby(["mes", "tipo_movimento"]).agg(
    quantidade_movimentada=("quantidade", lambda x: x.abs().sum()),
    valor_custo=("valor_custo", lambda x: x.abs().sum()),
    valor_venda=("valor_venda", lambda x: x.abs().sum())
).reset_index()

# Padronizar o custo das vendas com o relatorio financeiro
vendas_mensais = mov[mov["tipo_movimento"] == "VENDA"].copy()
vendas_mensais["custo_calculado"] = (
    vendas_mensais["quantidade"].abs() *
    vendas_mensais["custo_unitario"].abs()
)
custos_vendas_mes = vendas_mensais.groupby("mes")["custo_calculado"].sum()

mascara_vendas = mensal["tipo_movimento"] == "VENDA"
mensal.loc[mascara_vendas, "valor_custo"] = (
    mensal.loc[mascara_vendas, "mes"].map(custos_vendas_mes)
)

# Ranking de vendas
ranking = vendas.groupby(
    ["codigo_produto", "produto"]
).agg(
    quantidade_vendida=("quantidade", lambda x: x.abs().sum()),
    faturamento=("valor_venda", lambda x: x.abs().sum())
).reset_index()

ranking = ranking.sort_values(
    "faturamento", ascending=False
)

# Salvar os relatorios
resumo.to_csv(
    RELATORIOS / "resumo_financeiro_2026.csv",
    index=False,
    encoding="utf-8-sig"
)

mensal.to_csv(
    RELATORIOS / "resumo_mensal_2026.csv",
    index=False,
    encoding="utf-8-sig"
)

ranking.to_csv(
    RELATORIOS / "ranking_vendas_2026.csv",
    index=False,
    encoding="utf-8-sig"
)

# Exibir resultados
print("=" * 55)
print("RELATORIO FINANCEIRO E OPERACIONAL - 2026")
print("DADOS SIMULADOS PARA DEMONSTRACAO")
print("=" * 55)

print("\nINDICADORES GERAIS")
print(resumo.to_string(index=False))

print("\nTOP 10 PRODUTOS POR FATURAMENTO")
print(ranking.head(10).to_string(index=False))

print("\nARQUIVOS GERADOS:")
print("resumo_financeiro_2026.csv")
print("resumo_mensal_2026.csv")
print("ranking_vendas_2026.csv")

print("\nRELATORIO GERADO COM SUCESSO")

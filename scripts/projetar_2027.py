
import pandas as pd
from pathlib import Path

# Caminhos do projeto
BASE = Path(__file__).resolve().parent.parent
RELATORIOS = BASE / "relatorios"

arquivo = RELATORIOS / "resumo_mensal_2026.csv"

# Taxa de crescimento simulada
crescimento = 0.05

# Ler os dados de 2026
dados = pd.read_csv(arquivo)

# Projetar os valores de 2027
dados["mes"] = dados["mes"].str.replace("2026", "2027")

colunas = [
    "quantidade_movimentada",
    "valor_custo",
    "valor_venda"
]

for coluna in colunas:
    dados[coluna] = (dados[coluna] * (1 + crescimento)).round(2)

# Identificar a origem dos dados
dados["origem_dados"] = "PROJECAO SIMULADA 5%"

# Salvar projeção
saida = RELATORIOS / "projecao_2027.csv"
dados.to_csv(saida, index=False)

# Resumo financeiro projetado
faturamento = dados.loc[
    dados["tipo_movimento"] == "VENDA", "valor_venda"
].sum()

custo_vendas = dados.loc[
    dados["tipo_movimento"] == "VENDA", "valor_custo"
].sum()

resultado_bruto = faturamento - custo_vendas

print("PROJECAO PARA 2027 GERADA COM SUCESSO")
print("--------------------------------------")
print(f"Crescimento aplicado: {crescimento:.0%}")
print(f"Faturamento projetado: R$ {faturamento:.2f}")
print(f"Custo dos produtos vendidos: R$ {custo_vendas:.2f}")
print(f"Resultado bruto estimado: R$ {resultado_bruto:.2f}")
print("--------------------------------------")
print(f"Arquivo salvo em: {saida}")

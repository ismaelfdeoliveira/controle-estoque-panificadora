
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

produtos = pd.read_csv(BASE / "dados" / "produtos.csv")
movimentos = pd.read_csv(BASE / "dados" / "movimentacoes_2026.csv")

# Somar as movimentações de cada produto
saldo_movimentos = (
    movimentos.groupby("codigo_produto")["quantidade"]
    .sum()
    .reset_index()
)

saldo_movimentos.columns = ["codigo", "movimentacao_liquida"]

# Juntar cadastro e movimentações
estoque = produtos.merge(
    saldo_movimentos,
    on="codigo",
    how="left"
)

estoque["movimentacao_liquida"] = (
    estoque["movimentacao_liquida"].fillna(0)
)

# Calcular saldo final
estoque["estoque_final"] = (
    estoque["estoque_inicial"]
    + estoque["movimentacao_liquida"]
)

# Identificar situação do estoque
estoque["situacao"] = estoque.apply(
    lambda linha: (
        "ESTOQUE CRITICO"
        if linha["estoque_final"] <= linha["estoque_minimo"]
        else "NORMAL"
    ),
    axis=1
)

# Selecionar colunas do relatório
relatorio = estoque[
    [
        "codigo",
        "produto",
        "tipo_item",
        "unidade",
        "estoque_inicial",
        "movimentacao_liquida",
        "estoque_final",
        "estoque_minimo",
        "situacao"
    ]
]

# Salvar relatório
pasta = BASE / "relatorios"
pasta.mkdir(exist_ok=True)

arquivo = pasta / "estoque_final_2026.csv"
relatorio.to_csv(arquivo, index=False)

# Exibir resultados
print("\n===== ESTOQUE FINAL DE 2026 =====")
print(relatorio.to_string(index=False))

print("\n===== RESUMO =====")
print("Total de produtos:", len(relatorio))
print(
    "Produtos com estoque crítico:",
    (relatorio["situacao"] == "ESTOQUE CRITICO").sum()
)
print(
    "Produtos com estoque normal:",
    (relatorio["situacao"] == "NORMAL").sum()
)

print("\nRelatório salvo em:", arquivo)
print("RELATORIO DE ESTOQUE GERADO COM SUCESSO")

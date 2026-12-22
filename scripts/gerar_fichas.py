
import pandas as pd
from pathlib import Path

pasta = Path(__file__).resolve().parent.parent
arquivo_produtos = pasta / "dados" / "produtos.csv"
arquivo_fichas = pasta / "dados" / "fichas_tecnicas.csv"

# Receitas por lote de producao
fichas = [
    ["PRD041", "PRD001", 6.0, "kg"],
    ["PRD041", "PRD005", 0.12, "kg"],
    ["PRD041", "PRD024", 0.12, "kg"],
    ["PRD041", "PRD025", 0.10, "L"],

    ["PRD042", "PRD001", 3.0, "kg"],
    ["PRD042", "PRD012", 1.5, "kg"],
    ["PRD042", "PRD009", 20, "unidade"],
    ["PRD042", "PRD005", 0.10, "kg"],

    ["PRD043", "PRD001", 4.0, "kg"],
    ["PRD043", "PRD007", 2.0, "L"],
    ["PRD043", "PRD009", 20, "unidade"],
    ["PRD043", "PRD005", 0.10, "kg"],

    ["PRD044", "PRD001", 2.0, "kg"],
    ["PRD044", "PRD003", 1.5, "kg"],
    ["PRD044", "PRD017", 0.8, "kg"],
    ["PRD044", "PRD009", 15, "unidade"],
    ["PRD044", "PRD007", 1.0, "L"],

    ["PRD045", "PRD001", 2.0, "kg"],
    ["PRD045", "PRD003", 1.2, "kg"],
    ["PRD045", "PRD009", 15, "unidade"],
    ["PRD045", "PRD034", 1.5, "kg"],

    ["PRD046", "PRD001", 2.5, "kg"],
    ["PRD046", "PRD003", 0.5, "kg"],
    ["PRD046", "PRD007", 1.0, "L"],
    ["PRD046", "PRD005", 0.08, "kg"],

    ["PRD047", "PRD001", 2.0, "kg"],
    ["PRD047", "PRD009", 10, "unidade"],
    ["PRD047", "PRD034", 2.0, "kg"],
    ["PRD047", "PRD035", 0.5, "kg"],

    ["PRD048", "PRD001", 2.0, "kg"],
    ["PRD048", "PRD012", 1.0, "kg"],
    ["PRD048", "PRD013", 1.0, "kg"],
    ["PRD048", "PRD009", 10, "unidade"],

    ["PRD049", "PRD001", 2.0, "kg"],
    ["PRD049", "PRD012", 0.8, "kg"],
    ["PRD049", "PRD013", 0.8, "kg"],
    ["PRD049", "PRD005", 0.05, "kg"],

    ["PRD050", "PRD001", 2.0, "kg"],
    ["PRD050", "PRD010", 0.8, "kg"],
    ["PRD050", "PRD009", 10, "unidade"],
]

colunas = [
    "codigo_produto",
    "codigo_insumo",
    "quantidade_por_lote",
    "unidade"
]

df = pd.DataFrame(fichas, columns=colunas)

produtos = pd.read_csv(arquivo_produtos)

df = df.merge(
    produtos[["codigo", "produto"]],
    left_on="codigo_produto",
    right_on="codigo",
    how="left"
).drop(columns=["codigo"])

df = df.merge(
    produtos[["codigo", "produto"]],
    left_on="codigo_insumo",
    right_on="codigo",
    how="left",
    suffixes=("_produto", "_insumo")
).drop(columns=["codigo"])

df["origem_dados"] = "SIMULACAO"

df.to_csv(arquivo_fichas, index=False, encoding="utf-8-sig")

print("FICHAS TECNICAS GERADAS COM SUCESSO")
print(f"Quantidade de ingredientes cadastrados: {len(df)}")
print(f"Produtos com receitas: {df['codigo_produto'].nunique()}")
print(f"Arquivo salvo em: {arquivo_fichas}")

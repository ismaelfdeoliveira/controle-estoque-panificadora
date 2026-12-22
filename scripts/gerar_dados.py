
import pandas as pd
from pathlib import Path

# Localizacao das pastas
pasta = Path(__file__).resolve().parent.parent
arquivo_csv = pasta / "dados" / "produtos.csv"

# Carrega os 40 insumos existentes
df = pd.read_csv(arquivo_csv)

# Cadastro dos 10 produtos para venda
novos_produtos = [
    ["PRD041", "Pão francês", "Padaria", "unidade", 300, 80, 0.35],
    ["PRD042", "Pão de queijo", "Padaria", "unidade", 120, 30, 1.20],
    ["PRD043", "Pão de forma", "Padaria", "unidade", 30, 8, 4.50],
    ["PRD044", "Bolo de chocolate", "Confeitaria", "fatia", 60, 15, 2.80],
    ["PRD045", "Bolo de cenoura", "Confeitaria", "fatia", 60, 15, 2.40],
    ["PRD046", "Sonho", "Padaria", "unidade", 50, 12, 1.60],
    ["PRD047", "Coxinha", "Salgados", "unidade", 100, 25, 2.20],
    ["PRD048", "Esfiha", "Salgados", "unidade", 80, 20, 2.00],
    ["PRD049", "Enroladinho", "Salgados", "unidade", 80, 20, 1.80],
    ["PRD050", "Croissant", "Padaria", "unidade", 40, 10, 2.50]
]

colunas = [
    "codigo",
    "produto",
    "categoria",
    "unidade",
    "estoque_inicial",
    "estoque_minimo",
    "custo_unitario"
]

df_novos = pd.DataFrame(novos_produtos, columns=colunas)

# Junta os 40 insumos aos 10 produtos para venda
df = pd.concat([df, df_novos], ignore_index=True)

# Classifica os produtos
df["tipo_item"] = df["codigo"].apply(
    lambda codigo: "PRODUTO PARA VENDA"
    if codigo >= "PRD041" else "INSUMO"
)

# Precos de venda
precos_venda = {
    "PRD041": 0.80,
    "PRD042": 3.50,
    "PRD043": 10.00,
    "PRD044": 7.50,
    "PRD045": 6.50,
    "PRD046": 4.50,
    "PRD047": 6.50,
    "PRD048": 6.00,
    "PRD049": 5.50,
    "PRD050": 7.50
}

df["preco_venda"] = df["codigo"].map(precos_venda).fillna(0)
df["origem_dados"] = "SIMULACAO"

# Salva o cadastro atualizado
df.to_csv(arquivo_csv, index=False, encoding="utf-8-sig")

print("CADASTRO GERADO COM SUCESSO")
print(f"Total de produtos: {len(df)}")
print(f"Insumos: {(df['tipo_item'] == 'INSUMO').sum()}")
print(f"Produtos para venda: {(df['tipo_item'] == 'PRODUTO PARA VENDA').sum()}")
print(f"Arquivo salvo em: {arquivo_csv}")


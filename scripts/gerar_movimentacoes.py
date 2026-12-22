
import pandas as pd
import random
from pathlib import Path
from datetime import datetime, timedelta

random.seed(2026)

PASTA = Path(__file__).resolve().parent.parent
DADOS = PASTA / "dados"

produtos = pd.read_csv(DADOS / "produtos.csv")
fichas = pd.read_csv(DADOS / "fichas_tecnicas.csv")

rendimentos = {
    "PRD041": 100,
    "PRD042": 50,
    "PRD043": 10,
    "PRD044": 40,
    "PRD045": 40,
    "PRD046": 40,
    "PRD047": 40,
    "PRD048": 30,
    "PRD049": 30,
    "PRD050": 20
}

cadastro = produtos.set_index("codigo")
estoque = cadastro["estoque_inicial"].to_dict()

registros = []
contador = 1

def registrar(data, codigo, tipo, quantidade, referencia):
    global contador

    produto = cadastro.loc[codigo]
    custo = float(produto["custo_unitario"])
    preco = float(produto["preco_venda"])

    registros.append({
        "id_movimento": f"MOV{contador:06d}",
        "data": data.strftime("%Y-%m-%d"),
        "codigo_produto": codigo,
        "produto": produto["produto"],
        "tipo_movimento": tipo,
        "quantidade": round(float(quantidade), 3),
        "unidade": produto["unidade"],
        "custo_unitario": custo,
        "valor_custo": round(float(quantidade) * custo, 2),
        "preco_venda": preco,
        "valor_venda": round(float(quantidade) * preco, 2)
        if tipo == "VENDA" else 0,
        "referencia": referencia,
        "origem_dados": "SIMULACAO"
    })
    contador += 1

def comprar_insumo(codigo, quantidade, data):
    estoque[codigo] += quantidade
    registrar(data, codigo, "ENTRADA", quantidade, "COMPRA SIMULADA")

def produzir(codigo_produto, data):
    global estoque

    rendimento = rendimentos[codigo_produto]
    receita = fichas[fichas["codigo_produto"] == codigo_produto]

    necessidades = []

    for _, item in receita.iterrows():
        codigo_insumo = item["codigo_insumo"]
        quantidade = float(item["quantidade_por_lote"])

        necessidades.append((codigo_insumo, quantidade))

    for codigo_insumo, quantidade in necessidades:
        if estoque[codigo_insumo] < quantidade:
            falta = quantidade - estoque[codigo_insumo]
            minimo = float(cadastro.loc[codigo_insumo, "estoque_minimo"])
            comprar_insumo(codigo_insumo, falta + minimo, data)

    for codigo_insumo, quantidade in necessidades:
        estoque[codigo_insumo] -= quantidade
        registrar(
            data, codigo_insumo, "CONSUMO_INTERNO",
            quantidade, f"PRODUCAO {codigo_produto}"
        )

    estoque[codigo_produto] += rendimento
    registrar(
        data, codigo_produto, "PRODUCAO",
        rendimento, "LOTE DE PRODUCAO"
    )

def vender(codigo, quantidade, data):
    if estoque[codigo] >= quantidade:
        estoque[codigo] -= quantidade
        registrar(data, codigo, "VENDA", -quantidade, "VENDA SIMULADA")

insumos = produtos[produtos["tipo_item"] == "INSUMO"]
produtos_venda = produtos[
    produtos["tipo_item"] == "PRODUTO PARA VENDA"
]

for mes in range(1, 13):
    inicio = datetime(2026, mes, 1)

    if mes == 12:
        fim = datetime(2026, 12, 31)
    else:
        fim = datetime(2026, mes + 1, 1) - timedelta(days=1)

    for _ in range(8):
        codigo = random.choice(insumos["codigo"].tolist())
        minimo = float(cadastro.loc[codigo, "estoque_minimo"])
        quantidade = round(random.uniform(minimo, minimo * 2), 2)
        data = inicio
        comprar_insumo(codigo, quantidade, data)

    for codigo in produtos_venda["codigo"].tolist():
        lotes = random.randint(2, 4)

        for _ in range(lotes):
            data = inicio + timedelta(days=1)
            produzir(codigo, data)

        quantidade_venda = lotes * rendimentos[codigo]
        data = fim
        vender(codigo, quantidade_venda, data)

df = pd.DataFrame(registros)

arquivo = DADOS / "movimentacoes_2026.csv"
df.to_csv(arquivo, index=False, encoding="utf-8-sig")

print("MOVIMENTACOES GERADAS COM SUCESSO")
print(f"Total de movimentacoes: {len(df)}")
print(f"Periodo: {df['data'].min()} a {df['data'].max()}")
print(f"Arquivo salvo em: {arquivo}")
print("\nTipos de movimentacao:")
print(df["tipo_movimento"].value_counts().to_string())

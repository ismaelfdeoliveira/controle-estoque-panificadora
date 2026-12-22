
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# CONFIGURACAO
st.set_page_config(
    page_title="Painel de Gestão - Panificadora",
    page_icon="📊",
    layout="wide"
)

BASE = Path(__file__).resolve().parent.parent
DADOS = BASE / "dados"
RELATORIOS = BASE / "relatorios"

# LEITURA DOS ARQUIVOS
@st.cache_data
def carregar_dados():
    produtos = pd.read_csv(DADOS / "produtos.csv")
    movimentos = pd.read_csv(DADOS / "movimentacoes_2026.csv")
    estoque = pd.read_csv(RELATORIOS / "estoque_final_2026.csv")
    projecao = pd.read_csv(RELATORIOS / "projecao_2027.csv")

    movimentos["data"] = pd.to_datetime(
        movimentos["data"], errors="coerce"
    )
    movimentos = movimentos.dropna(subset=["data"])
    movimentos["mes"] = movimentos["data"].dt.strftime("%Y-%m")

    return produtos, movimentos, estoque, projecao


produtos, movimentos, estoque, projecao = carregar_dados()

# CABECALHO
st.title("📊 Painel de Gestão — Panificadora")
st.caption(
    "Projeto demonstrativo — dados sintéticos, "
    "sem vínculo com uma empresa real."
)

# FILTROS
st.sidebar.header("Filtros")

categorias = ["Todas"] + sorted(
    produtos["categoria"].dropna().unique().tolist()
)

categoria = st.sidebar.selectbox(
    "Categoria de produtos",
    categorias
)

meses = ["Todos"] + sorted(movimentos["mes"].unique().tolist())

mes = st.sidebar.selectbox(
    "Mês de referência",
    meses
)

# APLICACAO DOS FILTROS
codigos = produtos["codigo"]

if categoria != "Todas":
    codigos = produtos.loc[
        produtos["categoria"] == categoria, "codigo"
    ]

mov_filtrados = movimentos[
    movimentos["codigo_produto"].isin(codigos)
].copy()

if mes != "Todos":
    mov_filtrados = mov_filtrados[
        mov_filtrados["mes"] == mes
    ]

estoque_filtrado = estoque[
    estoque["codigo"].isin(codigos)
].copy()

# INDICADORES FINANCEIROS
vendas = mov_filtrados[
    mov_filtrados["tipo_movimento"] == "VENDA"
]

faturamento = vendas["valor_venda"].abs().sum()
custo_vendas = vendas["valor_custo"].abs().sum()
resultado_bruto = faturamento - custo_vendas
quantidade_vendida = vendas["quantidade"].abs().sum()

compras = mov_filtrados[
    mov_filtrados["tipo_movimento"] == "ENTRADA"
]["valor_custo"].abs().sum()

producao = mov_filtrados[
    mov_filtrados["tipo_movimento"] == "PRODUCAO"
]["quantidade"].abs().sum()

st.subheader("Indicadores financeiros e operacionais")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Faturamento", f"R$ {faturamento:,.2f}")
c2.metric("Custo dos produtos vendidos", f"R$ {custo_vendas:,.2f}")
c3.metric("Resultado bruto estimado", f"R$ {resultado_bruto:,.2f}")
c4.metric("Quantidade vendida", f"{quantidade_vendida:,.0f}")

c5, c6, c7 = st.columns(3)

c5.metric("Compras de insumos", f"R$ {compras:,.2f}")
c6.metric("Produção", f"{producao:,.0f} unidades")
c7.metric("Produtos cadastrados", f"{len(produtos)}")

st.divider()

# EVOLUCAO MENSAL DAS VENDAS
st.subheader("Evolução mensal do faturamento")

vendas_mes = mov_filtrados[
    mov_filtrados["tipo_movimento"] == "VENDA"
].copy()

if not vendas_mes.empty:
    vendas_mes["faturamento"] = vendas_mes["valor_venda"].abs()

    mensal = vendas_mes.groupby("mes", as_index=False)[
        "faturamento"
    ].sum()

    fig = px.line(
        mensal,
        x="mes",
        y="faturamento",
        markers=True,
        title="Faturamento por mês",
        labels={
            "mes": "Mês",
            "faturamento": "Faturamento (R$)"
        }
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Não há vendas para os filtros selecionados.")

# RANKING DE PRODUTOS
st.subheader("Ranking de produtos vendidos")

if not vendas.empty:
    ranking = (
        vendas.assign(
            faturamento=vendas["valor_venda"].abs(),
            quantidade=vendas["quantidade"].abs()
        )
        .groupby("produto", as_index=False)
        .agg({
            "faturamento": "sum",
            "quantidade": "sum"
        })
        .sort_values("faturamento", ascending=False)
        .head(10)
    )

    fig = px.bar(
        ranking,
        x="faturamento",
        y="produto",
        orientation="h",
        title="10 produtos com maior faturamento",
        labels={
            "faturamento": "Faturamento (R$)",
            "produto": "Produto"
        }
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

# ESTOQUE
st.divider()
st.subheader("Situação atual do estoque")

if not estoque_filtrado.empty:
    normais = (estoque_filtrado["situacao"] == "NORMAL").sum()
    criticos = (estoque_filtrado["situacao"] != "NORMAL").sum()

    a, b = st.columns(2)
    a.metric("Produtos com estoque normal", int(normais))
    b.metric("Produtos em situação de atenção", int(criticos))

    fig = px.bar(
        estoque_filtrado.sort_values("estoque_final"),
        x="produto",
        y="estoque_final",
        color="situacao",
        title="Quantidade disponível por produto",
        labels={
            "produto": "Produto",
            "estoque_final": "Estoque final",
            "situacao": "Situação"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        estoque_filtrado[
            [
                "codigo", "produto", "estoque_final",
                "estoque_minimo", "situacao"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ANALISE DE SAIDAS DE ESTOQUE
st.divider()
st.subheader("Análise de saídas de estoque")

base_saidas = movimentos.copy()
base_saidas["data"] = pd.to_datetime(base_saidas["data"], errors="coerce")
base_saidas = base_saidas[
    base_saidas["codigo_produto"].isin(codigos)
].copy()

if mes != "Todos":
    base_saidas = base_saidas[base_saidas["mes"] == mes].copy()

saidas = base_saidas.merge(
    produtos[["codigo", "tipo_item"]],
    left_on="codigo_produto",
    right_on="codigo",
    how="left"
)

saidas = saidas[
    (
        (saidas["tipo_item"] == "INSUMO") &
        (saidas["tipo_movimento"] == "CONSUMO_INTERNO")
    ) |
    (
        (saidas["tipo_item"] == "PRODUTO PARA VENDA") &
        (saidas["tipo_movimento"] == "VENDA")
    )
].copy()

saidas["quantidade_saida"] = pd.to_numeric(
    saidas["quantidade"], errors="coerce"
).abs().fillna(0)

datas_periodo = base_saidas["data"].dropna()

if not datas_periodo.empty:
    primeiro_mes = datas_periodo.min().to_period("M")
    ultimo_mes = datas_periodo.max().to_period("M")
    inicio_periodo = primeiro_mes.start_time
    fim_periodo = ultimo_mes.end_time.normalize()
    dias_periodo = (fim_periodo - inicio_periodo).days + 1
    meses_periodo = (
        (ultimo_mes.year - primeiro_mes.year) * 12
        + ultimo_mes.month - primeiro_mes.month + 1
    )
else:
    dias_periodo = 1
    meses_periodo = 1

if not saidas.empty:
    tabela_saidas = saidas.groupby(
        ["codigo_produto", "produto", "unidade"],
        as_index=False
    )["quantidade_saida"].sum()

    tabela_saidas["media_mensal"] = (
        tabela_saidas["quantidade_saida"] / meses_periodo
    ).round(2)

    tabela_saidas["media_diaria"] = (
        tabela_saidas["quantidade_saida"] / dias_periodo
    ).round(2)

    tabela_saidas = tabela_saidas.sort_values(
        "quantidade_saida", ascending=False
    )

    st.markdown("**Resumo de consumo e vendas**")
    st.dataframe(
        tabela_saidas.rename(columns={
            "codigo_produto": "Código",
            "produto": "Produto",
            "unidade": "Unidade",
            "quantidade_saida": "Saída total",
            "media_mensal": "Média mensal",
            "media_diaria": "Média diária"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Evolução diária de saída por produto**")

    opcoes = (
        tabela_saidas["codigo_produto"] + " - " +
        tabela_saidas["produto"]
    ).tolist()

    produto_escolhido = st.selectbox(
        "Selecione o produto para acompanhar",
        opcoes,
        key="produto_saida_diaria"
    )

    codigo_escolhido = produto_escolhido.split(" - ")[0]

    diario = saidas[
        saidas["codigo_produto"] == codigo_escolhido
    ].groupby("data", as_index=False)["quantidade_saida"].sum()

    fig_saida = px.bar(
        diario,
        x="data",
        y="quantidade_saida",
        title=f"Saída diária: {produto_escolhido}",
        labels={
            "data": "Data",
            "quantidade_saida": "Quantidade de saída"
        }
    )

    st.plotly_chart(fig_saida, use_container_width=True)

else:
    st.info("Não existem saídas para os filtros selecionados.")

# MOVIMENTACOES
st.divider()
st.subheader("Movimentações operacionais")

operacoes = mov_filtrados[
    mov_filtrados["tipo_movimento"].isin(
        ["ENTRADA", "CONSUMO_INTERNO", "PRODUCAO", "VENDA"]
    )
].copy()

if not operacoes.empty:
    resumo_operacoes = (
        operacoes.groupby("tipo_movimento", as_index=False)
        .agg(quantidade=("quantidade", lambda x: x.abs().sum()))
    )

    fig = px.bar(
        resumo_operacoes,
        x="tipo_movimento",
        y="quantidade",
        color="tipo_movimento",
        title="Volume movimentado por operação",
        labels={
            "tipo_movimento": "Operação",
            "quantidade": "Quantidade movimentada"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

# PROJECAO 2027
st.divider()
st.subheader("Comparativo financeiro: 2026 e projeção 2027")

vendas_2026 = movimentos[
    movimentos["tipo_movimento"] == "VENDA"
]
faturamento_2026 = vendas_2026["valor_venda"].abs().sum()
custo_2026 = vendas_2026["valor_custo"].abs().sum()
resultado_2026 = faturamento_2026 - custo_2026

vendas_2027 = projecao[
    projecao["tipo_movimento"] == "VENDA"
]
faturamento_2027 = vendas_2027["valor_venda"].sum()
custo_2027 = vendas_2027["valor_custo"].sum()
resultado_2027 = faturamento_2027 - custo_2027

p1, p2, p3 = st.columns(3)

p1.metric(
    "Faturamento projetado 2027",
    f"R$ {faturamento_2027:,.2f}",
    f"{faturamento_2027 - faturamento_2026:,.2f} em relação a 2026"
)

p2.metric(
    "Custo projetado 2027",
    f"R$ {custo_2027:,.2f}"
)

p3.metric(
    "Resultado bruto projetado 2027",
    f"R$ {resultado_2027:,.2f}",
    f"{resultado_2027 - resultado_2026:,.2f} em relação a 2026"
)

comparativo = pd.DataFrame({
    "Ano": ["2026", "2027"],
    "Faturamento": [faturamento_2026, faturamento_2027],
    "Resultado bruto": [resultado_2026, resultado_2027]
})

fig = px.bar(
    comparativo,
    x="Ano",
    y=["Faturamento", "Resultado bruto"],
    barmode="group",
    title="Comparação financeira anual",
    labels={"value": "Valor (R$)", "variable": "Indicador"}
)
st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Observação: 2026 contém dados simulados. "
    "2027 é uma projeção baseada em crescimento hipotético de 5%. "
    "Resultado bruto não representa lucro líquido."
)

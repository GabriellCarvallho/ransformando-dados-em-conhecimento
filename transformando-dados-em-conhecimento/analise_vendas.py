"""
Transformando Dados em Conhecimento
Inteligência Empresarial - IFPB - Prof. Paulo Roberto Santos Costa
Aluno: Gabriel Pereira de Carvalho

Responde as 10 perguntas de negócio do Departamento de Vendas
a partir das planilhas da pasta dados/.

Uso:
    pip install -r requirements.txt
    python analise_vendas.py
"""
from pathlib import Path

import pandas as pd

DADOS = Path(__file__).parent / "dados"

# Países considerados Europa (mapeados a partir da coluna ClientePaís)
EUROPA = [
    "Germany", "France", "UK", "Ireland", "Denmark", "Sweden", "Austria",
    "Spain", "Italy", "Switzerland", "Belgium", "Portugal", "Finland",
    "Poland", "Norway",
]


def moeda(valor: float) -> str:
    """Formata no padrão US$ 1.234,56."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"US$ {texto}"


def titulo(texto: str) -> None:
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def imprimir(serie: pd.Series) -> None:
    for chave, valor in serie.items():
        rotulo = " | ".join(chave) if isinstance(chave, tuple) else chave
        print(f"  {rotulo:<45} {moeda(valor):>18}")


# ---------------------------------------------------------------------------
# 1. COLETA: leitura das planilhas
# ---------------------------------------------------------------------------
vendas = pd.read_excel(DADOS / "Vendas Globais.xlsx", sheet_name="Vendas Globais")
vendedores = pd.read_excel(DADOS / "vendedores.xlsx", sheet_name="Vendedores")
fornecedores = pd.read_excel(DADOS / "fornecedores.xlsx", sheet_name="Fornecedores")
transportadoras = pd.read_excel(DADOS / "transportadoras.xlsx", sheet_name="Transportadoras")

# ---------------------------------------------------------------------------
# 2. AVALIAÇÃO: qualidade dos dados
# ---------------------------------------------------------------------------
assert vendas.isna().sum().sum() == 0, "Há valores nulos"
assert vendas.duplicated().sum() == 0, "Há linhas duplicadas"
# Regra de negócio: Vendas = Custo + Margem Bruta
diferenca = (vendas["Vendas"] - vendas["Vendas Custo"] - vendas["Margem Bruta"]).abs().max()
assert diferenca < 0.01, "Vendas != Custo + Margem"

# ---------------------------------------------------------------------------
# 3. ARMAZENAGEM: fato de vendas ligada às dimensões (esquema estrela)
# ---------------------------------------------------------------------------
fato = (
    vendas
    .merge(vendedores, on="VendedorID", how="left")
    .merge(fornecedores, on="FornecedorID", how="left")
    .merge(transportadoras, on="TransportadoraID", how="left")
)
fato["Ano"] = fato["Data"].dt.year

# O frete vem repetido em todos os itens do mesmo pedido.
# Para não somar o mesmo frete várias vezes, usamos uma linha por pedido.
pedidos = fato.drop_duplicates("PedidoID")

total = fato["Vendas"].sum()
print(f"Base: {len(fato)} itens, {fato['PedidoID'].nunique()} pedidos, "
      f"{fato['Data'].min():%d/%m/%Y} a {fato['Data'].max():%d/%m/%Y}")
print(f"Faturamento total: {moeda(total)}")

# ---------------------------------------------------------------------------
# 4. ANÁLISE: uma consulta por pergunta
# ---------------------------------------------------------------------------
calcados_m = fato[fato["CategoriaNome"] == "Men´s Footwear"]

titulo("1. Os 10 maiores clientes em vendas")
imprimir(fato.groupby(["ClienteNome", "ClientePaís"])["Vendas"].sum().nlargest(10))

titulo("2. Os três maiores países em vendas")
imprimir(fato.groupby("ClientePaís")["Vendas"].sum().nlargest(3))

titulo("3. Categorias com maior faturamento no Brasil")
imprimir(fato[fato["ClientePaís"] == "Brazil"]
         .groupby("CategoriaNome")["Vendas"].sum().sort_values(ascending=False))

titulo("4. Despesa com frete por transportadora (frete contado uma vez por pedido)")
imprimir(pedidos.groupby("TransportadoraNome")["Frete"].sum().sort_values(ascending=False))
print(f"  (Somando a coluna sem tratar daria {moeda(fato['Frete'].sum())})")

titulo("5. Principais clientes de Men´s Footwear na Alemanha")
imprimir(calcados_m[calcados_m["ClientePaís"] == "Germany"]
         .groupby(["ClienteNome", "ClienteCidade"])["Vendas"].sum()
         .sort_values(ascending=False))

titulo("6. Vendedores que mais dão desconto nos EUA")
eua = (fato[fato["ClientePaís"] == "USA"]
       .groupby("VendedorNome")
       .agg(Desconto=("Desconto", "sum"), Vendas=("Vendas", "sum"))
       .sort_values("Desconto", ascending=False))
eua["% desconto"] = eua["Desconto"] / (eua["Vendas"] + eua["Desconto"]) * 100
for nome, linha in eua.iterrows():
    print(f"  {nome:<20} desconto {moeda(linha['Desconto']):>14}   "
          f"({linha['% desconto']:.1f}% do valor bruto)")

titulo("7. Fornecedores com maior margem de lucro em Womens wear")
feminino = (fato[fato["CategoriaNome"] == "Womens wear"]
            .groupby("FornecedorNome")
            .agg(Margem=("Margem Bruta", "sum"), Vendas=("Vendas", "sum"))
            .sort_values("Margem", ascending=False))
feminino["Margem %"] = feminino["Margem"] / feminino["Vendas"] * 100
for nome, linha in feminino.iterrows():
    print(f"  {nome:<20} margem {moeda(linha['Margem']):>14}   ({linha['Margem %']:.1f}%)")

titulo("8. Vendas por ano (2009 a 2012)")
anual = fato.groupby("Ano")["Vendas"].sum()
for ano, valor in anual.items():
    variacao = anual.pct_change()[ano] * 100
    extra = "" if pd.isna(variacao) else f"   ({variacao:+.1f}% sobre o ano anterior)"
    print(f"  {ano}  {moeda(valor):>16}{extra}")
print("  Conclusão: o faturamento cresce, mas o ritmo de crescimento cai.")
print("  Obs.: 2009 começa em 28/02 e 2012 termina em 06/11 (anos incompletos).")

titulo("9. Men´s Footwear em 2013")
if (calcados_m["Ano"] == 2013).sum() == 0:
    ultimo = int(fato["Ano"].max())
    print(f"  Não há vendas em 2013 na base. Mostrando o ano mais recente: {ultimo}")
else:
    ultimo = 2013
recorte = calcados_m[calcados_m["Ano"] == ultimo]
print("  Principais clientes:")
imprimir(recorte.groupby(["ClienteNome", "ClienteCidade"])["Vendas"].sum()
         .sort_values(ascending=False).head(10))
print("  Vendas por cidade:")
imprimir(recorte.groupby(["ClienteCidade", "ClientePaís"])["Vendas"].sum()
         .sort_values(ascending=False))

titulo("10. Vendas para cada país da Europa")
europa = (fato[fato["ClientePaís"].isin(EUROPA)]
          .groupby("ClientePaís")["Vendas"].sum().sort_values(ascending=False))
imprimir(europa)
print(f"  Total Europa: {moeda(europa.sum())} ({europa.sum() / total * 100:.1f}% do total)")

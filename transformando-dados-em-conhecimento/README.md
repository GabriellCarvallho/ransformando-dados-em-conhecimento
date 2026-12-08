# Transformando Dados em Conhecimento

Atividade da disciplina **Inteligência Empresarial** (CST em Sistemas para Internet, IFPB), Prof. Paulo Roberto Santos Costa.
Aluno: **Gabriel Pereira de Carvalho**

O Departamento de Vendas enviou quatro planilhas e dez perguntas de negócio. Este repositório tem o script que responde as perguntas a partir desses dados. A apresentação com os resultados foi entregue junto, no Classroom.

## Como executar

```bash
pip install -r requirements.txt
python analise_vendas.py
```

O script lê as planilhas da pasta `dados/` e imprime no terminal a resposta de cada pergunta.

## Estratégia

Usei Python com pandas, seguindo as etapas do processo de BI vistas na disciplina:

1. **Coleta:** leitura das planilhas `Vendas Globais`, `vendedores`, `fornecedores` e `transportadoras`.
2. **Avaliação:** a base não tem nulos nem linhas duplicadas, e a regra `Vendas = Vendas Custo + Margem Bruta` se confirma em todas as linhas.
3. **Armazenagem:** as vendas formam a tabela fato. Ela foi ligada às dimensões Vendedor, Fornecedor e Transportadora pelos IDs, como num esquema estrela.
4. **Análise:** uma consulta (filtro e `groupby`) para cada pergunta.
5. **Disseminação:** os resultados viraram rankings e gráficos na apresentação.

Alguns tratamentos foram necessários:

- **Frete:** o valor vem repetido em cada item do pedido, então ele é contado uma vez por pedido. Somar a coluna direto daria US$ 109.513,34 em vez de US$ 41.937,14.
- **Ano:** foi extraído da coluna `Data`.
- **Europa:** a região foi definida por uma lista de 15 países.

## Resumo das respostas

| # | Pergunta | Resposta |
|---|----------|----------|
| 1 | 10 maiores clientes | Grunewald, Th Fashing, Boleros, Champes, The Corner Store, Eintrach GS, Don Balón, Warp AG, Rode & Vite, Boombastic |
| 2 | 3 maiores países | Alemanha (US$ 519,6 mil), EUA (US$ 186,3 mil), França (US$ 175,6 mil) |
| 3 | Categorias no Brasil | Womens wear lidera, com US$ 60,9 mil (51% do país) |
| 4 | Frete por transportadora | Global Express US$ 26.886,73 · General Shipping US$ 8.447,63 · Great Logistics US$ 6.602,78 |
| 5 | Men´s Footwear na Alemanha | Grunewald, Gluderstedt e Boombastic |
| 6 | Descontos nos EUA | Gael Monfils dá o maior desconto em valor; Martina Hingis, o maior em proporção (9,2%) |
| 7 | Margem em Womens wear | Pälsii Sports (US$ 81,8 mil) |
| 8 | Vendas em 2009 e tendência | US$ 87.666,29. O faturamento cresce, mas desacelera (+323%, +73%, +6,4%) |
| 9 | Men´s Footwear em 2013 | Não há vendas em 2013 (a base termina em 06/11/2012). O script mostra 2012 |
| 10 | Vendas por país da Europa | 15 países, total de US$ 1,26 mi (70% do faturamento). A Alemanha lidera |

## Tempo gasto

| Etapa | Tempo |
|-------|-------|
| Análise dos requisitos | 1h |
| Preparação da infraestrutura | 40 min |
| Implementação da solução | 3h30 |
| **Total** | **5h10** |

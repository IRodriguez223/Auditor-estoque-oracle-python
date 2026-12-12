# Auditor de Estoque e Preços (Oracle SQL + Python)

Projeto prático de auditoria operacional de varejo que identifica inconsistências de estoque e precificação entre lojas, combinando modelagem e regras de negócio em **Oracle SQL** com automação e geração de relatórios em **Python**.

---

## Problema Resolvido

Na operação diária de lojas e redes de supermercados, erros de cadastro ou movimentação geram perdas financeiras e ruptura de gôndola. Este projeto automatiza a detecção de cinco cenários críticos:

- **Preço Zerado (`CRITICO - PRECO ZERADO`):** Produto ativo com preço de venda igual ou inferior a zero.
- **Margem Negativa (`CRITICO - MARGEM NEGATIVA`):** Preço de venda menor que o preço de custo.
- **Saldo Nulo (`ATENCAO - SALDO NULO`):** Registro de estoque sem valor numérico (`NULL`) no sistema.
- **Saldo Negativo (`ATENCAO - SALDO NEGATIVO`):** Divergência física/contábil indicando furo de estoque.
- **Sem Giro Recente (`ATENCAO - SEM GIRO RECENTE`):** Produtos sem movimentação há mais de 1 dia.

---

## Estrutura do Projeto

- **`schema_oracle.sql`:** Script Oracle SQL com criação das tabelas (`LOJAS`, `PRODUTOS`, `ESTOQUE_LOJA`), chaves primárias/estrangeiras, trava de integridade (`CHECK`) e massa de dados de teste.
- **`auditoria_regras.sql`:** Consulta analítica em Oracle SQL com `INNER JOIN`, `NVL`, `TRUNC(SYSDATE)` e `CASE WHEN`.
- **`auditor_estoque.py`:** Script Python que conecta ao Oracle via `oracledb` (com fallback automático para modo simulação caso não haja banco ativo configurado) e exporta os resultados para análise.
- **`relatorio_auditoria.csv` / `relatorio_auditoria.html`:** Relatórios gerados automaticamente para conferência rápida em planilha ou navegador.

---

## Como Executar

1. **Banco de Dados (Oracle Live SQL ou instância local):**
   - Execute o arquivo `schema_oracle.sql` para criar o esquema e inserir os dados de exemplo, e depois `auditoria_regras.sql` para rodar a consulta de auditoria.

2. **Automação em Python:**
   - Na pasta do projeto, execute:
     ```bash
     python auditor_estoque.py
     ```
     *(No Windows, caso utilize o launcher padrão, execute `py auditor_estoque.py`.)*
   - Para conectar a um banco Oracle real, defina as variáveis de ambiente `ORACLE_USER`, `ORACLE_PASSWORD` e `ORACLE_DSN` (opcional: instale o driver com `pip install oracledb`).

---

## Tecnologias Utilizadas

- **Oracle SQL** (`DDL`, `DML`, `JOIN`, `NVL`, `CASE WHEN`, `SYSDATE`)
- **Python 3** (`csv`, `datetime`, `os`, `oracledb`)
- **HTML5 / CSS3** (geração automática de relatório visual)

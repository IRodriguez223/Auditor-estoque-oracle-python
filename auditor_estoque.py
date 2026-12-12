import csv
import os
from datetime import datetime, timedelta

try:
    import oracledb
    ORACLE_LIB_DISPONIVEL = True
except ImportError:
    ORACLE_LIB_DISPONIVEL = False


SQL_AUDITORIA = """
SELECT
    l.NOME_LOJA,
    p.COD_PRODUTO,
    p.DESCRICAO,
    NVL(e.QTD_SALDO, 0) AS SALDO_TRATADO,
    p.PRECO_CUSTO,
    p.PRECO_VENDA,
    TO_CHAR(e.ULTIMA_MOVIMENTACAO, 'DD/MM/YYYY') AS DT_ULT_MOV,
    CASE
        WHEN NVL(p.PRECO_VENDA, 0) <= 0 THEN 'CRITICO - PRECO ZERADO'
        WHEN p.PRECO_VENDA < p.PRECO_CUSTO THEN 'CRITICO - MARGEM NEGATIVA'
        WHEN e.QTD_SALDO IS NULL THEN 'ATENCAO - SALDO NULO'
        WHEN e.QTD_SALDO < 0 THEN 'ATENCAO - SALDO NEGATIVO'
        WHEN e.ULTIMA_MOVIMENTACAO < TRUNC(SYSDATE) - 3 THEN 'ATENCAO - SEM GIRO RECENTE'
        ELSE 'OK'
    END AS STATUS_AUDITORIA
FROM ESTOQUE_LOJA e
INNER JOIN LOJAS l
    ON e.ID_LOJA = l.ID_LOJA
INNER JOIN PRODUTOS p
    ON e.COD_PRODUTO = p.COD_PRODUTO
ORDER BY l.NOME_LOJA, p.COD_PRODUTO
"""


def classificar_item(loja, cod, descricao, saldo_raw, custo, venda, dt_mov):
    saldo = 0 if saldo_raw is None else saldo_raw
    custo = float(custo)
    venda = float(venda if venda is not None else 0.0)
    hoje = datetime.now().date()

    if venda <= 0:
        status = "CRITICO - PRECO ZERADO"
    elif venda < custo:
        status = "CRITICO - MARGEM NEGATIVA"
    elif saldo_raw is None:
        status = "ATENCAO - SALDO NULO"
    elif saldo < 0:
        status = "ATENCAO - SALDO NEGATIVO"
    elif dt_mov < (hoje - timedelta(days=3)):
        status = "ATENCAO - SEM GIRO RECENTE"
    else:
        status = "OK"

    return {
        "loja": loja,
        "cod_produto": cod,
        "descricao": descricao,
        "saldo": saldo,
        "custo": f"{custo:.2f}",
        "venda": f"{venda:.2f}",
        "dt_ult_mov": dt_mov.strftime("%d/%m/%Y"),
        "status": status,
    }


def obter_dados_simulacao():
    hoje = datetime.now().date()
    registros_brutos = [
        ("Loja Centro", 101, "Arroz Branco 5kg", 45, 18.50, 24.90, hoje),
        ("Loja Centro", 102, "Feijão Carioca 1kg", None, 6.20, 8.50, hoje - timedelta(days=2)),
        ("Loja Centro", 103, "Azeite Extra Virgem 500ml", 12, 34.00, 29.90, hoje - timedelta(days=1)),
        ("Loja Retiro", 104, "Café Torrado 500g", 30, 14.00, 0.00, hoje),
        ("Loja Retiro", 105, "Leite Integral 1L", -4, 3.80, 5.20, hoje - timedelta(days=5)),
    ]
    return [classificar_item(*item) for item in registros_brutos]


def buscar_dados_oracle():
    usuario = os.getenv("ORACLE_USER")
    senha = os.getenv("ORACLE_PASSWORD")
    dsn = os.getenv("ORACLE_DSN")

    if not (ORACLE_LIB_DISPONIVEL and usuario and senha and dsn):
        return None, "Variáveis de ambiente Oracle não configuradas; usando modo simulação."

    try:
        with oracledb.connect(user=usuario, password=senha, dsn=dsn) as conn:
            with conn.cursor() as cursor:
                cursor.execute(SQL_AUDITORIA)
                linhas = cursor.fetchall()
                resultados = []
                for loja, cod, desc, saldo, custo, venda, dt_str, status in linhas:
                    resultados.append({
                        "loja": loja,
                        "cod_produto": cod,
                        "descricao": desc,
                        "saldo": saldo,
                        "custo": f"{float(custo):.2f}",
                        "venda": f"{float(venda):.2f}",
                        "dt_ult_mov": dt_str,
                        "status": status,
                    })
                return resultados, "Conectado ao Oracle com sucesso."
    except Exception as erro:
        return None, f"Falha na conexão Oracle ({erro}); usando modo simulação."


def exportar_csv(dados, caminho="relatorio_auditoria.csv"):
    campos = ["loja", "cod_produto", "descricao", "saldo", "custo", "venda", "dt_ult_mov", "status"]
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()
        escritor.writerows(dados)


def exportar_html(dados, caminho="relatorio_auditoria.html"):
    linhas_html = []
    for item in dados:
        status = item["status"]
        if status.startswith("CRITICO"):
            cor_fundo = "#fde8e8"
            cor_texto = "#9b1c1c"
        elif status.startswith("ATENCAO"):
            cor_fundo = "#fef3c7"
            cor_texto = "#92400e"
        else:
            cor_fundo = "#def7ec"
            cor_texto = "#03543f"

        linhas_html.append(f"""
        <tr>
            <td>{item["loja"]}</td>
            <td>{item["cod_produto"]}</td>
            <td>{item["descricao"]}</td>
            <td>{item["saldo"]}</td>
            <td>R$ {item["custo"]}</td>
            <td>R$ {item["venda"]}</td>
            <td>{item["dt_ult_mov"]}</td>
            <td style="background:{cor_fundo}; color:{cor_texto}; font-weight:bold;">{status}</td>
        </tr>
        """)

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Relatório de Auditoria de Estoque e Preços</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 24px; background: #f8fafc; color: #1e293b; }}
  h1 {{ margin-bottom: 6px; }}
  p {{ color: #475569; margin-top: 0; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
  th, td {{ padding: 10px 12px; border: 1px solid #e2e8f0; text-align: left; font-size: 14px; }}
  th {{ background: #0f172a; color: #fff; }}
</style>
</head>
<body>
  <h1>Auditoria de Estoque e Preços</h1>
  <p>Gerado em: {datetime.now().strftime("%d/%m/%Y %H:%M")}</p>
  <table>
    <thead>
      <tr>
        <th>Loja</th>
        <th>Cód.</th>
        <th>Produto</th>
        <th>Saldo</th>
        <th>Custo</th>
        <th>Venda</th>
        <th>Últ. Mov.</th>
        <th>Status</th>
      </tr>
    </thead>
    <tbody>
      {"".join(linhas_html)}
    </tbody>
  </table>
</body>
</html>
"""
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(html)


def main():
    dados, motivo = buscar_dados_oracle()
    print(f"[INFO] {motivo}")
    if dados is None:
        dados = obter_dados_simulacao()

    exportar_csv(dados)
    exportar_html(dados)

    print("\n--- RESUMO DA AUDITORIA ---")
    for item in dados:
        print(f"{item['loja']} | {item['cod_produto']} - {item['descricao']} | Saldo: {item['saldo']} | {item['status']}")

    print("\nArquivos gerados: relatorio_auditoria.csv e relatorio_auditoria.html")


if __name__ == "__main__":
    main()
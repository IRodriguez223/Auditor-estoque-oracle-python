-- 1. Tabela de Lojas
CREATE TABLE LOJAS (
    ID_LOJA NUMBER PRIMARY KEY,
    NOME_LOJA VARCHAR2(100) NOT NULL,
    CIDADE VARCHAR2(50) NOT NULL
);

-- 2. Tabela de Produtos (com trava para não aceitar custo negativo)
CREATE TABLE PRODUTOS (
    COD_PRODUTO NUMBER PRIMARY KEY,
    DESCRICAO VARCHAR2(150) NOT NULL,
    CATEGORIA VARCHAR2(50),
    PRECO_CUSTO NUMBER(10, 2) CHECK (PRECO_CUSTO >= 0),
    PRECO_VENDA NUMBER(10, 2)
);

-- 3. Tabela de Estoque por Loja
CREATE TABLE ESTOQUE_LOJA (
    ID_REGISTRO NUMBER PRIMARY KEY,
    ID_LOJA NUMBER REFERENCES LOJAS(ID_LOJA),
    COD_PRODUTO NUMBER REFERENCES PRODUTOS(COD_PRODUTO),
    QTD_SALDO NUMBER,
    ULTIMA_MOVIMENTACAO DATE DEFAULT SYSDATE
);

-- Inserindo Lojas de exemplo
INSERT INTO LOJAS VALUES (1, 'Loja Centro', 'Volta Redonda');
INSERT INTO LOJAS VALUES (2, 'Loja Retiro', 'Volta Redonda');

-- Inserindo Produtos (com erros propositais para nossa auditoria pegar!)
INSERT INTO PRODUTOS VALUES (101, 'Arroz Branco 5kg', 'Mercearia', 18.50, 24.90);
INSERT INTO PRODUTOS VALUES (102, 'Feijão Carioca 1kg', 'Mercearia', 6.20, 8.50);
INSERT INTO PRODUTOS VALUES (103, 'Azeite Extra Virgem 500ml', 'Mercearia', 34.00, 29.90); -- Erro: Margem negativa (custo > venda)
INSERT INTO PRODUTOS VALUES (104, 'Café Torrado 500g', 'Matinais', 14.00, 0.00); -- Erro: Preço zerado
INSERT INTO PRODUTOS VALUES (105, 'Leite Integral 1L', 'Laticínios', 3.80, 5.20);

-- Inserindo Saldos de Estoque (com saldo nulo e negativo propositais)
INSERT INTO ESTOQUE_LOJA VALUES (1, 1, 101, 45, SYSDATE);
INSERT INTO ESTOQUE_LOJA VALUES (2, 1, 102, NULL, SYSDATE - 2); -- Erro: Saldo NULO no sistema
INSERT INTO ESTOQUE_LOJA VALUES (3, 1, 103, 12, SYSDATE - 1);
INSERT INTO ESTOQUE_LOJA VALUES (4, 2, 104, 30, SYSDATE);
INSERT INTO ESTOQUE_LOJA VALUES (5, 2, 105, -4, SYSDATE - 5); -- Erro: Saldo negativo (furo de estoque)

COMMIT;
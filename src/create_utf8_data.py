#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para recriar dados sem acentos para evitar problemas de codificação
"""

import subprocess
import time
import json

def execute_trino_query_complete(query, user="admin"):
    """Executa uma query no Trino e segue nextUri até obter resultado final"""
    
    print(f"Executando: {query}")
    
    try:
        # Primeira requisição
        cmd = [
            "curl", "-s", "-H", f"X-Trino-User: {user}", 
            "-X", "POST", "-d", query, 
            "http://localhost:8080/v1/statement"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode != 0:
            print(f"Erro ao executar query: {result.stderr}")
            return False
            
        response = json.loads(result.stdout)
        
        # Seguir nextUri até obter resultado final
        while 'nextUri' in response and 'error' not in response:
            time.sleep(0.1)
            
            next_cmd = ["curl", "-s", "-H", f"X-Trino-User: {user}", response['nextUri']]
            next_result = subprocess.run(next_cmd, capture_output=True, text=True, timeout=30)
            
            if next_result.returncode != 0:
                print(f"Erro ao seguir nextUri: {next_result.stderr}")
                return False
                
            response = json.loads(next_result.stdout)
        
        if "error" in response:
            print(f"Erro na query: {response['error']['message']}")
            return False
            
        print("Query executada com sucesso")
        return True
        
    except Exception as e:
        print(f"Erro inesperado: {e}")
        return False

def recreate_data():
    print("RECRIANDO DADOS SEM ACENTOS")
    print("=" * 40)
    
    time.sleep(2)
    
    # Limpar e recriar dados
    queries = [
        "DROP TABLE IF EXISTS nessie.retail_db.customers",
        "DROP TABLE IF EXISTS nessie.retail_db.products",
        
        """CREATE TABLE nessie.retail_db.customers (
            id BIGINT,
            name VARCHAR,
            email VARCHAR,
            city VARCHAR
        )""",
        
        """CREATE TABLE nessie.retail_db.products (
            id BIGINT,
            name VARCHAR,
            category VARCHAR,
            price DOUBLE
        )""",
        
        """INSERT INTO nessie.retail_db.customers VALUES
        (1, 'Joao Silva', 'joao@email.com', 'Sao Paulo'),
        (2, 'Maria Santos', 'maria@email.com', 'Rio de Janeiro'),
        (3, 'Pedro Costa', 'pedro@email.com', 'Belo Horizonte'),
        (4, 'Ana Oliveira', 'ana@email.com', 'Salvador'),
        (5, 'Carlos Pereira', 'carlos@email.com', 'Brasilia')""",
        
        """INSERT INTO nessie.retail_db.products VALUES
        (1, 'Notebook Dell', 'Eletronicos', 2500.00),
        (2, 'Mouse Logitech', 'Eletronicos', 50.00),
        (3, 'Cadeira Gamer', 'Moveis', 800.00),
        (4, 'Monitor Samsung', 'Eletronicos', 1200.00),
        (5, 'Teclado Mecanico', 'Eletronicos', 300.00)"""
    ]
    
    for query in queries:
        execute_trino_query_complete(query)
        time.sleep(1)
    
    print("\nDADOS RECRIADOS COM SUCESSO!")
    print("Agora teste na interface web: http://localhost:3000")

if __name__ == "__main__":
    recreate_data()
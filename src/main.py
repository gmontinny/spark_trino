#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script principal para testar a integração Trino + Nessie + Iceberg
"""

import subprocess
import time
import json

def execute_trino_query(query, user="admin"):
    """Executa uma query no Trino seguindo nextUri até obter resultado final"""
    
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
        
        # Verificar se há erro na resposta final
        if "error" in response:
            print(f"Erro na query: {response['error']['message']}")
            return False
            
        print("Query executada com sucesso")
        return True
        
    except Exception as e:
        print(f"Erro inesperado: {e}")
        return False

def main():
    """Função principal para testar a integração"""
    print("TESTANDO INTEGRACAO TRINO + NESSIE + ICEBERG")
    print("=" * 50)
    
    # Aguardar serviços estarem prontos
    print("Aguardando servicos estarem prontos...")
    time.sleep(3)
    
    # Lista de queries para testar
    test_queries = [
        "SHOW CATALOGS",
        "SHOW SCHEMAS FROM nessie", 
        "SHOW TABLES FROM nessie.retail_db",
        "SELECT COUNT(*) FROM nessie.retail_db.customers",
        "SELECT COUNT(*) FROM nessie.retail_db.products",
        "SELECT * FROM nessie.retail_db.customers LIMIT 3",
        "SELECT * FROM nessie.retail_db.products LIMIT 3",
        """SELECT 
            c.name as customer_name, 
            p.name as product_name,
            p.price
        FROM nessie.retail_db.customers c
        CROSS JOIN nessie.retail_db.products p
        WHERE c.id = 1 AND p.id = 1""",
        """SELECT 
            category,
            COUNT(*) as total_products,
            AVG(price) as avg_price
        FROM nessie.retail_db.products
        GROUP BY category"""
    ]
    
    success_count = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Teste:")
        if execute_trino_query(query):
            success_count += 1
            print("SUCESSO")
        else:
            print("FALHA")
        time.sleep(1)
    
    # Resumo final
    print("\n" + "=" * 50)
    print("RESUMO DOS TESTES")
    print("=" * 50)
    print(f"Resultado: {success_count}/{len(test_queries)} queries executadas com sucesso")
    
    if success_count == len(test_queries):
        print("\nTODOS OS TESTES PASSARAM!")
        print("A integracao Trino + Nessie + Iceberg esta funcionando!")
    else:
        print(f"\n{len(test_queries) - success_count} TESTE(S) FALHARAM")
        print("Execute 'python src/create_utf8_data.py' para criar os dados")
    
    print("\nProximos passos:")
    print("1. Interface web: cd web-interface && python server.py")
    print("2. Acesse: http://localhost:3000")
    print("3. Trino UI: http://localhost:8080")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor web simples para interface Trino
"""

import subprocess
import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.parse
import os

class TrinoHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/execute':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                query = data.get('query', '')
                
                # Executar query via curl
                result = self.execute_trino_query(query)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}, ensure_ascii=False).encode('utf-8'))
        else:
            super().do_POST()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def execute_trino_query(self, query):
        try:
            # Primeira requisição
            cmd = [
                "curl", "-s", "-H", "X-Trino-User: admin", 
                "-X", "POST", "-d", query, 
                "http://localhost:8080/v1/statement"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, encoding='utf-8')
            
            if result.returncode != 0:
                return {'error': f'Erro ao executar: {result.stderr}'}
                
            response = json.loads(result.stdout)
            
            if "error" in response:
                return {'error': response['error']['message']}
            
            # Coletar todos os dados seguindo nextUri
            all_data = []
            columns = response.get('columns', [])
            
            # Adicionar dados da primeira resposta
            if 'data' in response:
                all_data.extend(response['data'])
            
            # Seguir nextUri para obter todos os resultados
            while 'nextUri' in response:
                next_cmd = ["curl", "-s", "-H", "X-Trino-User: admin", response['nextUri']]
                next_result = subprocess.run(next_cmd, capture_output=True, text=True, timeout=30, encoding='utf-8')
                
                if next_result.returncode != 0:
                    break
                    
                response = json.loads(next_result.stdout)
                
                if "error" in response:
                    return {'error': response['error']['message']}
                
                # Adicionar dados desta resposta
                if 'data' in response:
                    all_data.extend(response['data'])
                
                # Atualizar colunas se necessário
                if 'columns' in response and not columns:
                    columns = response['columns']
            
            # Retornar resultados
            if all_data or columns:
                return {
                    'columns': [col['name'] for col in columns] if columns else [],
                    'rows': all_data
                }
            else:
                return {'rows': [], 'columns': []}
                
        except Exception as e:
            return {'error': str(e)}

def run_server():
    os.chdir(os.path.dirname(__file__))
    server = HTTPServer(('localhost', 3000), TrinoHandler)
    print("Servidor rodando em http://localhost:3000")
    print("Acesse a interface web para executar queries SQL")
    server.serve_forever()

if __name__ == "__main__":
    run_server()
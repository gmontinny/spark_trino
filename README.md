# Data Lake com Trino + Nessie + Iceberg + MinIO

Stack completa de data lake moderno com controle de versão e consultas SQL distribuídas.

## 🚀 Início Rápido

### 1. Iniciar Serviços
```bash
docker-compose up -d
```

### 2. Configurar Dados
```bash
python src/create_utf8_data.py
```

### 3. Testar Integração
```bash
python src/main.py
```

### 4. Interface Web
```bash
cd web-interface
python server.py
```
**Acesse:** http://localhost:3000

## 🌐 Interfaces Disponíveis

| Interface | URL | Descrição |
|-----------|-----|-----------|
| **SQL Web** | http://localhost:3000 | Interface otimizada para queries |
| **Trino UI** | http://localhost:8080 | Interface nativa do Trino |
| **MinIO Console** | http://localhost:9001 | Gerenciamento de storage (admin/admin) |

## 📊 Queries de Exemplo

```sql
-- Estrutura
SHOW CATALOGS;
SHOW SCHEMAS FROM nessie;
SHOW TABLES FROM nessie.retail_db;

-- Consultas
SELECT * FROM nessie.retail_db.customers LIMIT 5;
SELECT * FROM nessie.retail_db.products WHERE category = 'Eletronicos';

-- Análises
SELECT category, COUNT(*) as total, AVG(price) as preco_medio
FROM nessie.retail_db.products 
GROUP BY category;

-- Inserção
INSERT INTO nessie.retail_db.customers 
VALUES (10, 'Novo Cliente', 'novo@email.com', 'Cidade');
```

## 🏗️ Arquitetura

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    Trino    │────│   Nessie    │────│   Iceberg   │
│  (Queries)  │    │ (Versioning)│    │  (Tables)   │
└─────────────┘    └─────────────┘    └─────────────┘
       │                                      │
       └──────────────────┬───────────────────┘
                          │
                   ┌─────────────┐
                   │    MinIO    │
                   │ (S3 Storage)│
                   └─────────────┘
```

## 📁 Estrutura do Projeto

```
spark_trino/
├── docker-compose.yaml          # Orquestração dos serviços
├── src/
│   ├── main.py                  # Script de teste principal
│   └── create_utf8_data.py      # Criação de dados de exemplo
├── web-interface/
│   ├── index.html               # Interface web otimizada
│   └── server.py                # Servidor web Python
├── trino-config/                # Configurações do Trino
├── hive-metastore/              # Container do Hive Metastore
├── minio-init/                  # Inicialização do MinIO
└── README.md                    # Este arquivo
```

## 🔧 Comandos Úteis

### Gerenciar Serviços
```bash
# Parar todos os serviços
docker-compose down

# Reiniciar serviços
docker-compose restart

# Ver logs
docker-compose logs trino
docker-compose logs nessie
```

### Verificar Status
```bash
# Saúde dos serviços
curl http://localhost:8080/v1/info      # Trino
curl http://localhost:19120/api/v1/config  # Nessie
curl http://localhost:9000/minio/health/live  # MinIO

# Testar integração
python src/main.py
```

## ✅ Status da Integração

- ✅ **Trino**: Motor SQL distribuído funcionando
- ✅ **Nessie**: Controle de versão de dados ativo
- ✅ **Iceberg**: Formato de tabela operacional
- ✅ **MinIO**: Storage S3-compatível configurado
- ✅ **Hive Metastore**: Catálogo de metadados funcional
- ✅ **Interface Web**: UI otimizada para queries

## 🚨 Solução de Problemas

### Serviços não iniciam
```bash
docker-compose down --volumes
docker-compose up -d
```

### "Schema does not exist"
```bash
python src/create_utf8_data.py
```

### Interface web sem resultados
- Verifique se o servidor está rodando: `python web-interface/server.py`
- Teste queries básicas primeiro: `SHOW CATALOGS`

### Problemas de encoding
- Os dados foram criados sem acentos para evitar problemas UTF-8
- Use `create_utf8_data.py` para recriar dados limpos

## 📚 Próximos Passos

1. **Explorar Nessie**: Branches e tags para versionamento
2. **Spark Integration**: Adicionar Apache Spark para ETL
3. **Governança**: Implementar políticas de acesso
4. **Monitoramento**: Adicionar métricas e alertas
5. **Performance**: Otimizar queries e particionamento
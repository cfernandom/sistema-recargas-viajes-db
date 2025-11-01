#!/bin/bash
set -e

# Esperar a que SQL Server esté listo
echo "Esperando a que SQL Server esté listo..."
sleep 30s

# Verificar que SQL Server esté respondiendo
for i in {1..50}; do
    if /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -C -Q "SELECT 1" &> /dev/null; then
        echo "SQL Server está listo!"
        break
    fi
    echo "Esperando a SQL Server... intento $i/50"
    sleep 2
done

# Ejecutar scripts de inicialización
echo "Ejecutando scripts de inicialización..."
for f in /docker-entrypoint-initdb.d/*.sql; do
    if [ -f "$f" ]; then
        echo "========================================"
        echo "Ejecutando: $f"
        
        # El primer script (000-init-db.sql) crea la base de datos, no necesita -d
        # Los demás scripts necesitan ejecutarse en la base de datos 'viajes'
        if [[ "$f" == *"000-init-db.sql"* ]]; then
            echo "Creando base de datos..."
            /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -C -b -i "$f"
        else
            echo "Ejecutando en base de datos 'viajes'..."
            /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -C -b -d viajes -i "$f"
        fi
        
        if [ $? -eq 0 ]; then
            echo "✓ Script $f ejecutado exitosamente"
        else
            echo "✗ Error ejecutando $f (código de salida: $?)"
            exit 1
        fi
        echo "========================================"
    fi
done

echo ""
echo "✓ Inicialización completada exitosamente."
echo ""

#!/bin/bash

# Script para restaurar backups comprimidos de PostgreSQL y SQL Server
# Uso: ./scripts/restore.sh [postgresql|sqlserver] <archivo_backup>

set -e  # Salir si hay algún error

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Directorio de backups
BACKUP_DIR="/home/cfernandom/proyectos/postgres/sistema-recargas-viajes-db/backups"

# Cargar variables de entorno
if [ -f .env ]; then
    while IFS='=' read -r key value; do
        if [[ $key =~ ^(POSTGRES_|MSSQL_) && ! $key =~ ^# ]]; then
            export "$key=$value"
        fi
    done < .env
fi

# Función para mostrar uso
show_usage() {
    echo "Uso: $0 [postgresql|sqlserver] <archivo_backup>"
    echo ""
    echo "Argumentos:"
    echo "  postgresql  - Restaurar backup de PostgreSQL"
    echo "  sqlserver   - Restaurar backup de SQL Server"
    echo "  archivo     - Nombre del archivo de backup (con o sin ruta completa)"
    echo ""
    echo "Ejemplos:"
    echo "  $0 postgresql viajes_postgres_20231102_120000.sql.gz"
    echo "  $0 sqlserver viajes_sqlserver_20231102_120000.bak.gz"
    echo "  $0 postgresql ${BACKUP_DIR}/viajes_postgres_20231102_120000.sql.gz"
    echo ""
    echo "Backups disponibles:"
    list_available_backups
}

# Función para listar backups disponibles
list_available_backups() {
    echo ""
    echo "PostgreSQL:"
    if ls "${BACKUP_DIR}"/viajes_postgres_*.sql.gz 1> /dev/null 2>&1; then
        ls -1 "${BACKUP_DIR}"/viajes_postgres_*.sql.gz | xargs -n1 basename | sed 's/^/  - /'
    else
        echo "  (ninguno)"
    fi

    echo ""
    echo "SQL Server:"
    if ls "${BACKUP_DIR}"/viajes_sqlserver_*.bak.gz 1> /dev/null 2>&1; then
        ls -1 "${BACKUP_DIR}"/viajes_sqlserver_*.bak.gz | xargs -n1 basename | sed 's/^/  - /'
    else
        echo "  (ninguno)"
    fi
    echo ""
}

# Función para confirmar acción
confirm_action() {
    local db_type=$1
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}⚠️  ADVERTENCIA ⚠️${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${RED}Esta operación eliminará TODOS los datos actuales de la base de datos ${db_type}${NC}"
    echo -e "${RED}y los reemplazará con los datos del backup.${NC}"
    echo ""
    read -p "¿Estás seguro de que deseas continuar? (sí/no): " -r
    echo ""
    if [[ ! $REPLY =~ ^[Ss]í|[Ss][Ii]$ ]]; then
        echo "Operación cancelada"
        exit 0
    fi
}

# Función para restaurar PostgreSQL
restore_postgresql() {
    local BACKUP_FILE=$1
    local TEMP_FILE="/tmp/$(basename ${BACKUP_FILE} .gz)"

    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Restaurando backup de PostgreSQL...${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    # Verificar que el archivo existe
    if [ ! -f "$BACKUP_FILE" ]; then
        echo -e "${RED}Error: El archivo ${BACKUP_FILE} no existe${NC}"
        exit 1
    fi

    # Verificar que el contenedor esté corriendo
    if ! docker ps | grep -q postgresql; then
        echo -e "${RED}Error: El contenedor PostgreSQL no está corriendo${NC}"
        exit 1
    fi

    confirm_action "PostgreSQL (${POSTGRES_DB})"

    echo "Descomprimiendo backup..."
    gunzip -c "$BACKUP_FILE" > "$TEMP_FILE"

    echo "Eliminando conexiones activas..."
    docker exec postgresql psql -U "${POSTGRES_USER}" -d postgres -c \
        "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '${POSTGRES_DB}' AND pid <> pg_backend_pid();" 2>/dev/null || true

    echo "Eliminando base de datos existente..."
    docker exec postgresql psql -U "${POSTGRES_USER}" -d postgres -c "DROP DATABASE IF EXISTS ${POSTGRES_DB};"

    echo "Creando nueva base de datos..."
    docker exec postgresql psql -U "${POSTGRES_USER}" -d postgres -c "CREATE DATABASE ${POSTGRES_DB};"

    echo "Restaurando datos..."
    docker exec -i postgresql psql -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" < "$TEMP_FILE"

    echo "Limpiando archivos temporales..."
    rm -f "$TEMP_FILE"

    echo -e "${GREEN}✓ Restauración de PostgreSQL completada exitosamente${NC}"
    echo ""
}

# Función para restaurar SQL Server
restore_sqlserver() {
    local BACKUP_FILE=$1
    local TEMP_FILE="/tmp/$(basename ${BACKUP_FILE} .gz)"
    local CONTAINER_BACKUP_FILE="/var/opt/mssql/backup/restore_temp.bak"

    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Restaurando backup de SQL Server...${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    # Verificar que el archivo existe
    if [ ! -f "$BACKUP_FILE" ]; then
        echo -e "${RED}Error: El archivo ${BACKUP_FILE} no existe${NC}"
        exit 1
    fi

    # Verificar que el contenedor esté corriendo
    if ! docker ps | grep -q sql1; then
        echo -e "${RED}Error: El contenedor SQL Server no está corriendo${NC}"
        exit 1
    fi

    confirm_action "SQL Server (${MSSQL_DATABASE})"

    echo "Descomprimiendo backup..."
    gunzip -c "$BACKUP_FILE" > "$TEMP_FILE"

    echo "Copiando backup al contenedor..."
    docker cp "$TEMP_FILE" "sql1:${CONTAINER_BACKUP_FILE}"

    echo "Cerrando conexiones activas..."
    docker exec sql1 /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "${MSSQL_PASSWORD}" -C -Q \
        "ALTER DATABASE ${MSSQL_DATABASE} SET SINGLE_USER WITH ROLLBACK IMMEDIATE;" 2>/dev/null || true

    echo "Restaurando base de datos..."
    docker exec sql1 /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "${MSSQL_PASSWORD}" -C -Q \
        "RESTORE DATABASE ${MSSQL_DATABASE} FROM DISK = '${CONTAINER_BACKUP_FILE}' WITH REPLACE, STATS = 10;"

    echo "Configurando modo multi-usuario..."
    docker exec sql1 /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "${MSSQL_PASSWORD}" -C -Q \
        "ALTER DATABASE ${MSSQL_DATABASE} SET MULTI_USER;"

    echo "Limpiando archivos temporales..."
    rm -f "$TEMP_FILE"
    docker exec sql1 rm -f "${CONTAINER_BACKUP_FILE}"

    echo -e "${GREEN}✓ Restauración de SQL Server completada exitosamente${NC}"
    echo ""
}

# Main
main() {
    if [ $# -lt 2 ]; then
        show_usage
        exit 1
    fi

    local DB_TYPE=$1
    local BACKUP_FILE=$2

    # Si el archivo no tiene ruta completa, asumir que está en BACKUP_DIR
    if [[ "$BACKUP_FILE" != /* ]]; then
        BACKUP_FILE="${BACKUP_DIR}/${BACKUP_FILE}"
    fi

    echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  Sistema de Restauración - Viajes DB   ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
    echo ""

    case "$DB_TYPE" in
        postgresql)
            restore_postgresql "$BACKUP_FILE"
            ;;
        sqlserver)
            restore_sqlserver "$BACKUP_FILE"
            ;;
        *)
            echo -e "${RED}Error: Tipo de base de datos inválido '${DB_TYPE}'${NC}"
            echo ""
            show_usage
            exit 1
            ;;
    esac

    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}¡Proceso de restauración completado!${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

main "$@"

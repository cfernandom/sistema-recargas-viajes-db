#!/bin/bash

# Script para generar backups comprimidos de PostgreSQL y SQL Server
# Uso: ./scripts/backup.sh [postgresql|sqlserver|all]

set -e  # Salir si hay algún error

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Directorio de backups
BACKUP_DIR="/home/cfernandom/proyectos/postgres/sistema-recargas-viajes-db/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Crear directorio de backups si no existe
mkdir -p "$BACKUP_DIR"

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
    echo "Uso: $0 [postgresql|sqlserver|all]"
    echo ""
    echo "Opciones:"
    echo "  postgresql  - Generar backup solo de PostgreSQL"
    echo "  sqlserver   - Generar backup solo de SQL Server"
    echo "  all         - Generar backup de ambas bases de datos (por defecto)"
    echo ""
    echo "Ejemplos:"
    echo "  $0              # Backup de ambas bases de datos"
    echo "  $0 postgresql   # Solo PostgreSQL"
    echo "  $0 sqlserver    # Solo SQL Server"
}

# Función para backup de PostgreSQL
backup_postgresql() {
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Iniciando backup de PostgreSQL...${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    local BACKUP_FILE="viajes_postgres_${TIMESTAMP}.sql"
    local BACKUP_FILE_GZ="${BACKUP_FILE}.gz"

    # Verificar que el contenedor esté corriendo
    if ! docker ps | grep -q postgresql; then
        echo -e "${RED}Error: El contenedor PostgreSQL no está corriendo${NC}"
        return 1
    fi

    echo "Generando dump de PostgreSQL..."
    docker exec postgresql pg_dump -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" > "${BACKUP_DIR}/${BACKUP_FILE}"

    echo "Comprimiendo backup..."
    gzip "${BACKUP_DIR}/${BACKUP_FILE}"

    local SIZE=$(du -h "${BACKUP_DIR}/${BACKUP_FILE_GZ}" | cut -f1)

    echo -e "${GREEN}✓ Backup de PostgreSQL completado${NC}"
    echo -e "  Archivo: ${BACKUP_FILE_GZ}"
    echo -e "  Tamaño: ${SIZE}"
    echo -e "  Ubicación: ${BACKUP_DIR}/${BACKUP_FILE_GZ}"
    echo ""
}

# Función para backup de SQL Server
backup_sqlserver() {
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Iniciando backup de SQL Server...${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    local BACKUP_FILE="viajes_sqlserver_${TIMESTAMP}.bak"
    local BACKUP_FILE_GZ="${BACKUP_FILE}.gz"

    # Verificar que el contenedor esté corriendo
    if ! docker ps | grep -q sql1; then
        echo -e "${RED}Error: El contenedor SQL Server no está corriendo${NC}"
        return 1
    fi

    echo "Generando backup de SQL Server..."
    docker exec sql1 /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "${MSSQL_PASSWORD}" -C -Q \
        "BACKUP DATABASE ${MSSQL_DATABASE} TO DISK = '/var/opt/mssql/backup/${BACKUP_FILE}' WITH FORMAT, INIT, NAME = 'Full Backup of ${MSSQL_DATABASE}', SKIP, NOREWIND, NOUNLOAD, STATS = 10"

    echo "Copiando backup al sistema local..."
    docker cp "sql1:/var/opt/mssql/backup/${BACKUP_FILE}" "${BACKUP_DIR}/"

    echo "Comprimiendo backup..."
    gzip "${BACKUP_DIR}/${BACKUP_FILE}"

    echo "Limpiando archivo temporal del contenedor..."
    docker exec sql1 rm -f "/var/opt/mssql/backup/${BACKUP_FILE}"

    local SIZE=$(du -h "${BACKUP_DIR}/${BACKUP_FILE_GZ}" | cut -f1)

    echo -e "${GREEN}✓ Backup de SQL Server completado${NC}"
    echo -e "  Archivo: ${BACKUP_FILE_GZ}"
    echo -e "  Tamaño: ${SIZE}"
    echo -e "  Ubicación: ${BACKUP_DIR}/${BACKUP_FILE_GZ}"
    echo ""
}

# Función para listar backups existentes
list_backups() {
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Backups existentes:${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    if [ -z "$(ls -A ${BACKUP_DIR}/*.gz 2>/dev/null)" ]; then
        echo "No hay backups disponibles"
    else
        ls -lh "${BACKUP_DIR}"/*.gz 2>/dev/null | awk '{print "  " $9 " (" $5 ")"}'
    fi
    echo ""
}

# Main
main() {
    local MODE="${1:-all}"

    if [[ "$MODE" == "-h" ]] || [[ "$MODE" == "--help" ]]; then
        show_usage
        exit 0
    fi

    echo -e "${GREEN}╔════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  Sistema de Backups - Viajes DB        ║${NC}"
    echo -e "${GREEN}║  Timestamp: ${TIMESTAMP}         ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════╝${NC}"
    echo ""

    case "$MODE" in
        postgresql)
            backup_postgresql
            ;;
        sqlserver)
            backup_sqlserver
            ;;
        all)
            backup_postgresql
            backup_sqlserver
            ;;
        *)
            echo -e "${RED}Error: Opción inválida '${MODE}'${NC}"
            echo ""
            show_usage
            exit 1
            ;;
    esac

    list_backups

    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}¡Proceso de backup completado!${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

main "$@"

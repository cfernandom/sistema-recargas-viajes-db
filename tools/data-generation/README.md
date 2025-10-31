# Data Generation Tools

Herramientas para generar datos de prueba realistas para el sistema de recargas de viajes.

## Configuración Inicial

### 1. Activar entorno virtual

```bash
cd tools/data-generation
source venv/bin/activate
# o simplemente: ./activate.sh
```

### 2. Instalar dependencias

```bash
pip install --upgrade pip
pip install psycopg2-binary faker python-dotenv click pandas
pip freeze > requirements.txt
```

## Uso

### Generar datos de USUARIOS

#### Opciones disponibles:

```bash
python scripts/insert_usuarios.py --help
```

#### Ejemplos:

```bash
# Insertar 1000 usuarios (por defecto)
python scripts/insert_usuarios.py

# Insertar 500 usuarios
python scripts/insert_usuarios.py --count 500

# Limpiar tabla e insertar 1000 usuarios nuevos
python scripts/insert_usuarios.py --count 1000 --clear

# Modo verbose (muestra progreso detallado)
python scripts/insert_usuarios.py --count 100 --verbose

# Dry-run (genera datos sin insertar en BD)
python scripts/insert_usuarios.py --count 100 --dry-run

# Cambiar tamaño de batch (por defecto 100)
python scripts/insert_usuarios.py --count 1000 --batch-size 50
```

### Probar el generador sin insertar

```bash
python scripts/test_usuarios.py
```

Esto generará:
- Muestra de datos en consola
- Validación de registros
- Test de conexión a BD
- Archivo `sample_usuarios.json` con datos de ejemplo

## Estructura del Proyecto

```
tools/data-generation/
├── venv/                   # Entorno virtual (ignorado en git)
├── activate.sh             # Script para activar entorno
├── requirements.txt        # Dependencias Python
├── README.md              # Esta documentación
├── config/
│   ├── database.py        # Configuración de conexión (usa .env del proyecto)
│   └── settings.py        # Configuraciones de generación de datos
├── generators/
│   ├── base.py           # Clase base para generadores
│   └── usuarios.py       # Generador de USUARIOS
├── utils/
│   └── database.py       # Utilidades de base de datos
└── scripts/
    ├── test_usuarios.py      # Script de prueba
    └── insert_usuarios.py    # Script de inserción
```

## Configuración

### Variables de entorno

El generador usa las variables del archivo `.env` principal del proyecto:

```env
POSTGRES_DB=viajes
POSTGRES_USER=postgres
POSTGRES_PASSWORD=123
POSTGRES_LISTEN_PORT=5555
```

### Ajustar cantidades

Edita `config/settings.py` para cambiar:

- Cantidad de registros por defecto
- Rangos de edades
- Estados válidos
- Ciudades y departamentos
- etc.

## Características

### Datos realistas colombianos:

- ✅ Nombres y apellidos colombianos
- ✅ Números de cédula válidos (8 dígitos)
- ✅ Teléfonos móviles con formato correcto (3XX XXXXXXX)
- ✅ Emails basados en nombres
- ✅ Direcciones colombianas (Calle, Carrera, etc.)
- ✅ Ciudades y departamentos reales
- ✅ Fechas de nacimiento coherentes (16-80 años)
- ✅ Fecha de registro posterior a mayoría de edad

### Validación:

- Longitud de campos
- Tipos de datos
- Valores válidos según constraints
- Relaciones entre fechas

## Próximos Generadores

Pendientes por implementar:

- [ ] LOCALIDADES
- [ ] TARJETAS
- [ ] SUBSIDIOS
- [ ] TARJETAS_SUBSIDIOS
- [ ] PUNTOS_RECARGA
- [ ] ESTACIONES
- [ ] RUTAS
- [ ] ESTACIONES_INTERMEDIAS
- [ ] TARIFAS
- [ ] METODOS_PAGO
- [ ] RECARGAS
- [ ] VIAJES

## Solución de Problemas

### Error de conexión a base de datos

Verifica que:
1. PostgreSQL esté corriendo: `docker ps`
2. Las variables del `.env` sean correctas
3. El puerto 5555 esté disponible

### Error de importación de módulos

Asegúrate de:
1. Estar en el entorno virtual: `source venv/bin/activate`
2. Haber instalado las dependencias: `pip install -r requirements.txt`

### Error "click not found"

```bash
pip install click
```
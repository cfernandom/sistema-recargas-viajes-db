-- TABLA USUARIOS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USUARIOS]') AND type in (N'U'))
BEGIN
    CREATE TABLE USUARIOS (
        usuario_id INT IDENTITY(1,1) PRIMARY KEY,
        nombre VARCHAR(100),
        apellido VARCHAR(100),
        numero_contacto VARCHAR(20),
        correo_electronico VARCHAR(100),
        genero CHAR(1),
        fecha_nacimiento DATE,
        direccion_residencia VARCHAR(255),
        numero_cedula VARCHAR(50),
        ciudad_nacimiento VARCHAR(100),
        departamento_nacimiento VARCHAR(100),
        fecha_registro DATE,
        estado VARCHAR(50),
        acepta_terminos CHAR(1)
    );
END
GO

-- TABLA TARJETAS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[TARJETAS]') AND type in (N'U'))
BEGIN
    CREATE TABLE TARJETAS (
        tarjeta_id INT IDENTITY(1,1) PRIMARY KEY,
        usuario_id INT REFERENCES USUARIOS(usuario_id),
        fecha_adquisicion DATE,
        estado VARCHAR(50),
        fecha_actualizacion DATE
    );
END
GO

-- TABLA SUBSIDIOS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[SUBSIDIOS]') AND type in (N'U'))
BEGIN
    CREATE TABLE SUBSIDIOS (
        subsidio_id INT IDENTITY(1,1) PRIMARY KEY,
        tipo VARCHAR(100),
        porcentaje_descuento DECIMAL(5,2),
        descripcion VARCHAR(255),
        requisito_documentacion VARCHAR(255),
        estado VARCHAR(50)
    );
END
GO

-- TABLA TARJETAS_SUBSIDIOS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[TARJETAS_SUBSIDIOS]') AND type in (N'U'))
BEGIN
    CREATE TABLE TARJETAS_SUBSIDIOS (
        tarjeta_subsidio_id INT IDENTITY(1,1) PRIMARY KEY,
        tarjeta_id INT REFERENCES TARJETAS(tarjeta_id),
        subsidio_id INT REFERENCES SUBSIDIOS(subsidio_id),
        fecha_asignacion DATE,
        fecha_expiracion DATE,
        observaciones VARCHAR(255)
    );
END
GO

-- TABLA LOCALIDADES
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[LOCALIDADES]') AND type in (N'U'))
BEGIN
    CREATE TABLE LOCALIDADES (
        localidad_id INT IDENTITY(1,1) PRIMARY KEY,
        nombre VARCHAR(100)
    );
END
GO

-- TABLA PUNTOS_RECARGA
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[PUNTOS_RECARGA]') AND type in (N'U'))
BEGIN
    CREATE TABLE PUNTOS_RECARGA (
        punto_recarga_id INT IDENTITY(1,1) PRIMARY KEY,
        direccion VARCHAR(255),
        latitud DECIMAL(9,6),
        longitud DECIMAL(9,6),
        tipo VARCHAR(50),
        estado VARCHAR(50),
        localidad_id INT REFERENCES LOCALIDADES(localidad_id)
    );
END
GO

-- TABLA TARIFAS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[TARIFAS]') AND type in (N'U'))
BEGIN
    CREATE TABLE TARIFAS (
        tarifa_id INT IDENTITY(1,1) PRIMARY KEY,
        valor DECIMAL(10,2),
        fecha DATE
    );
END
GO

-- TABLA METODOS_PAGO
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[METODOS_PAGO]') AND type in (N'U'))
BEGIN
    CREATE TABLE METODOS_PAGO (
        metodo_pago_id INT IDENTITY(1,1) PRIMARY KEY,
        tipo VARCHAR(50),
        descripcion VARCHAR(255)
    );
END
GO

-- TABLA RECARGAS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[RECARGAS]') AND type in (N'U'))
BEGIN
    CREATE TABLE RECARGAS (
        recarga_id INT IDENTITY(1,1) PRIMARY KEY,
        fecha_hora DATETIME2, -- Cambiado de TIMESTAMP a DATETIME2
        monto DECIMAL(10,2),
        estado VARCHAR(50),
        metodo_pago_id INT REFERENCES METODOS_PAGO(metodo_pago_id),
        punto_recarga_id INT REFERENCES PUNTOS_RECARGA(punto_recarga_id),
        tarjeta_id INT REFERENCES TARJETAS(tarjeta_id)
    );
END
GO

-- TABLA ESTACIONES
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[ESTACIONES]') AND type in (N'U'))
BEGIN
    CREATE TABLE ESTACIONES (
        estacion_id INT IDENTITY(1,1) PRIMARY KEY,
        nombre VARCHAR(100),
        direccion VARCHAR(255),
        localidad_id INT REFERENCES LOCALIDADES(localidad_id),
        latitud FLOAT,
        longitud FLOAT
    );
END
GO

-- TABLA RUTAS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[RUTAS]') AND type in (N'U'))
BEGIN
    CREATE TABLE RUTAS (
        ruta_id INT IDENTITY(1,1) PRIMARY KEY,
        estacion_origen_id INT REFERENCES ESTACIONES(estacion_id),
        estacion_destino_id INT REFERENCES ESTACIONES(estacion_id)
    );
END
GO

-- TABLA ESTACIONES_INTERMEDIAS
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[ESTACIONES_INTERMEDIAS]') AND type in (N'U'))
BEGIN
    CREATE TABLE ESTACIONES_INTERMEDIAS (
        estacion_id INT,
        ruta_id INT,
        PRIMARY KEY (estacion_id, ruta_id),
        FOREIGN KEY (estacion_id) REFERENCES ESTACIONES(estacion_id),
        FOREIGN KEY (ruta_id) REFERENCES RUTAS(ruta_id)
    );
END
GO

-- TABLA VIAJES
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[VIAJES]') AND type in (N'U'))
BEGIN
    CREATE TABLE VIAJES (
        viaje_id INT IDENTITY(1,1) PRIMARY KEY,
        estacion_abordaje_id INT REFERENCES ESTACIONES(estacion_id),
        fecha DATE,
        tarifa_id INT REFERENCES TARIFAS(tarifa_id),
        tarjeta_id INT REFERENCES TARJETAS(tarjeta_id)
    );
END
GO
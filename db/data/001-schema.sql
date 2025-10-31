CREATE TABLE USUARIOS (
    usuario_id SERIAL PRIMARY KEY,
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

CREATE TABLE TARJETAS (
    tarjeta_id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES USUARIOS(usuario_id),
    fecha_adquisicion DATE,
    estado VARCHAR(50),
    fecha_actualizacion DATE
);

CREATE TABLE SUBSIDIOS (
    subsidio_id SERIAL PRIMARY KEY,
    tipo VARCHAR(100),
    porcentaje_descuento DECIMAL(5,2),
    descripcion VARCHAR(255),
    requisito_documentacion VARCHAR(255),
    estado VARCHAR(50)
);

CREATE TABLE TARJETAS_SUBSIDIOS (
    tarjeta_subsidio_id SERIAL PRIMARY KEY,
    tarjeta_id INTEGER REFERENCES TARJETAS(tarjeta_id),
    subsidio_id INTEGER REFERENCES SUBSIDIOS(subsidio_id),
    fecha_asignacion DATE,
    fecha_expiracion DATE,
    observaciones VARCHAR(255)
);


CREATE TABLE LOCALIDADES (
    localidad_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100)
);

CREATE TABLE PUNTOS_RECARGA (
    punto_recarga_id SERIAL PRIMARY KEY,
    direccion VARCHAR(255),
    latitud DECIMAL(9,6),
    longitud DECIMAL(9,6),
    tipo VARCHAR(50),
    estado VARCHAR(50),
    localidad_id INTEGER REFERENCES LOCALIDADES(localidad_id)
);

CREATE TABLE TARIFAS (
    tarifa_id SERIAL PRIMARY KEY,
    valor DECIMAL(10,2),
    fecha DATE
);

CREATE TABLE METODOS_PAGO (
    metodo_pago_id SERIAL PRIMARY KEY,
    tipo VARCHAR(50),
    descripcion VARCHAR(255)
);

CREATE TABLE RECARGAS (
    recarga_id SERIAL PRIMARY KEY,
    fecha_hora TIMESTAMP,
    monto decimal(10,2),
    estado VARCHAR(50),
    metodo_pago_id INTEGER REFERENCES METODOS_PAGO(metodo_pago_id),
    punto_recarga_id INTEGER REFERENCES PUNTOS_RECARGA(punto_recarga_id),
    tarjeta_id INTEGER REFERENCES TARJETAS(tarjeta_id)
);

CREATE TABLE ESTACIONES (
    estacion_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100),
    direccion VARCHAR(255),
    localidad_id INTEGER REFERENCES LOCALIDADES(localidad_id),
    latitud FLOAT,
    longitud FLOAT
);

CREATE TABLE RUTAS (
    ruta_id SERIAL PRIMARY KEY,
    estacion_origen_id INTEGER REFERENCES ESTACIONES(estacion_id),
    estacion_destino_id INTEGER REFERENCES ESTACIONES(estacion_id)
);

CREATE TABLE ESTACIONES_INTERMEDIAS (
    estacion_id INTEGER,
    ruta_id INTEGER,
    PRIMARY KEY (estacion_id, ruta_id),
    FOREIGN KEY (estacion_id) REFERENCES ESTACIONES(estacion_id),
    FOREIGN KEY (ruta_id) REFERENCES RUTAS(ruta_id)
);

CREATE TABLE VIAJES (
    viaje_id SERIAL PRIMARY KEY,
    estacion_abordaje_id INTEGER REFERENCES ESTACIONES(estacion_id),
    fecha DATE,
    tarifa_id INTEGER REFERENCES TARIFAS(tarifa_id),
    tarjeta_id INTEGER REFERENCES TARJETAS(tarjeta_id)
);

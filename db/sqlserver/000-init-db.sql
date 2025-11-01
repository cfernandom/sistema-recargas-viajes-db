-- Script de inicialización para SQL Server
-- Este script se ejecuta automáticamente al iniciar el contenedor

-- Asegurarse de estar en master para crear la base de datos
USE master;
GO

-- Crear la base de datos si no existe
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'viajes')
BEGIN
    CREATE DATABASE viajes;
    PRINT 'Base de datos "viajes" creada exitosamente';
END
ELSE
BEGIN
    PRINT 'Base de datos "viajes" ya existe';
END
GO

-- Esperar a que la base de datos esté lista
DECLARE @RetryCount INT = 0;
WHILE @RetryCount < 10
BEGIN
    IF EXISTS (SELECT name FROM sys.databases WHERE name = 'viajes' AND state = 0)
        BREAK;
    WAITFOR DELAY '00:00:01';
    SET @RetryCount = @RetryCount + 1;
END
GO

-- Usar la base de datos
USE viajes;
GO

-- Mensaje de confirmación
PRINT 'Base de datos "viajes" lista para usar';
GO
-- Insertar tipos de subsidios disponibles
INSERT INTO SUBSIDIOS (tipo, porcentaje_descuento, descripcion, requisito_documentacion, estado) VALUES
    ('estudiantil', 50.00, 'Descuento para estudiantes de instituciones educativas', 'Carné estudiantil vigente', 'activo'),
    ('adulto_mayor', 50.00, 'Descuento para personas mayores de 60 años', 'Cédula de ciudadanía que acredite edad', 'activo'),
    ('discapacidad', 70.00, 'Descuento para personas con discapacidad certificada', 'Certificado de discapacidad vigente', 'activo');
GO
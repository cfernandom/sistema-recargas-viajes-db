-- Insertar métodos de pago disponibles para recargas
INSERT INTO METODOS_PAGO (tipo, descripcion) VALUES
    ('efectivo', 'Pago en efectivo en puntos autorizados'),
    ('tarjeta_debito', 'Pago con tarjeta débito'),
    ('tarjeta_credito', 'Pago con tarjeta de crédito'),
    ('transferencia', 'Transferencia bancaria o PSE');
GO

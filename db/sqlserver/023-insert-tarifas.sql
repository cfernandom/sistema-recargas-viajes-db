-- Insertar tarifas históricas del sistema de transporte
-- Las tarifas incrementan periódicamente, aquí se registran los cambios en los últimos 2 años
INSERT INTO TARIFAS (valor, fecha) VALUES
    (2300.00, '2023-01-01'),
    (2400.00, '2023-04-01'),
    (2500.00, '2023-07-01'),
    (2600.00, '2023-10-01'),
    (2650.00, '2024-01-01'),
    (2750.00, '2024-04-01'),
    (2850.00, '2024-07-01'),
    (2900.00, '2024-10-01'),
    (2950.00, '2025-01-01'),
    (2950.00, '2025-10-31');
GO

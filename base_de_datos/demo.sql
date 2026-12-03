-- Ejecutar únicamente en una instalación de demostración.
USE gestion_tercera_edad;
START TRANSACTION;
INSERT INTO Categoria (nombre) VALUES ('Medicamentos');
SET @categoria = LAST_INSERT_ID();
INSERT INTO Proveedor (nombre) VALUES ('Proveedor ficticio de demostración');
SET @proveedor = LAST_INSERT_ID();
INSERT INTO Insumo (nombre,id_categoria,stock_min) VALUES ('Medicamento ficticio',@categoria,5);
SET @insumo = LAST_INSERT_ID();
INSERT INTO Medicamento (id_insumo) VALUES (@insumo);
INSERT INTO Lote (id_insumo,id_proveedor,numero_lote,cantidad,vence)
VALUES (@insumo,@proveedor,'FICTICIO-01',0,CURRENT_DATE()+INTERVAL 20 DAY);
SET @lote = LAST_INSERT_ID();
INSERT INTO Residente (ci,nombre,apellidos,fecha_nac,sexo,fecha_ingreso)
VALUES ('FICTICIO-001','Persona','De Prueba','1950-01-01','Femenino',CURRENT_DATE());
SET @residente = LAST_INSERT_ID();
CALL registrar_movimiento(@lote,NULL,'entrada',12,CURRENT_DATE(),'Demostración');
CALL registrar_movimiento(@lote,@residente,'salida',2,CURRENT_DATE(),'Demostración');
COMMIT;

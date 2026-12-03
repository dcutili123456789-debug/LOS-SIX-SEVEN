USE gestion_tercera_edad;

-- Ejecutar con la aplicación detenida y después de respaldar la base.
DROP PROCEDURE IF EXISTS preparar_inventario;
DELIMITER //
CREATE PROCEDURE preparar_inventario()
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns
                   WHERE table_schema=DATABASE() AND table_name='Residente' AND column_name='ci')
       OR NOT EXISTS (SELECT 1 FROM information_schema.columns
                      WHERE table_schema=DATABASE() AND table_name='Movimiento' AND column_name='observacion')
       OR NOT EXISTS (SELECT 1 FROM information_schema.columns
                      WHERE table_schema=DATABASE() AND table_name='Usuario' AND column_name='contrasena')
    THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Se requiere el esquema de la segunda version';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.table_constraints
                   WHERE constraint_schema=DATABASE() AND table_name='Insumo' AND constraint_name='uq_insumo_nombre_categoria')
    THEN
        IF EXISTS (SELECT 1 FROM Insumo GROUP BY nombre,id_categoria HAVING COUNT(*)>1) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Hay insumos duplicados por nombre y categoría. Revisar antes de migrar';
        END IF;
        ALTER TABLE Insumo ADD CONSTRAINT uq_insumo_nombre_categoria UNIQUE (nombre,id_categoria);
    END IF;
    IF EXISTS (SELECT 1 FROM information_schema.table_constraints
               WHERE constraint_schema=DATABASE() AND table_name='Usuario' AND constraint_name='chk_usuario_hash')
    THEN
        ALTER TABLE Usuario DROP CHECK chk_usuario_hash;
    END IF;
    ALTER TABLE Usuario MODIFY contrasena VARCHAR(255) NOT NULL;
    IF EXISTS (SELECT 1 FROM information_schema.table_constraints
               WHERE constraint_schema=DATABASE() AND table_name='Residente' AND constraint_name='chk_residente_fecha_nac')
    THEN
        ALTER TABLE Residente DROP CHECK chk_residente_fecha_nac;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns
                   WHERE table_schema=DATABASE() AND table_name='Residente' AND column_name='fecha_baja')
    THEN
        ALTER TABLE Residente ADD fecha_baja DATE NULL;
    END IF;
END//
DELIMITER ;
CALL preparar_inventario();
DROP PROCEDURE preparar_inventario;

-- Los saldos existentes se conservan. Solo los movimientos nuevos afectan el saldo.
DROP TRIGGER IF EXISTS movimiento_stock;
DROP TRIGGER IF EXISTS movimiento_no_editar;
DROP TRIGGER IF EXISTS movimiento_no_borrar;
DROP TRIGGER IF EXISTS lote_validar_insert;
DROP TRIGGER IF EXISTS lote_validar_update;
DROP PROCEDURE IF EXISTS registrar_movimiento;
DROP PROCEDURE IF EXISTS consultar_vencimientos;

DELIMITER //
CREATE TRIGGER lote_validar_insert BEFORE INSERT ON Lote FOR EACH ROW
BEGIN
    IF NEW.vence < CURRENT_DATE() THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El lote nuevo ya está vencido';
    END IF;
END//

CREATE TRIGGER lote_validar_update BEFORE UPDATE ON Lote FOR EACH ROW
BEGIN
    IF NOT (NEW.vence <=> OLD.vence) AND NEW.vence < CURRENT_DATE() THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='La nueva fecha de vencimiento ya pasó';
    END IF;
END//

CREATE TRIGGER movimiento_stock AFTER INSERT ON Movimiento FOR EACH ROW
BEGIN
    DECLARE residente_activo INT DEFAULT NULL;
    IF NEW.cantidad <= 0 OR NEW.fecha < '1900-01-01' OR NEW.fecha > CURRENT_DATE() THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cantidad o fecha de movimiento inválida';
    END IF;
    IF NEW.tipo = 'entrada' AND NEW.id_residente IS NULL THEN
        UPDATE Lote SET cantidad = cantidad + NEW.cantidad
        WHERE id_lote = NEW.id_lote AND (vence IS NULL OR vence >= CURRENT_DATE());
    ELSEIF NEW.tipo = 'salida' AND NEW.id_residente IS NOT NULL THEN
        SELECT id_residente INTO residente_activo FROM Residente
        WHERE id_residente=NEW.id_residente AND fecha_baja IS NULL AND fecha_ingreso <= NEW.fecha
        FOR SHARE;
        IF residente_activo IS NULL THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='La salida requiere un residente activo en la fecha indicada';
        END IF;
        UPDATE Lote SET cantidad = cantidad - NEW.cantidad
        WHERE id_lote = NEW.id_lote AND cantidad >= NEW.cantidad
          AND (vence IS NULL OR vence >= CURRENT_DATE());
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='La salida requiere residente y la entrada no admite residente';
    END IF;
    IF ROW_COUNT() <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Lote inexistente, vencido o con stock insuficiente';
    END IF;
END//

CREATE TRIGGER movimiento_no_editar BEFORE UPDATE ON Movimiento FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El movimiento es un registro de auditoría';
END//

CREATE TRIGGER movimiento_no_borrar BEFORE DELETE ON Movimiento FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='El movimiento es un registro de auditoría';
END//

CREATE PROCEDURE registrar_movimiento(IN lote INT, IN residente INT,
    IN clase VARCHAR(7), IN unidades INT, IN dia DATE, IN detalle VARCHAR(200))
SQL SECURITY INVOKER
BEGIN
    INSERT INTO Movimiento (id_lote,id_residente,tipo,cantidad,fecha,observacion)
    VALUES (lote,residente,clase,unidades,dia,detalle);
END//

CREATE PROCEDURE consultar_vencimientos(IN dias INT)
SQL SECURITY INVOKER
BEGIN
    IF dias IS NULL OR dias NOT BETWEEN 0 AND 3650 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Indique entre 0 y 3650 días';
    END IF;
    SELECT * FROM v_vencimientos
    WHERE cantidad > 0 AND vence <= DATE_ADD(CURRENT_DATE(), INTERVAL dias DAY)
    ORDER BY vence, id_lote;
END//
DELIMITER ;

CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_stock AS
SELECT i.id_insumo, i.nombre, c.nombre AS categoria, i.stock_min,
       COALESCE(SUM(l.cantidad),0) AS stock_fisico,
       COALESCE(SUM(CASE WHEN l.vence IS NULL OR l.vence >= CURRENT_DATE()
                         THEN l.cantidad ELSE 0 END),0) AS stock_disponible
FROM Insumo i JOIN Categoria c ON c.id_categoria=i.id_categoria
LEFT JOIN Lote l ON l.id_insumo=i.id_insumo
GROUP BY i.id_insumo,i.nombre,c.nombre,i.stock_min;

CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_vencimientos AS
SELECT l.id_lote,i.nombre,l.numero_lote,l.cantidad,l.vence,
       DATEDIFF(l.vence,CURRENT_DATE()) AS dias_restantes,
       CASE WHEN l.vence < CURRENT_DATE() THEN 'Vencido'
            WHEN l.vence <= DATE_ADD(CURRENT_DATE(), INTERVAL 30 DAY) THEN 'Próximo'
            ELSE 'Vigente' END AS estado
FROM Lote l JOIN Insumo i ON i.id_insumo=l.id_insumo
WHERE l.vence IS NOT NULL;

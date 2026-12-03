CREATE DATABASE gestion_tercera_edad CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE gestion_tercera_edad;

CREATE TABLE Residente (
    id_residente INT AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(100) NOT NULL,
    fecha_nac    DATE NOT NULL
);

CREATE TABLE Historial (
    id_historial INT AUTO_INCREMENT PRIMARY KEY,
    id_residente INT NOT NULL,
    patologia    VARCHAR(150) NOT NULL,
    evolucion    TEXT,
    fecha        DATE NOT NULL,
    FOREIGN KEY (id_residente) REFERENCES Residente(id_residente)
);

CREATE TABLE Categoria (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(80) NOT NULL
);

CREATE TABLE Proveedor (
    id_proveedor INT AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(100) NOT NULL,
    telefono     VARCHAR(20)
);

CREATE TABLE Insumo (
    id_insumo    INT AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(100) NOT NULL,
    id_categoria INT NOT NULL,
    stock_min    INT NOT NULL DEFAULT 0,
    FOREIGN KEY (id_categoria) REFERENCES Categoria(id_categoria)
);

CREATE TABLE Medicamento (
    id_medicamento   INT AUTO_INCREMENT PRIMARY KEY,
    id_insumo        INT NOT NULL,
    principio_activo VARCHAR(100) NOT NULL,
    forma            VARCHAR(50),
    FOREIGN KEY (id_insumo) REFERENCES Insumo(id_insumo)
);

CREATE TABLE Lote (
    id_lote      INT AUTO_INCREMENT PRIMARY KEY,
    id_insumo    INT NOT NULL,
    id_proveedor INT NOT NULL,
    cantidad     INT NOT NULL,
    vence        DATE,
    FOREIGN KEY (id_insumo)    REFERENCES Insumo(id_insumo),
    FOREIGN KEY (id_proveedor) REFERENCES Proveedor(id_proveedor)
);

CREATE TABLE Prescripcion (
    id_prescripcion INT AUTO_INCREMENT PRIMARY KEY,
    id_residente    INT NOT NULL,
    id_medicamento  INT NOT NULL,
    dosis           VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_residente)   REFERENCES Residente(id_residente),
    FOREIGN KEY (id_medicamento) REFERENCES Medicamento(id_medicamento)
);

CREATE TABLE Movimiento (
    id_movimiento INT AUTO_INCREMENT PRIMARY KEY,
    id_lote       INT NOT NULL,
    id_residente  INT NULL,
    tipo          ENUM('entrada','salida') NOT NULL,
    cantidad      INT NOT NULL,
    fecha         DATE NOT NULL,
    FOREIGN KEY (id_lote)      REFERENCES Lote(id_lote),
    FOREIGN KEY (id_residente) REFERENCES Residente(id_residente)
);


CREATE TABLE IF NOT EXISTS Usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    usuario    VARCHAR(50) NOT NULL UNIQUE,
    contrasena VARCHAR(255) NOT NULL
);

ALTER TABLE Residente
    ADD COLUMN ci VARCHAR(20) NOT NULL UNIQUE AFTER id_residente,
    ADD COLUMN apellidos VARCHAR(80) NOT NULL AFTER nombre,
    ADD COLUMN sexo ENUM('Femenino','Masculino') NOT NULL AFTER fecha_nac,
    ADD COLUMN fecha_ingreso DATE NOT NULL AFTER sexo,
    ADD COLUMN contacto_familiar VARCHAR(150) NULL AFTER fecha_ingreso;

ALTER TABLE Historial
    ADD COLUMN responsable VARCHAR(100) NOT NULL AFTER fecha;

ALTER TABLE Prescripcion
    ADD COLUMN id_historial INT NULL AFTER id_prescripcion,
    ADD COLUMN frecuencia VARCHAR(80) NOT NULL AFTER dosis,
    ADD CONSTRAINT fk_prescripcion_historial
        FOREIGN KEY (id_historial) REFERENCES Historial(id_historial);

ALTER TABLE Categoria
    ADD CONSTRAINT uq_categoria_nombre UNIQUE (nombre);

ALTER TABLE Proveedor
    ADD CONSTRAINT uq_proveedor_nombre UNIQUE (nombre);

ALTER TABLE Insumo
    ADD COLUMN descripcion VARCHAR(200) NULL AFTER nombre;

ALTER TABLE Medicamento
    MODIFY principio_activo VARCHAR(100) NULL;

ALTER TABLE Lote
    ADD COLUMN numero_lote VARCHAR(50) NOT NULL AFTER id_proveedor,
    ADD CONSTRAINT uq_lote_insumo_numero UNIQUE (id_insumo, numero_lote),
    ADD CONSTRAINT chk_lote_cantidad CHECK (cantidad >= 0);

ALTER TABLE Movimiento
    ADD COLUMN observacion VARCHAR(200) NULL AFTER fecha,
    ADD CONSTRAINT chk_movimiento_cantidad CHECK (cantidad > 0);


ALTER TABLE Residente
    ADD CONSTRAINT chk_residente_fecha_nac
        CHECK (fecha_nac >= '1900-01-01'),
    ADD CONSTRAINT chk_residente_ingreso
        CHECK (fecha_ingreso >= fecha_nac),
    ADD CONSTRAINT chk_residente_nombre
        CHECK (TRIM(nombre) <> '' AND TRIM(apellidos) <> ''),
    ADD CONSTRAINT chk_residente_ci
        CHECK (TRIM(ci) <> '');

ALTER TABLE Historial
    ADD CONSTRAINT chk_historial_patologia
        CHECK (TRIM(patologia) <> ''),
    ADD CONSTRAINT chk_historial_responsable
        CHECK (TRIM(responsable) <> ''),
    ADD INDEX idx_historial_residente (id_residente, fecha);

ALTER TABLE Usuario
    ADD CONSTRAINT chk_usuario_nombre
        CHECK (TRIM(usuario) <> '');

ALTER TABLE Categoria
    ADD CONSTRAINT chk_categoria_nombre
        CHECK (TRIM(nombre) <> '');

ALTER TABLE Proveedor
    ADD CONSTRAINT chk_proveedor_nombre
        CHECK (TRIM(nombre) <> ''),
    ADD CONSTRAINT chk_proveedor_telefono
        CHECK (telefono IS NULL OR telefono REGEXP '^[0-9+() -]{6,20}$');

ALTER TABLE Insumo
    ADD CONSTRAINT chk_insumo_stock_min
        CHECK (stock_min >= 0),
    ADD CONSTRAINT chk_insumo_nombre
        CHECK (TRIM(nombre) <> ''),
    ADD CONSTRAINT uq_insumo_nombre_categoria
        UNIQUE (nombre, id_categoria);
ALTER TABLE Residente ADD fecha_baja DATE NULL;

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

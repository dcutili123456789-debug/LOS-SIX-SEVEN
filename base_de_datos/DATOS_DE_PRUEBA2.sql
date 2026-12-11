
USE gestion_tercera_edad;
START TRANSACTION;

-- Categorías y proveedores
INSERT INTO Categoria (nombre) VALUES ('Medicamento'),('Curación'),('Higiene');
INSERT INTO Proveedor (nombre,telefono) VALUES ('Droguería Central','2 2201234'),('Distribuidora Médica Andina','2 2415678'),('Farmacia Santa Rita','2 2778899');
SET @cat_med=(SELECT id_categoria FROM Categoria WHERE nombre='Medicamento');
SET @cat_cur=(SELECT id_categoria FROM Categoria WHERE nombre='Curación');
SET @cat_hig=(SELECT id_categoria FROM Categoria WHERE nombre='Higiene');
SET @prov1=(SELECT id_proveedor FROM Proveedor WHERE nombre='Droguería Central');
SET @prov2=(SELECT id_proveedor FROM Proveedor WHERE nombre='Distribuidora Médica Andina');
SET @prov3=(SELECT id_proveedor FROM Proveedor WHERE nombre='Farmacia Santa Rita');

-- Insumos
INSERT INTO Insumo (nombre,descripcion,id_categoria,stock_min) VALUES
 ('Losartán 50 mg','Comprimidos de 50 mg · caja x 30',@cat_med,30),
 ('Paracetamol 500 mg','Comprimidos de 500 mg · caja x 100',@cat_med,50),
 ('Metformina 850 mg','Comprimidos de 850 mg · caja x 60',@cat_med,40),
 ('Omeprazol 20 mg','Cápsulas de 20 mg · caja x 28',@cat_med,30),
 ('Enalapril 10 mg','Comprimidos de 10 mg · caja x 30',@cat_med,30),
 ('Ibuprofeno 400 mg','Comprimidos de 400 mg · caja x 50',@cat_med,40),
 ('Vendas elásticas','Venda elástica 10 cm',@cat_cur,0),
 ('Gasas estériles','Gasa estéril 10x10 cm',@cat_cur,100),
 ('Guantes de látex M','Caja de guantes talla M',@cat_cur,200),
 ('Alcohol medicinal 70%','Frasco de 500 ml',@cat_cur,20),
 ('Jeringas 5 ml','Jeringa descartable con aguja',@cat_cur,100),
 ('Pañales adulto','Pañal adulto talla M',@cat_hig,100),
 ('Jabón líquido','Dispensador de 1 litro',@cat_hig,10);
SET @i_losartan=(SELECT id_insumo FROM Insumo WHERE nombre='Losartán 50 mg');
SET @i_paracetamol=(SELECT id_insumo FROM Insumo WHERE nombre='Paracetamol 500 mg');
SET @i_metformina=(SELECT id_insumo FROM Insumo WHERE nombre='Metformina 850 mg');
SET @i_omeprazol=(SELECT id_insumo FROM Insumo WHERE nombre='Omeprazol 20 mg');
SET @i_enalapril=(SELECT id_insumo FROM Insumo WHERE nombre='Enalapril 10 mg');
SET @i_ibuprofeno=(SELECT id_insumo FROM Insumo WHERE nombre='Ibuprofeno 400 mg');
SET @i_vendas=(SELECT id_insumo FROM Insumo WHERE nombre='Vendas elásticas');
SET @i_gasas=(SELECT id_insumo FROM Insumo WHERE nombre='Gasas estériles');
SET @i_guantes=(SELECT id_insumo FROM Insumo WHERE nombre='Guantes de látex M');
SET @i_alcohol=(SELECT id_insumo FROM Insumo WHERE nombre='Alcohol medicinal 70%');
SET @i_jeringas=(SELECT id_insumo FROM Insumo WHERE nombre='Jeringas 5 ml');
SET @i_panales=(SELECT id_insumo FROM Insumo WHERE nombre='Pañales adulto');
SET @i_jabon=(SELECT id_insumo FROM Insumo WHERE nombre='Jabón líquido');
INSERT INTO Medicamento (id_insumo,principio_activo,forma) VALUES
 (@i_losartan,'Losartán potásico','Comprimido'),
 (@i_paracetamol,'Paracetamol','Comprimido'),
 (@i_metformina,'Metformina clorhidrato','Comprimido'),
 (@i_omeprazol,'Omeprazol','Cápsula'),
 (@i_enalapril,'Enalapril maleato','Comprimido'),
 (@i_ibuprofeno,'Ibuprofeno','Comprimido');
SET @m_losartan=(SELECT id_medicamento FROM Medicamento WHERE id_insumo=@i_losartan);
SET @m_paracetamol=(SELECT id_medicamento FROM Medicamento WHERE id_insumo=@i_paracetamol);
SET @m_metformina=(SELECT id_medicamento FROM Medicamento WHERE id_insumo=@i_metformina);
SET @m_omeprazol=(SELECT id_medicamento FROM Medicamento WHERE id_insumo=@i_omeprazol);
SET @m_enalapril=(SELECT id_medicamento FROM Medicamento WHERE id_insumo=@i_enalapril);
SET @m_ibuprofeno=(SELECT id_medicamento FROM Medicamento WHERE id_insumo=@i_ibuprofeno);

-- Lotes (vencimientos relativos a HOY). V-310 vence hoy: el trigger no admite lotes ya vencidos,
-- pero queda 'Vencido' desde mañana. G-118 queda como 'Próximo' (13 días).
INSERT INTO Lote (id_insumo,id_proveedor,numero_lote,cantidad,vence) VALUES
 (@i_losartan,@prov1,'L-2231',60,'2027-03-15'),
 (@i_paracetamol,@prov1,'P-441',80,'2027-08-10'),
 (@i_metformina,@prov3,'MF-502',150,'2027-11-30'),
 (@i_omeprazol,@prov3,'OM-077',120,'2027-06-18'),
 (@i_enalapril,@prov1,'EN-310',100,'2027-09-05'),
 (@i_ibuprofeno,@prov1,'IB-209',90,'2027-05-20'),
 (@i_vendas,@prov2,'V-310',30,CURRENT_DATE()),
 (@i_gasas,@prov2,'G-118',100,CURRENT_DATE()+INTERVAL 13 DAY),
 (@i_guantes,@prov2,'GL-77',450,'2028-06-30'),
 (@i_alcohol,@prov3,'AL-045',40,'2027-09-30'),
 (@i_jeringas,@prov2,'JE-889',200,'2028-02-14'),
 (@i_panales,@prov2,'PA-305',200,'2028-11-12'),
 (@i_jabon,@prov3,'JB-033',25,'2028-04-22');
SET @l_losartan=(SELECT id_lote FROM Lote WHERE numero_lote='L-2231');
SET @l_paracetamol=(SELECT id_lote FROM Lote WHERE numero_lote='P-441');
SET @l_metformina=(SELECT id_lote FROM Lote WHERE numero_lote='MF-502');
SET @l_omeprazol=(SELECT id_lote FROM Lote WHERE numero_lote='OM-077');
SET @l_enalapril=(SELECT id_lote FROM Lote WHERE numero_lote='EN-310');
SET @l_ibuprofeno=(SELECT id_lote FROM Lote WHERE numero_lote='IB-209');
SET @l_vendas=(SELECT id_lote FROM Lote WHERE numero_lote='V-310');
SET @l_gasas=(SELECT id_lote FROM Lote WHERE numero_lote='G-118');
SET @l_guantes=(SELECT id_lote FROM Lote WHERE numero_lote='GL-77');
SET @l_alcohol=(SELECT id_lote FROM Lote WHERE numero_lote='AL-045');
SET @l_jeringas=(SELECT id_lote FROM Lote WHERE numero_lote='JE-889');
SET @l_panales=(SELECT id_lote FROM Lote WHERE numero_lote='PA-305');
SET @l_jabon=(SELECT id_lote FROM Lote WHERE numero_lote='JB-033');

-- Residentes (el último insertado es el primero en 'Últimos residentes registrados')
INSERT INTO Residente (ci,nombre,apellidos,fecha_nac,sexo,fecha_ingreso,contacto_familiar) VALUES
 ('2.876.341','Elena','Silva Mora','1938-03-14','Femenino','2021-05-10','Pedro Silva · 0991 330 245'),
 ('4.147.670','Isabel','Ticona Paz','1958-01-19','Femenino','2023-07-02','Diego Ticona · 0981 496 529'),
 ('2.695.684','Luis','Cruz Choque','1953-10-10','Masculino','2023-11-06','Elena Cruz · 0981 581 199'),
 ('9.537.895','Julio','Aliaga Flores','1951-10-02','Masculino','2023-04-16','Jorge Aliaga · 0983 799 564'),
 ('5.637.606','Víctor','Mendoza Gutiérrez','1950-03-23','Masculino','2025-04-03','Jorge Mendoza · 0992 659 394'),
 ('8.531.140','Carmen','Choque Arce','1950-07-06','Femenino','2025-06-05','Elena Choque · 0971 982 671'),
 ('8.170.960','Jorge','Zapata Torrez','1950-06-23','Masculino','2021-10-16','Luis Zapata · 0982 685 813'),
 ('8.391.833','Feliciano','Flores Quispe','1950-05-21','Masculino','2023-11-27','Silvia Flores · 0992 555 123'),
 ('5.232.856','Hugo','Apaza Vargas','1949-10-04','Masculino','2022-01-07','Pedro Apaza · 0983 600 992'),
 ('7.984.663','Petrona','Flores Vargas','1949-08-13','Femenino','2023-05-05','Marta Flores · 0992 625 467'),
 ('4.112.596','Feliciano','Calle Gutiérrez','1946-03-03','Masculino','2020-03-08','Diego Calle · 0991 386 369'),
 ('6.228.807','Norma','Mamani Condori','1946-07-18','Femenino','2021-10-19','Diego Mamani · 0991 832 770'),
 ('9.501.507','Feliciano','Camacho Quispe','1944-08-28','Masculino','2025-11-26','Silvia Camacho · 0983 306 593'),
 ('6.715.153','Dora','Quispe Rojas','1943-02-07','Femenino','2022-03-04','Luis Quispe · 0971 780 254'),
 ('7.252.749','Alicia','Choque Apaza','1942-10-01','Femenino','2019-04-20','Marta Choque · 0982 816 472'),
 ('3.204.867','Petrona','Choque Villca','1941-08-16','Femenino','2022-05-03','Jorge Choque · 0992 471 590'),
 ('9.127.876','Lucía','Arce Mamani','1940-04-17','Femenino','2021-03-23','Lidia Arce · 0982 858 984'),
 ('4.645.654','Carmen','Aliaga Fernández','1939-09-12','Femenino','2020-06-25','Sofía Aliaga · 0991 537 751'),
 ('4.304.630','Isabel','Ríos Zapata','1938-04-26','Femenino','2020-07-24','Carlos Ríos · 0982 948 129'),
 ('6.557.927','María','Zapata Fernández','1938-08-09','Femenino','2020-12-20','Pablo Zapata · 0982 573 182'),
 ('1.590.768','Isabel','Choque Gutiérrez','1937-08-07','Femenino','2021-04-16','Jorge Choque · 0995 858 186'),
 ('6.188.920','Juana','Calle Zapata','1936-04-16','Femenino','2020-07-26','Pablo Calle · 0983 674 511'),
 ('8.925.771','Carmen','Camacho Vargas','1932-03-05','Femenino','2019-03-19','Ana Camacho · 0991 810 585'),
 ('5.102.778','Carlos','Díaz Peña','1944-08-22','Masculino','2022-01-18','Ana Díaz · 0983 410 877'),
 ('3.210.455','María','Gómez Ruiz','1944-02-09','Femenino','2023-09-02','Luis Gómez · 0971 555 120'),
 ('4.567.890','Juan Carlos','Pérez Rojas','1944-05-12','Masculino','2024-03-15','Rosa Pérez · 0981 234 567');
UPDATE Residente SET fecha_baja='2026-03-01' WHERE ci='2.876.341';

-- Historial clínico y prescripciones
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE(),'mperez' FROM Residente WHERE ci='4.567.890';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='4.567.890';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Diabetes tipo 2','Glicemia en rango con dieta controlada.',CURRENT_DATE()-INTERVAL 63 DAY,'mperez' FROM Residente WHERE ci='6.715.153';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_metformina,'850 mg','Cada 12 horas' FROM Residente WHERE ci='6.715.153';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Diabetes tipo 2','Glicemia en rango con dieta controlada.',CURRENT_DATE()-INTERVAL 33 DAY,'mperez' FROM Residente WHERE ci='9.537.895';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_metformina,'850 mg','Cada 12 horas' FROM Residente WHERE ci='9.537.895';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Insuficiencia cardíaca','Edema controlado, reposo relativo.',CURRENT_DATE()-INTERVAL 12 DAY,'mperez' FROM Residente WHERE ci='8.531.140';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Gastritis crónica','Molestias gástricas, mejora con dieta blanda.',CURRENT_DATE()-INTERVAL 28 DAY,'mperez' FROM Residente WHERE ci='6.228.807';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_omeprazol,'20 mg','Cada 24 horas' FROM Residente WHERE ci='6.228.807';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipotiroidismo','Control de laboratorio sin cambios.',CURRENT_DATE()-INTERVAL 29 DAY,'mperez' FROM Residente WHERE ci='1.590.768';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Se mantiene control semanal de presión.',CURRENT_DATE()-INTERVAL 89 DAY,'mperez' FROM Residente WHERE ci='8.925.771';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_enalapril,'10 mg','Cada 12 horas' FROM Residente WHERE ci='8.925.771';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Artrosis','Dolor leve en rodillas, movilidad conservada.',CURRENT_DATE()-INTERVAL 87 DAY,'mperez' FROM Residente WHERE ci='5.232.856';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_paracetamol,'500 mg','Cada 8 horas' FROM Residente WHERE ci='5.232.856';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Osteoporosis','Sin caídas en el último mes.',CURRENT_DATE()-INTERVAL 77 DAY,'mperez' FROM Residente WHERE ci='2.695.684';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE()-INTERVAL 12 DAY,'mperez' FROM Residente WHERE ci='4.304.630';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='4.304.630';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Artrosis','Dolor al caminar, se indica analgesia.',CURRENT_DATE()-INTERVAL 18 DAY,'mperez' FROM Residente WHERE ci='4.645.654';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_ibuprofeno,'400 mg','Cada 8 horas' FROM Residente WHERE ci='4.645.654';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Se mantiene control semanal de presión.',CURRENT_DATE()-INTERVAL 74 DAY,'mperez' FROM Residente WHERE ci='9.501.507';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_enalapril,'10 mg','Cada 12 horas' FROM Residente WHERE ci='9.501.507';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Cefalea recurrente','Mejora con analgesia y descanso.',CURRENT_DATE()-INTERVAL 63 DAY,'mperez' FROM Residente WHERE ci='4.147.670';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_paracetamol,'500 mg','Cada 12 horas' FROM Residente WHERE ci='4.147.670';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Cataratas','Visión disminuida, se acompaña en traslados.',CURRENT_DATE()-INTERVAL 74 DAY,'mperez' FROM Residente WHERE ci='5.637.606';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'EPOC','Disnea leve al esfuerzo, sin crisis.',CURRENT_DATE()-INTERVAL 52 DAY,'mperez' FROM Residente WHERE ci='3.204.867';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Artrosis','Dolor leve en rodillas, movilidad conservada.',CURRENT_DATE()-INTERVAL 28 DAY,'mperez' FROM Residente WHERE ci='7.984.663';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_paracetamol,'500 mg','Cada 8 horas' FROM Residente WHERE ci='7.984.663';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE()-INTERVAL 46 DAY,'mperez' FROM Residente WHERE ci='3.210.455';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='3.210.455';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE()-INTERVAL 21 DAY,'mperez' FROM Residente WHERE ci='6.557.927';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='6.557.927';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE()-INTERVAL 71 DAY,'mperez' FROM Residente WHERE ci='8.391.833';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='8.391.833';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Artrosis','Dolor leve en rodillas, movilidad conservada.',CURRENT_DATE()-INTERVAL 55 DAY,'mperez' FROM Residente WHERE ci='9.127.876';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_paracetamol,'500 mg','Cada 8 horas' FROM Residente WHERE ci='9.127.876';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Gastritis crónica','Molestias gástricas, mejora con dieta blanda.',CURRENT_DATE()-INTERVAL 40 DAY,'mperez' FROM Residente WHERE ci='4.112.596';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_omeprazol,'20 mg','Cada 24 horas' FROM Residente WHERE ci='4.112.596';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Demencia leve','Parcialmente orientado en tiempo y espacio.',CURRENT_DATE()-INTERVAL 49 DAY,'mperez' FROM Residente WHERE ci='6.188.920';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Diabetes tipo 2','Glicemia en rango con dieta controlada.',CURRENT_DATE()-INTERVAL 60 DAY,'mperez' FROM Residente WHERE ci='5.102.778';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_metformina,'850 mg','Cada 12 horas' FROM Residente WHERE ci='5.102.778';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE()-INTERVAL 67 DAY,'mperez' FROM Residente WHERE ci='7.252.749';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='7.252.749';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Anemia leve','Se refuerza alimentación con hierro.',CURRENT_DATE()-INTERVAL 52 DAY,'mperez' FROM Residente WHERE ci='8.170.960';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Osteoporosis','Sin caídas en el último mes.',CURRENT_DATE()-INTERVAL 140 DAY,'mperez' FROM Residente WHERE ci='6.715.153';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Insuficiencia cardíaca','Edema controlado, reposo relativo.',CURRENT_DATE()-INTERVAL 162 DAY,'mperez' FROM Residente WHERE ci='9.537.895';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Demencia leve','Parcialmente orientado en tiempo y espacio.',CURRENT_DATE()-INTERVAL 149 DAY,'mperez' FROM Residente WHERE ci='8.531.140';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Artrosis','Dolor leve en rodillas, movilidad conservada.',CURRENT_DATE()-INTERVAL 134 DAY,'mperez' FROM Residente WHERE ci='6.228.807';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_paracetamol,'500 mg','Cada 8 horas' FROM Residente WHERE ci='6.228.807';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Diabetes tipo 2','Glicemia en rango con dieta controlada.',CURRENT_DATE()-INTERVAL 103 DAY,'mperez' FROM Residente WHERE ci='1.590.768';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_metformina,'850 mg','Cada 12 horas' FROM Residente WHERE ci='1.590.768';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Gastritis crónica','Molestias gástricas, mejora con dieta blanda.',CURRENT_DATE()-INTERVAL 111 DAY,'mperez' FROM Residente WHERE ci='8.925.771';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_omeprazol,'20 mg','Cada 24 horas' FROM Residente WHERE ci='8.925.771';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipertensión arterial','Presión estable en los últimos controles.',CURRENT_DATE()-INTERVAL 120 DAY,'mperez' FROM Residente WHERE ci='5.232.856';
SET @h=LAST_INSERT_ID();
INSERT INTO Prescripcion (id_historial,id_residente,id_medicamento,dosis,frecuencia) SELECT @h,id_residente,@m_losartan,'50 mg','Cada 24 horas' FROM Residente WHERE ci='5.232.856';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Hipotiroidismo','Control de laboratorio sin cambios.',CURRENT_DATE()-INTERVAL 191 DAY,'mperez' FROM Residente WHERE ci='2.695.684';
INSERT INTO Historial (id_residente,patologia,evolucion,fecha,responsable) SELECT id_residente,'Anemia leve','Se refuerza alimentación con hierro.',CURRENT_DATE()-INTERVAL 191 DAY,'mperez' FROM Residente WHERE ci='4.304.630';

-- Movimientos (el trigger suma/descuenta el stock del lote)
SET @r_losartan0=(SELECT id_residente FROM Residente WHERE ci='4.567.890');
SET @r_losartan1=(SELECT id_residente FROM Residente WHERE ci='4.304.630');
SET @r_losartan2=(SELECT id_residente FROM Residente WHERE ci='3.210.455');
SET @r_losartan3=(SELECT id_residente FROM Residente WHERE ci='6.557.927');
SET @r_losartan4=(SELECT id_residente FROM Residente WHERE ci='8.391.833');
SET @r_losartan5=(SELECT id_residente FROM Residente WHERE ci='7.252.749');
SET @r_losartan6=(SELECT id_residente FROM Residente WHERE ci='5.232.856');
-- losartan: 6 salidas de 8
CALL registrar_movimiento(@l_losartan,@r_losartan0,'salida',8,CURRENT_DATE()-INTERVAL 0 DAY,'Dosis de la mañana');
CALL registrar_movimiento(@l_losartan,@r_losartan1,'salida',8,CURRENT_DATE()-INTERVAL 4 DAY,'Dosis de la mañana');
CALL registrar_movimiento(@l_losartan,@r_losartan2,'salida',8,CURRENT_DATE()-INTERVAL 8 DAY,'Dosis de la mañana');
CALL registrar_movimiento(@l_losartan,@r_losartan3,'salida',8,CURRENT_DATE()-INTERVAL 12 DAY,'Dosis de la mañana');
CALL registrar_movimiento(@l_losartan,@r_losartan4,'salida',8,CURRENT_DATE()-INTERVAL 16 DAY,'Dosis de la mañana');
CALL registrar_movimiento(@l_losartan,@r_losartan5,'salida',8,CURRENT_DATE()-INTERVAL 20 DAY,'Dosis de la mañana');
SET @r_paracetamol0=(SELECT id_residente FROM Residente WHERE ci='5.232.856');
SET @r_paracetamol1=(SELECT id_residente FROM Residente WHERE ci='4.147.670');
SET @r_paracetamol2=(SELECT id_residente FROM Residente WHERE ci='7.984.663');
SET @r_paracetamol3=(SELECT id_residente FROM Residente WHERE ci='9.127.876');
SET @r_paracetamol4=(SELECT id_residente FROM Residente WHERE ci='6.228.807');
-- paracetamol: 6 salidas de 10
CALL registrar_movimiento(@l_paracetamol,@r_paracetamol0,'salida',10,CURRENT_DATE()-INTERVAL 1 DAY,'Dolor articular');
CALL registrar_movimiento(@l_paracetamol,@r_paracetamol1,'salida',10,CURRENT_DATE()-INTERVAL 5 DAY,'Dolor articular');
CALL registrar_movimiento(@l_paracetamol,@r_paracetamol2,'salida',10,CURRENT_DATE()-INTERVAL 9 DAY,'Dolor articular');
CALL registrar_movimiento(@l_paracetamol,@r_paracetamol3,'salida',10,CURRENT_DATE()-INTERVAL 13 DAY,'Dolor articular');
CALL registrar_movimiento(@l_paracetamol,@r_paracetamol4,'salida',10,CURRENT_DATE()-INTERVAL 17 DAY,'Dolor articular');
CALL registrar_movimiento(@l_paracetamol,@r_paracetamol0,'salida',10,CURRENT_DATE()-INTERVAL 21 DAY,'Dolor articular');
SET @r_metformina0=(SELECT id_residente FROM Residente WHERE ci='6.715.153');
SET @r_metformina1=(SELECT id_residente FROM Residente WHERE ci='9.537.895');
SET @r_metformina2=(SELECT id_residente FROM Residente WHERE ci='5.102.778');
SET @r_metformina3=(SELECT id_residente FROM Residente WHERE ci='1.590.768');
-- metformina: 4 salidas de 10
CALL registrar_movimiento(@l_metformina,@r_metformina0,'salida',10,CURRENT_DATE()-INTERVAL 1 DAY,'Dosis con el desayuno');
CALL registrar_movimiento(@l_metformina,@r_metformina1,'salida',10,CURRENT_DATE()-INTERVAL 5 DAY,'Dosis con el desayuno');
CALL registrar_movimiento(@l_metformina,@r_metformina2,'salida',10,CURRENT_DATE()-INTERVAL 9 DAY,'Dosis con el desayuno');
CALL registrar_movimiento(@l_metformina,@r_metformina3,'salida',10,CURRENT_DATE()-INTERVAL 13 DAY,'Dosis con el desayuno');
SET @r_omeprazol0=(SELECT id_residente FROM Residente WHERE ci='6.228.807');
SET @r_omeprazol1=(SELECT id_residente FROM Residente WHERE ci='4.112.596');
SET @r_omeprazol2=(SELECT id_residente FROM Residente WHERE ci='8.925.771');
-- omeprazol: 3 salidas de 10
CALL registrar_movimiento(@l_omeprazol,@r_omeprazol0,'salida',10,CURRENT_DATE()-INTERVAL 1 DAY,'Dosis en ayunas');
CALL registrar_movimiento(@l_omeprazol,@r_omeprazol1,'salida',10,CURRENT_DATE()-INTERVAL 5 DAY,'Dosis en ayunas');
CALL registrar_movimiento(@l_omeprazol,@r_omeprazol2,'salida',10,CURRENT_DATE()-INTERVAL 9 DAY,'Dosis en ayunas');
SET @r_enalapril0=(SELECT id_residente FROM Residente WHERE ci='8.925.771');
SET @r_enalapril1=(SELECT id_residente FROM Residente WHERE ci='9.501.507');
-- enalapril: 2 salidas de 10
CALL registrar_movimiento(@l_enalapril,@r_enalapril0,'salida',10,CURRENT_DATE()-INTERVAL 1 DAY,'Control de presión');
CALL registrar_movimiento(@l_enalapril,@r_enalapril1,'salida',10,CURRENT_DATE()-INTERVAL 5 DAY,'Control de presión');
-- Otros insumos
SET @r_u0=(SELECT id_residente FROM Residente WHERE ci='6.715.153');
SET @r_u1=(SELECT id_residente FROM Residente WHERE ci='9.537.895');
SET @r_u2=(SELECT id_residente FROM Residente WHERE ci='8.531.140');
SET @r_u3=(SELECT id_residente FROM Residente WHERE ci='6.228.807');
SET @r_u4=(SELECT id_residente FROM Residente WHERE ci='1.590.768');
SET @r_u5=(SELECT id_residente FROM Residente WHERE ci='8.925.771');
CALL registrar_movimiento(@l_gasas,NULL,'entrada',50,CURRENT_DATE()-INTERVAL 10 DAY,'Reposición mensual');
CALL registrar_movimiento(@l_jeringas,NULL,'entrada',100,CURRENT_DATE()-INTERVAL 15 DAY,'Compra a proveedor');
CALL registrar_movimiento(@l_guantes,@r_u1,'salida',50,CURRENT_DATE()-INTERVAL 6 DAY,'Uso de enfermería');
CALL registrar_movimiento(@l_alcohol,@r_u2,'salida',5,CURRENT_DATE()-INTERVAL 9 DAY,'Curaciones');
CALL registrar_movimiento(@l_jeringas,@r_u3,'salida',40,CURRENT_DATE()-INTERVAL 12 DAY,'Aplicación de inyectables');
CALL registrar_movimiento(@l_panales,@r_u4,'salida',20,CURRENT_DATE()-INTERVAL 3 DAY,'Higiene diaria');
CALL registrar_movimiento(@l_jabon,@r_u5,'salida',3,CURRENT_DATE()-INTERVAL 5 DAY,'Aseo personal');

COMMIT;

-- Verificación rápida (debe salir 25 residentes activos)
SELECT COUNT(*) AS residentes_activos FROM Residente WHERE fecha_baja IS NULL;
SELECT nombre,stock_fisico,stock_disponible,stock_min FROM v_stock ORDER BY nombre;

INSERT IGNORE INTO Proveedor (nombre,telefono) VALUES
 ('Droguería Illimani','2 2334455'),
 ('Insumos Médicos del Altiplano','2 2556677'),
 ('Distribuidora Hospitalaria Sopocachi','2 2119988'),
 ('Farmacia Cruz del Sur','2 2742310');
 set sql_safe_updates = 0;

UPDATE Residente
SET contacto_familiar = REGEXP_REPLACE(contacto_familiar,
  '09([0-9])([0-9]) ([0-9])([0-9])([0-9]) ([0-9]{3})$', '7$2$3$4 $5$6')
WHERE contacto_familiar REGEXP '09[0-9]{2} [0-9]{3} [0-9]{3}$';

SELECT contacto_familiar FROM Residente;

UPDATE Residente
SET ci = REPLACE(ci, '.', '');

SET SQL_SAFE_UPDATES = 1;
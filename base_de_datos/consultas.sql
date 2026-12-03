USE gestion_tercera_edad;
SELECT nombre,categoria,stock_fisico,stock_disponible,stock_min
FROM v_stock WHERE stock_disponible < stock_min ORDER BY nombre;
CALL consultar_vencimientos(30);
SELECT r.ci,r.nombre,r.apellidos,COUNT(h.id_historial) AS registros
FROM Residente r LEFT JOIN Historial h ON h.id_residente=r.id_residente
GROUP BY r.id_residente,r.ci,r.nombre,r.apellidos ORDER BY registros DESC;
SELECT tipo,COUNT(*) AS movimientos,SUM(cantidad) AS unidades
FROM Movimiento GROUP BY tipo;

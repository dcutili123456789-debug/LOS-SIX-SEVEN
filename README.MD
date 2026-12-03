# La Estancia

Aplicación de escritorio en Python y Tkinter para gestionar residentes, historial clínico, prescripciones, suministros y movimientos de inventario. La base de datos es MySQL.

## Requisitos

- MySQL 8.0.16 o posterior de la serie 8 y su cliente `mysql`.
- Python 3.10 o posterior con Tkinter.
- Una cuenta de MySQL con permisos de instalación para el SQL y una cuenta de aplicación con los permisos que necesitan los formularios.

## Instalación nueva

Desde la raíz del repositorio, abra el cliente MySQL con una cuenta autorizada para crear la base y sus objetos, y ejecute:

```sql
SOURCE base_de_datos/instalacion.sql
```

El script crea `gestion_tercera_edad`. Si ya existe, siga el procedimiento de migración. Los tres scripts SQL con nombres en español y espacios corresponden al historial del proyecto.

En la terminal del sistema, instale las dependencias y cree una cuenta de la aplicación:

```sh
python -m pip install -r programacion/requirements.txt
python programacion/crear_usuario.py
python programacion/main.py
```

El programa lee `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` y `DB_NAME` desde `programacion/.env` o el entorno. Las variables del entorno tienen prioridad. El registro solicita la contraseña sin mostrarla y almacena PBKDF2-HMAC-SHA-256 con sal aleatoria. Cada cuenta heredada con SHA-256 se actualiza en su siguiente inicio de sesión correcto.

## Migrar una base existente

La migración requiere el esquema de la segunda versión, con o sin el archivo de integridad original.

1. Detenga todas las copias de la app. Haga un respaldo completo y compruebe la restauración en una base aislada. Use las opciones `--routines --triggers` de `mysqldump` para incluir los objetos SQL.
2. Desde la raíz ejecute `SOURCE base_de_datos/migracion.sql` en una sesión MySQL que se detenga ante errores. Por ejemplo, `mysql --abort-source-on-error -u USUARIO -p -e "SOURCE base_de_datos/migracion.sql"`. Revise cualquier error antes de continuar. Si el script encuentra insumos duplicados por nombre y categoría, hay que resolverlos preservando sus referencias antes de instalar la restricción.
3. Compare el número de residentes, historiales y movimientos y el saldo por lote con el respaldo. La migración amplía la columna de contraseñas, añade la fecha de baja e instala los objetos de inventario. Los movimientos históricos y sus saldos se conservan.
4. Inicie la versión nueva de la app. Los triggers asumen el ajuste del saldo. Una versión antigua de Python aplicaría un segundo ajuste.

MySQL confirma automáticamente los cambios de estructura. Si un paso falla, mantenga la aplicación detenida y corrija la causa antes de repetir la migración. Si necesita volver a la versión previa, restaure el respaldo completo.

## Operación y demostración

- **Suministros** registra el saldo inicial del lote. **Movimientos** registra las entradas y salidas posteriores. Un trigger ajusta el saldo en la misma transacción y rechaza operaciones sobre lotes vencidos o salidas sin stock suficiente. La fecha de vencimiento cuenta como último día de vigencia.
- **Consultas** muestra stock disponible, lotes vencidos o próximos a vencer y los registros existentes. Puede editar el contacto familiar, la evolución clínica y el vencimiento. La baja de un residente conserva sus relaciones. Un registro clínico con prescripciones y un lote con saldo o movimientos se conservan. Los movimientos forman el historial de auditoría.
- **Estadísticas** suma unidades de los movimientos y usa el stock disponible. Los porcentajes de las gráficas con cinco resultados se calculan sobre esos resultados.
- Ejecute `SOURCE base_de_datos/demo.sql` una vez en una instalación nueva reservada para pruebas. Carga datos ficticios y deja 10 unidades de un lote que vence dentro de 20 días.
- Ejecute `SOURCE base_de_datos/consultas.sql` para consultar faltantes, vencimientos, historiales por residente y unidades por tipo de movimiento. `CALL consultar_vencimientos(30)` incluye existencias vencidas y las que vencen en los próximos 30 días.

## Equipo

| N° | Nombre completo | Rol | Usuario de GitHub |
|---|---|---|---|
| 1 | Deivid Jesep Mallea | product owner/developer | josepmallea62 |
| 2 | Pablo Mateo Camacho Gonzales | lider de documento/developer| thmtx |
| 3 | Diego Cutilli Condori | scrum master/developer| dcutilli123456789 |
| 4 | Jhanio Raul Suxo | developer | jhanniorm0104 |

# 🛠️ Tecnologías utilizadas

| Tecnología | Versión / información |
|---|---|
| Python | **3.14** |
| Tkinter | Incluido con Python |
| MySQL | Base de datos utilizada |
| Git | Control de versiones |
| GitHub | Repositorio del proyecto |

> La versión de Python utilizada en el proyecto corresponde a **Python 3.14**. El archivo `__pycache__/login.cpython-314.pyc` confirma el entorno CPython 3.14 utilizado.

[Bitácora del proyecto](BITACORA.MD)

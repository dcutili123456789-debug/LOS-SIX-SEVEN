# La Estancia

Aplicación de escritorio desarrollada en Python mediante la biblioteca Tkinter, orientada a la gestión integral de residentes. Permite administrar datos personales, consultar y actualizar historiales clínicos, controlar prescripciones médicas, gestionar suministros y registrar los movimientos de inventario, facilitando el seguimiento de entradas y salidas de productos. Cuenta con una interfaz gráfica organizada por módulos que permite acceder fácilmente a sus diferentes funciones. Para almacenar, organizar y administrar toda la información del sistema, utiliza una base de datos MySQL.


## Estructura del proyecto

```text
.
├── README.MD
├── BITACORA.MD
├── mockup_final.pdf
├── base_de_datos/
│   ├── instalacion.sql
│   ├── migracion.sql
│   ├── demo.sql
│   ├── DATOS_DE_PRUEBA2.sql
│   ├── consultas.sql
│   ├── los six seven.sql
│   └── segunda version base de datos.sql
└── programacion/
    ├── .env
    ├── main.py
    ├── db.py
    ├── crear_usuario.py
    ├── requirements.txt
    └── ventanas/
        ├── consultas.py
        ├── estadisticas.py
        ├── estilo.py
        ├── graficas.py
        ├── historial.py
        ├── inicio.py
        ├── login.py
        ├── movimiento.py
        ├── reportes.py
        ├── residentes.py
        └── suministros.py
```

## Guía de instalación en otra PC con Windows

### 1. Instalar los requisitos

- **[Git para Windows](https://git-scm.com/install/windows)** para copiar el repositorio. También puede descargarlo desde GitHub con **Code → Download ZIP**.
- **[Python 3.13 de 64 bits](https://www.python.org/downloads/windows/)** con **pip** y **Tcl/Tk**. Durante la instalación, habilite la opción para agregar Python al PATH. Tcl/Tk permite abrir las ventanas.
- **[MySQL Community Server 8.0](https://dev.mysql.com/downloads/installer/)** con el cliente de línea de comandos. La documentación anterior indica que la aplicación se probó con MySQL **8.0.46**. Configure el servidor como servicio de Windows, conserve el puerto **3306** si está disponible y guarde la contraseña del administrador `root`. MySQL Workbench es opcional.

Abra **Símbolo del sistema (CMD)** desde el menú Inicio y compruebe lo siguiente:

```bat
git --version
python --version
python -m tkinter
```

El último comando debe abrir una ventana pequeña. Ciérrela antes de continuar. Si Windows no reconoce un comando que acaba de instalar, cierre y abra CMD nuevamente.

### 2. Copiar el repositorio y entrar en la carpeta

En CMD, sitúese en una carpeta donde quiera guardar el proyecto y ejecute:

```bat
git clone --branch main https://github.com/dcutili123456789-debug/LOS-SIX-SEVEN.git
cd LOS-SIX-SEVEN
dir
```

Si ya tiene una copia del repositorio, cierre la aplicación, respalde su configuración local `.env` fuera del repositorio y revise `git status` antes de ejecutar `git pull --ff-only origin main`. Si hay cambios locales o conflictos, consérvelos y resuélvalos antes de continuar. No vuelva a clonar encima de una carpeta existente.

Si descargó el ZIP, extráigalo y abra CMD en la carpeta extraída. Está en el lugar correcto si `dir` muestra las carpetas `base_de_datos` y `programacion`. Ejecute los siguientes pasos desde esa misma carpeta.

### 3. Crear la base de datos local

Compruebe que el servicio de MySQL esté **En ejecución** en la aplicación **Servicios** de Windows. En el mismo CMD, configure la ruta del cliente:

```bat
set "MYSQL_EXE=C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
"%MYSQL_EXE%" --version
```

Si instaló MySQL en otra carpeta, cambie esa ruta por la de su archivo `mysql.exe`. Si el comando `mysql --version` ya funciona, puede usar `set "MYSQL_EXE=mysql"`.

Para una **instalación nueva**, ejecute este comando en CMD y escriba la contraseña de `root` cuando MySQL se la pida:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos\instalacion.sql
```

La contraseña se escribe aunque la terminal no muestre caracteres. El script crea `gestion_tercera_edad` con sus tablas, vistas y reglas de inventario. Si la base ya existe, no vuelva a ejecutar el script de instalación sobre ella. Si contiene datos de una versión antigua, consulte [Migrar una base existente](#migrar-una-base-existente).

#### 3.1. Cargar los datos de prueba actuales (opcional)

Para la demostración completa utilice [`DATOS_DE_PRUEBA2.sql`](base_de_datos/DATOS_DE_PRUEBA2.sql). Contiene 26 residentes (25 activos y uno dado de baja), 34 registros clínicos, 22 prescripciones y 28 movimientos, además de insumos, lotes y proveedores.

Ejecute **solo uno** de los archivos de demostración: `DATOS_DE_PRUEBA2.sql` o `demo.sql` (demostración mínima). No cargue ambos ni repita la carga. Use una base local de pruebas recién instalada, sin datos previos de residentes, historiales ni inventario. Si necesita conservar información existente, respáldela y trabaje en una instalación de pruebas aislada. No ejecute el script sobre datos reales.

Desde CMD, en la raíz del repositorio, ejecute:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos\DATOS_DE_PRUEBA2.sql
```

Introduzca la contraseña de MySQL. Revise que el archivo termine sin errores. Si falla, detenga la instalación y compruebe qué operaciones quedaron confirmadas antes de intentar nuevamente: el script contiene un COMMIT seguido de operaciones adicionales.

También puede utilizar **MySQL Workbench**: conéctese al servidor local, abra **File → Open SQL Script**, seleccione `instalacion.sql` para una base nueva y ejecute todo el archivo. Después abra `DATOS_DE_PRUEBA2.sql` y ejecútelo completo con la opción de detenerse ante errores habilitada. No ejecute los scripts históricos. Si la base ya existe, no vuelva a ejecutar `instalacion.sql`; consulte la sección de migración o utilice una instalación de prueba aislada.

Para verificar la carga:

```sql
USE gestion_tercera_edad;
SELECT COUNT(*) AS residentes_activos FROM Residente WHERE fecha_baja IS NULL;
SELECT COUNT(*) AS historiales FROM Historial;
SELECT COUNT(*) AS prescripciones FROM Prescripcion;
SELECT COUNT(*) AS movimientos FROM Movimiento;
```

Los resultados esperados en una base de prueba limpia son 25, 34, 22 y 28, respectivamente. Los estados de vencimiento dependen de la fecha del servidor; algunos lotes tienen fechas fijas y podría ser necesario revisar esas fechas en una futura carga. El archivo no crea el usuario de acceso a la aplicación.

Si prefiere la demostración mínima en lugar de la completa, ejecute únicamente `demo.sql` en una base de prueba nueva:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos\demo.sql
```

Opcionalmente, ejecute las consultas de comprobación:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos\consultas.sql
```

### 4. Dar acceso a la aplicación y probar la conexión

En CMD, abra el cliente como administrador:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p
```

Cuando aparezca el indicador `mysql>`, ejecute estos comandos. Cambie `ContraseñaLocalDeEjemplo` por una contraseña propia y guárdela para el paso siguiente.

```sql
CREATE USER 'la_estancia_app'@'localhost' IDENTIFIED BY 'ContraseñaLocalDeEjemplo';
GRANT SELECT, INSERT, UPDATE, DELETE ON gestion_tercera_edad.* TO 'la_estancia_app'@'localhost';
EXIT;
```

Si la cuenta ya existe, no necesita crearla de nuevo: compruebe sus permisos y use la contraseña local correspondiente.

Ya de vuelta en CMD, pruebe la cuenta con la contraseña que acaba de crear:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u la_estancia_app -p -D gestion_tercera_edad -e "SELECT DATABASE() AS base_conectada;"
```

Si aparece `gestion_tercera_edad`, la cuenta puede conectarse a la base desde esa PC.

### 5. Configurar y abrir La Estancia

En CMD, abra el archivo de configuración de **su copia local**:

```bat
notepad programacion\.env
```

Guárdelo con los datos del MySQL de esa PC. Sustituya la contraseña de ejemplo por la que configuró para `la_estancia_app`.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=la_estancia_app
DB_PASSWORD='ContraseñaLocalDeEjemplo'
DB_NAME=gestion_tercera_edad
```

Guarde la configuración con la contraseña real únicamente en su copia local. El archivo `.env` permanece en el repositorio, pero no debe publicar las credenciales reales de su computadora. Si MySQL usa otro puerto, cámbielo en el archivo y en los comandos anteriores. Si el servidor está en otro equipo, use la dirección y el puerto que le indique su administrador y una cuenta autorizada para conectarse desde su PC.

En el mismo CMD, instale las dependencias en la carpeta local `.venv` y cree el usuario con el que entrará a La Estancia:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r programacion\requirements.txt
.venv\Scripts\python.exe programacion\crear_usuario.py
```

El último comando solicita un nombre de usuario y una contraseña de al menos **12 caracteres**. Esa es la cuenta para entrar a la pantalla de La Estancia. La cuenta `la_estancia_app` se usa para la conexión de Python con MySQL. Si ya dispone de una cuenta de La Estancia, no necesita volver a crearla.

Abra la aplicación:

```bat
.venv\Scripts\python.exe programacion\main.py
```

Inicie sesión con el usuario que creó. Si cargó `DATOS_DE_PRUEBA2.sql`, compruebe que **Inicio** muestra 25 residentes activos y revise las alertas, las gráficas y los reportes. Si cargó solamente `demo.sql`, abra **Reportes → Stock → Generar** y compruebe que aparecen 10 unidades del medicamento ficticio. En las siguientes ocasiones, basta con abrir CMD en la carpeta del repositorio y ejecutar el comando de apertura.

Si la aplicación indica **Access denied**, repita la prueba de conexión del paso 4 con los mismos datos del archivo `.env`. Si indica **Can't connect to MySQL server**, compruebe el servicio, la dirección y el puerto. Si al abrir aparece un error de módulos, repita la instalación de dependencias usando el Python de `.venv`.

### Scripts SQL históricos

Para consultar cómo se instalaba la versión anterior, el orden era:

1. [`los six seven.sql`](base_de_datos/los%20six%20seven.sql)
2. [`segunda version base de datos.sql`](base_de_datos/segunda%20version%20base%20de%20datos.sql)
3. `integridad de la base de datos.sql` (archivo histórico, ya no está en la rama actual).

En una instalación nueva del proyecto actual, el esquema completo se instala en el paso 3 con [`instalacion.sql`](base_de_datos/instalacion.sql).

## Migrar una base existente

La migración parte de una base que ya recibió `los six seven.sql` y `segunda version base de datos.sql`. Puede tener aplicado también `integridad de la base de datos.sql`.

1. Detenga todas las copias de la app. Haga un respaldo completo y compruebe la restauración en una base aislada. Use las opciones `--routines --triggers` de `mysqldump` para incluir los objetos SQL.
2. Desde la raíz del repositorio, ejecute en CMD (Símbolo del sistema) `"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos/migracion.sql`. Este modo detiene el script ante un error si se ejecuta sin `--force`. Revise cualquier error antes de continuar. Si el script encuentra insumos duplicados por nombre y categoría, hay que resolverlos preservando sus referencias antes de instalar la restricción.
3. Compare el número de residentes, historiales y movimientos y el saldo por lote con el respaldo. La migración amplía la columna de contraseñas, añade la fecha de baja e instala los objetos de inventario. Los movimientos históricos y sus saldos se conservan.
4. Inicie la versión nueva de la app. Los triggers asumen el ajuste del saldo. Una versión antigua de Python aplicaría un segundo ajuste.

MySQL confirma automáticamente los cambios de estructura. Si un paso falla, mantenga la aplicación detenida y corrija la causa antes de repetir la migración. Si necesita volver a la versión previa, restaure el respaldo completo.

## Operación y demostración

- **Inicio** muestra residentes activos, insumos bajo el mínimo y alertas de lotes vencidos o próximos a vencer.
- **Residentes** valida el CI, los nombres y las fechas, y admite edades actuales de 60 a 110 años. La fecha de ingreso debe corresponder a una edad de al menos 60 años.
- **Suministros** registra el saldo inicial del lote. **Movimientos** registra las entradas y salidas posteriores. Un trigger ajusta el saldo en la misma transacción y rechaza operaciones sobre lotes vencidos o salidas sin stock suficiente. La fecha de vencimiento cuenta como último día de vigencia.
- **Consultas** muestra stock disponible, lotes vencidos o próximos a vencer y los registros existentes. Puede editar el contacto familiar, la evolución clínica y el vencimiento. La baja de un residente conserva sus relaciones. Un registro clínico con prescripciones y un lote con saldo o movimientos se conservan. Los movimientos forman el historial de auditoría.
- **Reportes** incluye stock, reposición necesaria, vencimientos, movimientos, residentes, historial clínico, prescripciones y proveedores. Seleccione el tipo, pulse **Generar** y use **Exportar CSV** para guardar las filas mostradas o la opción de exportación PNG cuando haya una gráfica disponible.
- **Estadísticas** incluye nueve opciones: grupos de edad, sexo, ingresos por año, patologías, medicamentos recetados, stock frente al mínimo, vencimientos, movimientos por mes y stock por proveedor. Las funciones de cálculo y representación se centralizan en `graficas.py`.
- El archivo `base_de_datos/consultas.sql` incluye ejemplos de faltantes, vencimientos, historiales por residente y unidades por tipo de movimiento. `CALL consultar_vencimientos(30)` incluye existencias vencidas y las que vencen en los próximos 30 días.

## Equipo

| N° | Nombre completo | Rol | Usuario de GitHub |
|---|---|---|---|
| 1 | Deivid Jesep Mallea | product owner/developer | josepmallea62-arch |
| 2 | Pablo Mateo Camacho Gonzales | lider de documento/developer| thmtx |
| 3 | Diego Cutilli Condori | scrum master/developer| dcutilli123456789 |
| 4 | Jaime Grabriel Murga Machaca| developer | murgabojaime-a11y |

[Bitácora del proyecto](BITACORA.MD)

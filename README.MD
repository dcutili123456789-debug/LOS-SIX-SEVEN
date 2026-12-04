# La Estancia

Aplicación de escritorio desarrollada en Python mediante la biblioteca Tkinter, orientada a la gestión integral de residentes. Permite administrar datos personales, consultar y actualizar historiales clínicos, controlar prescripciones médicas, gestionar suministros y registrar los movimientos de inventario, facilitando el seguimiento de entradas y salidas de productos. Cuenta con una interfaz gráfica organizada por módulos que permite acceder fácilmente a sus diferentes funciones. Para almacenar, organizar y administrar toda la información del sistema, utiliza una base de datos MySQL.

## Estructura del proyecto

```text
.
├── README.MD
├── BITACORA.MD
├── base_de_datos/
│   ├── instalacion.sql
│   ├── migracion.sql
│   ├── demo.sql
│   ├── consultas.sql
│   ├── los six seven.sql
│   ├── segunda version base de datos.sql
│   └── integridad de la base de datos.sql
└── programacion/
    ├── .env
    ├── main.py
    ├── db.py
    ├── crear_usuario.py
    ├── requirements.txt
    └── ventanas/
        ├── base.py
        ├── consultas.py
        ├── estadisticas.py
        ├── estilo.py
        ├── historial.py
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
- **[MySQL Community Server 8.0](https://dev.mysql.com/downloads/installer/)** con el cliente de línea de comandos. La aplicación se probó con MySQL **8.0.46**. Configure el servidor como servicio de Windows, conserve el puerto **3306** si está disponible y guarde la contraseña del administrador `root`. MySQL Workbench es opcional.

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

La contraseña se escribe aunque la terminal no muestre caracteres. El script crea `gestion_tercera_edad` con sus tablas, vistas y reglas de inventario. Si la base ya existe y contiene datos, consulte [Migrar una base existente](#migrar-una-base-existente).

Para una **demostración**, puede cargar datos ficticios una sola vez después de instalar una base de prueba nueva. Luego puede ejecutar las consultas de ejemplo:

```bat
"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos\demo.sql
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

Guarde la configuración con la contraseña real únicamente en su copia local. Si MySQL usa otro puerto, cámbielo en el archivo y en los comandos anteriores. Si el servidor está en otro equipo, use la dirección y el puerto que le indique su administrador y una cuenta autorizada para conectarse desde su PC.

En el mismo CMD, instale las dependencias en la carpeta local `.venv` y cree el usuario con el que entrará a La Estancia:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r programacion\requirements.txt
.venv\Scripts\python.exe programacion\crear_usuario.py
```

El último comando solicita un nombre de usuario y una contraseña de al menos **12 caracteres**. Esa es la cuenta para entrar a la pantalla de La Estancia. La cuenta `la_estancia_app` se usa para la conexión de Python con MySQL.

Abra la aplicación:

```bat
.venv\Scripts\python.exe programacion\main.py
```

Inicie sesión con el usuario que creó. Si cargó la demostración, abra **Reportes → Stock → Generar** para comprobar que se muestran **10 unidades** del medicamento ficticio. En las siguientes ocasiones, basta con abrir CMD en la carpeta del repositorio y ejecutar el comando de apertura.

Si la aplicación indica **Access denied**, repita la prueba de conexión del paso 4 con los mismos datos del archivo `.env`. Si indica **Can't connect to MySQL server**, compruebe el servicio, la dirección y el puerto. Si al abrir aparece un error de módulos, repita la instalación de dependencias usando el Python de `.venv`.

### Scripts SQL históricos

Para consultar cómo se instalaba la versión anterior, el orden era:

1. [`los six seven.sql`](base_de_datos/los%20six%20seven.sql)
2. [`segunda version base de datos.sql`](base_de_datos/segunda%20version%20base%20de%20datos.sql)
3. [`integridad de la base de datos.sql`](base_de_datos/integridad%20de%20la%20base%20de%20datos.sql)

En una instalación nueva del proyecto actual, el esquema completo se instala en el paso 3 con [`instalacion.sql`](base_de_datos/instalacion.sql).

## Migrar una base existente

La migración parte de una base que ya recibió `los six seven.sql` y `segunda version base de datos.sql`. Puede tener aplicado también `integridad de la base de datos.sql`.

1. Detenga todas las copias de la app. Haga un respaldo completo y compruebe la restauración en una base aislada. Use las opciones `--routines --triggers` de `mysqldump` para incluir los objetos SQL.
2. Desde la raíz del repositorio, ejecute en CMD (Símbolo del sistema) `"%MYSQL_EXE%" -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4 --batch < base_de_datos/migracion.sql`. Este modo detiene el script ante un error si se ejecuta sin `--force`. Revise cualquier error antes de continuar. Si el script encuentra insumos duplicados por nombre y categoría, hay que resolverlos preservando sus referencias antes de instalar la restricción.
3. Compare el número de residentes, historiales y movimientos y el saldo por lote con el respaldo. La migración amplía la columna de contraseñas, añade la fecha de baja e instala los objetos de inventario. Los movimientos históricos y sus saldos se conservan.
4. Inicie la versión nueva de la app. Los triggers asumen el ajuste del saldo. Una versión antigua de Python aplicaría un segundo ajuste.

MySQL confirma automáticamente los cambios de estructura. Si un paso falla, mantenga la aplicación detenida y corrija la causa antes de repetir la migración. Si necesita volver a la versión previa, restaure el respaldo completo.

## Operación y demostración

- **Suministros** registra el saldo inicial del lote. **Movimientos** registra las entradas y salidas posteriores. Un trigger ajusta el saldo en la misma transacción y rechaza operaciones sobre lotes vencidos o salidas sin stock suficiente. La fecha de vencimiento cuenta como último día de vigencia.
- **Consultas** muestra stock disponible, lotes vencidos o próximos a vencer y los registros existentes. Puede editar el contacto familiar, la evolución clínica y el vencimiento. La baja de un residente conserva sus relaciones. Un registro clínico con prescripciones y un lote con saldo o movimientos se conservan. Los movimientos forman el historial de auditoría.
- **Reportes** genera tablas de stock, vencimientos y movimientos por fecha. Seleccione el tipo, pulse **Generar** y use **Exportar CSV** para guardar las filas mostradas.
- **Estadísticas** suma unidades de los movimientos y usa el stock disponible. Los porcentajes de las gráficas con cinco resultados se calculan sobre esos resultados.
- El archivo `base_de_datos/consultas.sql` incluye ejemplos de faltantes, vencimientos, historiales por residente y unidades por tipo de movimiento. `CALL consultar_vencimientos(30)` incluye existencias vencidas y las que vencen en los próximos 30 días.

## Equipo

| N° | Nombre completo | Rol | Usuario de GitHub |
|---|---|---|---|
| 1 | Deivid Jesep Mallea | product owner/developer | josepmallea62-arch |
| 2 | Pablo Mateo Camacho Gonzales | lider de documento/developer| thmtx |
| 3 | Diego Cutilli Condori | scrum master/developer| dcutilli123456789 |
| 4 | Jaime Grabriel Murga Machaca| developer | murgabojaime-a11y |

[Bitácora del proyecto](BITACORA.MD)

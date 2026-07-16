# Integración SQL Server - SGMVC

## 1. Crear la base de datos

Abra SQL Server Management Studio y ejecute:

```sql
database/SGMVC_SQLServer.sql
```

El script crea la base `SGMVC`, esquemas, tablas, vistas, procedimientos almacenados y catálogos iniciales.

## 2. Instalar dependencias de Python

```powershell
pip install -r requirements.txt
```

También debe estar instalado el driver ODBC de SQL Server. La configuración por defecto usa:

```text
ODBC Driver 17 for SQL Server
```

## 3. Configurar conexión

Por defecto la app intenta conectarse a:

```text
SERVER=localhost\SQLEXPRESS;DATABASE=SGMVC;Trusted_Connection=yes
```

Si su servidor o instancia tiene otro nombre, cree un archivo `.env` o configure la variable de entorno:

```powershell
$env:SGMVC_DB_CONNECTION="DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=SGMVC;Trusted_Connection=yes;TrustServerCertificate=yes;"
```

## 4. Comportamiento de la app

Si `pyodbc` o SQL Server no están disponibles, los módulos siguen funcionando con datos simulados. Cuando la conexión existe, se usan los datos de SQL Server para usuarios, clientes, proveedores, inventario y reportes de ventas.

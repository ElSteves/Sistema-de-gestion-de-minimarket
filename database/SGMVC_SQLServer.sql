/*
    SGMVC - Sistema de Gestión del Minimarket "Víveres El Carrizal"
    Motor objetivo: Microsoft SQL Server 2022 Express
    Base elaborada a partir del Documento Visión v0.9 y la matriz LFR del Grupo 5.

    IMPORTANTE:
    - Ejecute este script en SQL Server Management Studio con un usuario que pueda crear bases de datos.
    - La aplicación debe almacenar únicamente hashes de contraseña, nunca contraseñas en texto plano.
    - Las operaciones transaccionales de ingresos, ventas y caja deben ejecutarse mediante los procedimientos incluidos.
*/

USE master;
GO

IF DB_ID(N'SGMVC') IS NULL
BEGIN
    EXEC(N'CREATE DATABASE SGMVC');
END;
GO

USE SGMVC;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET XACT_ABORT ON;
GO

/* =========================================================
   1. ESQUEMAS
   ========================================================= */
IF SCHEMA_ID(N'cat') IS NULL EXEC(N'CREATE SCHEMA cat');
IF SCHEMA_ID(N'cfg') IS NULL EXEC(N'CREATE SCHEMA cfg');
IF SCHEMA_ID(N'seg') IS NULL EXEC(N'CREATE SCHEMA seg');
IF SCHEMA_ID(N'mae') IS NULL EXEC(N'CREATE SCHEMA mae');
IF SCHEMA_ID(N'inv') IS NULL EXEC(N'CREATE SCHEMA inv');
IF SCHEMA_ID(N'comp') IS NULL EXEC(N'CREATE SCHEMA comp');
IF SCHEMA_ID(N'caja') IS NULL EXEC(N'CREATE SCHEMA caja');
IF SCHEMA_ID(N'ven') IS NULL EXEC(N'CREATE SCHEMA ven');
IF SCHEMA_ID(N'adm') IS NULL EXEC(N'CREATE SCHEMA adm');
GO

/* =========================================================
   2. FUNCIONES DE VALIDACIÓN ECUADOR
   ========================================================= */
CREATE OR ALTER FUNCTION dbo.fn_SoloDigitos(@Valor varchar(50))
RETURNS bit
AS
BEGIN
    RETURN CASE
        WHEN @Valor IS NOT NULL
         AND LEN(@Valor) > 0
         AND @Valor NOT LIKE '%[^0-9]%'
        THEN 1 ELSE 0 END;
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_CedulaEcuadorValida(@Cedula varchar(10))
RETURNS bit
AS
BEGIN
    IF @Cedula IS NULL OR LEN(@Cedula) <> 10 OR dbo.fn_SoloDigitos(@Cedula) = 0
        RETURN 0;

    DECLARE @Provincia int = TRY_CONVERT(int, LEFT(@Cedula, 2));
    DECLARE @TercerDigito int = TRY_CONVERT(int, SUBSTRING(@Cedula, 3, 1));

    IF @Provincia NOT BETWEEN 1 AND 24 OR @TercerDigito NOT BETWEEN 0 AND 5
        RETURN 0;

    DECLARE @Suma int = 0;
    DECLARE @I int = 1;
    DECLARE @Digito int;
    DECLARE @Producto int;

    WHILE @I <= 9
    BEGIN
        SET @Digito = TRY_CONVERT(int, SUBSTRING(@Cedula, @I, 1));
        SET @Producto = @Digito * CASE WHEN @I % 2 = 1 THEN 2 ELSE 1 END;
        IF @Producto > 9 SET @Producto -= 9;
        SET @Suma += @Producto;
        SET @I += 1;
    END;

    DECLARE @Verificador int = (10 - (@Suma % 10)) % 10;
    RETURN CASE WHEN @Verificador = TRY_CONVERT(int, RIGHT(@Cedula, 1)) THEN 1 ELSE 0 END;
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_RucEcuadorValido(@Ruc varchar(13))
RETURNS bit
AS
BEGIN
    IF @Ruc IS NULL OR LEN(@Ruc) <> 13 OR dbo.fn_SoloDigitos(@Ruc) = 0
        RETURN 0;

    DECLARE @Provincia int = TRY_CONVERT(int, LEFT(@Ruc, 2));
    DECLARE @Tercer int = TRY_CONVERT(int, SUBSTRING(@Ruc, 3, 1));
    IF @Provincia NOT BETWEEN 1 AND 24 RETURN 0;

    /* Persona natural: los primeros diez dígitos corresponden a una cédula válida. */
    IF @Tercer BETWEEN 0 AND 5
    BEGIN
        IF dbo.fn_CedulaEcuadorValida(LEFT(@Ruc, 10)) = 0 RETURN 0;
        RETURN CASE WHEN RIGHT(@Ruc, 3) <> '000' THEN 1 ELSE 0 END;
    END;

    DECLARE @Suma int = 0;
    DECLARE @Resto int;
    DECLARE @Verificador int;
    DECLARE @Calculado int;

    /* Entidad pública: tercer dígito 6, verificador en posición 9. */
    IF @Tercer = 6
    BEGIN
        SET @Suma =
              TRY_CONVERT(int, SUBSTRING(@Ruc,1,1)) * 3
            + TRY_CONVERT(int, SUBSTRING(@Ruc,2,1)) * 2
            + TRY_CONVERT(int, SUBSTRING(@Ruc,3,1)) * 7
            + TRY_CONVERT(int, SUBSTRING(@Ruc,4,1)) * 6
            + TRY_CONVERT(int, SUBSTRING(@Ruc,5,1)) * 5
            + TRY_CONVERT(int, SUBSTRING(@Ruc,6,1)) * 4
            + TRY_CONVERT(int, SUBSTRING(@Ruc,7,1)) * 3
            + TRY_CONVERT(int, SUBSTRING(@Ruc,8,1)) * 2;
        SET @Resto = @Suma % 11;
        SET @Calculado = CASE WHEN @Resto = 0 THEN 0 ELSE 11 - @Resto END;
        SET @Verificador = TRY_CONVERT(int, SUBSTRING(@Ruc,9,1));
        RETURN CASE WHEN @Calculado = @Verificador AND RIGHT(@Ruc,4) <> '0000' THEN 1 ELSE 0 END;
    END;

    /* Sociedad privada: tercer dígito 9, verificador en posición 10. */
    IF @Tercer = 9
    BEGIN
        SET @Suma =
              TRY_CONVERT(int, SUBSTRING(@Ruc,1,1)) * 4
            + TRY_CONVERT(int, SUBSTRING(@Ruc,2,1)) * 3
            + TRY_CONVERT(int, SUBSTRING(@Ruc,3,1)) * 2
            + TRY_CONVERT(int, SUBSTRING(@Ruc,4,1)) * 7
            + TRY_CONVERT(int, SUBSTRING(@Ruc,5,1)) * 6
            + TRY_CONVERT(int, SUBSTRING(@Ruc,6,1)) * 5
            + TRY_CONVERT(int, SUBSTRING(@Ruc,7,1)) * 4
            + TRY_CONVERT(int, SUBSTRING(@Ruc,8,1)) * 3
            + TRY_CONVERT(int, SUBSTRING(@Ruc,9,1)) * 2;
        SET @Resto = @Suma % 11;
        SET @Calculado = CASE WHEN @Resto = 0 THEN 0 ELSE 11 - @Resto END;
        IF @Calculado = 10 RETURN 0;
        SET @Verificador = TRY_CONVERT(int, SUBSTRING(@Ruc,10,1));
        RETURN CASE WHEN @Calculado = @Verificador AND RIGHT(@Ruc,3) <> '000' THEN 1 ELSE 0 END;
    END;

    RETURN 0;
END;
GO

/* =========================================================
   3. CATÁLOGOS
   ========================================================= */
CREATE TABLE cat.Rol
(
    RolId       smallint IDENTITY(1,1) NOT NULL CONSTRAINT PK_Rol PRIMARY KEY,
    Codigo      varchar(20) NOT NULL CONSTRAINT UQ_Rol_Codigo UNIQUE,
    Nombre      nvarchar(50) NOT NULL,
    Estado      char(1) NOT NULL CONSTRAINT DF_Rol_Estado DEFAULT('A'),
    CONSTRAINT CK_Rol_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE cat.Permiso
(
    PermisoId   smallint IDENTITY(1,1) NOT NULL CONSTRAINT PK_Permiso PRIMARY KEY,
    Codigo      varchar(50) NOT NULL CONSTRAINT UQ_Permiso_Codigo UNIQUE,
    Nombre      nvarchar(100) NOT NULL,
    Modulo      nvarchar(80) NOT NULL
);
GO

CREATE TABLE cat.RolPermiso
(
    RolId       smallint NOT NULL,
    PermisoId   smallint NOT NULL,
    CONSTRAINT PK_RolPermiso PRIMARY KEY (RolId, PermisoId),
    CONSTRAINT FK_RolPermiso_Rol FOREIGN KEY (RolId) REFERENCES cat.Rol(RolId),
    CONSTRAINT FK_RolPermiso_Permiso FOREIGN KEY (PermisoId) REFERENCES cat.Permiso(PermisoId)
);
GO

CREATE TABLE cat.Ciudad
(
    CiudadId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Ciudad PRIMARY KEY,
    Nombre          nvarchar(80) NOT NULL,
    Provincia       nvarchar(80) NOT NULL,
    Estado          char(1) NOT NULL CONSTRAINT DF_Ciudad_Estado DEFAULT('A'),
    CONSTRAINT UQ_Ciudad UNIQUE (Nombre, Provincia),
    CONSTRAINT CK_Ciudad_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE cat.Sucursal
(
    SucursalId      smallint IDENTITY(1,1) NOT NULL CONSTRAINT PK_Sucursal PRIMARY KEY,
    Codigo          varchar(10) NOT NULL CONSTRAINT UQ_Sucursal_Codigo UNIQUE,
    Nombre          nvarchar(100) NOT NULL,
    Direccion       nvarchar(150) NULL,
    Estado          char(1) NOT NULL CONSTRAINT DF_Sucursal_Estado DEFAULT('A'),
    CONSTRAINT CK_Sucursal_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE cat.MetodoPago
(
    MetodoPagoId    tinyint IDENTITY(1,1) NOT NULL CONSTRAINT PK_MetodoPago PRIMARY KEY,
    Codigo          varchar(20) NOT NULL CONSTRAINT UQ_MetodoPago_Codigo UNIQUE,
    Nombre          nvarchar(50) NOT NULL,
    AfectaCaja      bit NOT NULL CONSTRAINT DF_MetodoPago_AfectaCaja DEFAULT(0),
    GeneraCxC       bit NOT NULL CONSTRAINT DF_MetodoPago_GeneraCxC DEFAULT(0),
    Estado          char(1) NOT NULL CONSTRAINT DF_MetodoPago_Estado DEFAULT('A'),
    CONSTRAINT CK_MetodoPago_Estado CHECK (Estado IN ('A','I'))
);
GO

/* =========================================================
   4. CONFIGURACIÓN DEL NEGOCIO
   ========================================================= */
CREATE TABLE cfg.ConfiguracionNegocio
(
    ConfiguracionId     tinyint NOT NULL CONSTRAINT PK_ConfiguracionNegocio PRIMARY KEY,
    Ruc                 varchar(13) NOT NULL,
    NombreComercial     nvarchar(120) NOT NULL,
    Telefono            varchar(10) NULL,
    Direccion           nvarchar(150) NULL,
    PorcentajeIva       decimal(5,2) NOT NULL,
    Moneda              char(3) NOT NULL CONSTRAINT DF_Configuracion_Moneda DEFAULT('USD'),
    MensajeComprobante  nvarchar(250) NULL,
    FechaActualizacion  datetime2(0) NOT NULL CONSTRAINT DF_Configuracion_Fecha DEFAULT(SYSDATETIME()),
    CONSTRAINT CK_Configuracion_Unica CHECK (ConfiguracionId = 1),
    CONSTRAINT CK_Configuracion_Ruc CHECK (dbo.fn_RucEcuadorValido(Ruc) = 1),
    CONSTRAINT CK_Configuracion_Telefono CHECK
    (
        Telefono IS NULL OR
        (LEN(Telefono) BETWEEN 7 AND 10 AND dbo.fn_SoloDigitos(Telefono) = 1)
    ),
    CONSTRAINT CK_Configuracion_Iva CHECK (PorcentajeIva BETWEEN 0 AND 100)
);
GO

/* =========================================================
   5. SEGURIDAD Y USUARIOS
   ========================================================= */
CREATE TABLE seg.Usuario
(
    UsuarioId           int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Usuario PRIMARY KEY,
    CodigoUsuario       AS ('USR' + RIGHT(REPLICATE('0',8) + CONVERT(varchar(8), UsuarioId),8)) PERSISTED,
    Nombres             nvarchar(40) NOT NULL,
    Apellidos           nvarchar(40) NOT NULL,
    Cedula              varchar(10) NOT NULL,
    NombreUsuario       varchar(20) NOT NULL,
    ClaveHash           nvarchar(500) NOT NULL,
    RolId               smallint NOT NULL,
    Estado              char(1) NOT NULL CONSTRAINT DF_Usuario_Estado DEFAULT('A'),
    DebeCambiarClave    bit NOT NULL CONSTRAINT DF_Usuario_CambioClave DEFAULT(0),
    FechaCreacion       datetime2(0) NOT NULL CONSTRAINT DF_Usuario_FechaCreacion DEFAULT(SYSDATETIME()),
    FechaActualizacion  datetime2(0) NULL,
    CONSTRAINT UQ_Usuario_Cedula UNIQUE (Cedula),
    CONSTRAINT UQ_Usuario_NombreUsuario UNIQUE (NombreUsuario),
    CONSTRAINT FK_Usuario_Rol FOREIGN KEY (RolId) REFERENCES cat.Rol(RolId),
    CONSTRAINT CK_Usuario_Nombres CHECK
    (
        LEN(LTRIM(RTRIM(Nombres))) BETWEEN 1 AND 40
        AND Nombres COLLATE Latin1_General_100_BIN2 NOT LIKE N'%[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ ]%'
    ),
    CONSTRAINT CK_Usuario_Apellidos CHECK
    (
        LEN(LTRIM(RTRIM(Apellidos))) BETWEEN 1 AND 40
        AND Apellidos COLLATE Latin1_General_100_BIN2 NOT LIKE N'%[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ ]%'
    ),
    CONSTRAINT CK_Usuario_Cedula CHECK (dbo.fn_CedulaEcuadorValida(Cedula) = 1),
    CONSTRAINT CK_Usuario_NombreUsuario CHECK (LEN(NombreUsuario) BETWEEN 6 AND 20),
    CONSTRAINT CK_Usuario_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE seg.SesionUsuario
(
    SesionId        uniqueidentifier NOT NULL CONSTRAINT DF_Sesion_Id DEFAULT(NEWSEQUENTIALID()),
    UsuarioId       int NOT NULL,
    Equipo          nvarchar(100) NOT NULL,
    FechaInicio     datetime2(0) NOT NULL CONSTRAINT DF_Sesion_Inicio DEFAULT(SYSDATETIME()),
    FechaFin        datetime2(0) NULL,
    DireccionIp     varchar(45) NULL,
    CONSTRAINT PK_SesionUsuario PRIMARY KEY (SesionId),
    CONSTRAINT FK_SesionUsuario_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_Sesion_Fechas CHECK (FechaFin IS NULL OR FechaFin >= FechaInicio)
);
GO

CREATE UNIQUE INDEX UX_SesionUsuario_Activa
ON seg.SesionUsuario(UsuarioId)
WHERE FechaFin IS NULL;
GO

CREATE TABLE seg.AuditoriaOperacion
(
    AuditoriaId     bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_AuditoriaOperacion PRIMARY KEY,
    UsuarioId       int NULL,
    Modulo          nvarchar(80) NOT NULL,
    Operacion       nvarchar(80) NOT NULL,
    Entidad         nvarchar(80) NULL,
    EntidadId       nvarchar(50) NULL,
    Detalle         nvarchar(max) NULL,
    FechaHora       datetime2(0) NOT NULL CONSTRAINT DF_Auditoria_Fecha DEFAULT(SYSDATETIME()),
    Equipo          nvarchar(100) NULL,
    CONSTRAINT FK_Auditoria_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId)
);
GO

/* =========================================================
   6. CLIENTES Y PROVEEDORES
   ========================================================= */
CREATE TABLE mae.Cliente
(
    ClienteId           int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Cliente PRIMARY KEY,
    CodigoCliente       AS ('CLI' + RIGHT(REPLICATE('0',8) + CONVERT(varchar(8), ClienteId),8)) PERSISTED,
    TipoDocumento       char(1) NOT NULL,
    NumeroDocumento     varchar(13) NOT NULL,
    Nombres             nvarchar(60) NULL,
    Apellidos           nvarchar(60) NULL,
    RazonSocial         nvarchar(120) NULL,
    Telefono            varchar(10) NULL,
    CorreoElectronico   nvarchar(254) NULL,
    Direccion           nvarchar(100) NULL,
    LimiteCredito       decimal(12,2) NOT NULL CONSTRAINT DF_Cliente_Limite DEFAULT(0),
    Estado              char(1) NOT NULL CONSTRAINT DF_Cliente_Estado DEFAULT('A'),
    FechaRegistro       datetime2(0) NOT NULL CONSTRAINT DF_Cliente_Fecha DEFAULT(SYSDATETIME()),
    FechaActualizacion  datetime2(0) NULL,
    CONSTRAINT UQ_Cliente_Documento UNIQUE (NumeroDocumento),
    CONSTRAINT CK_Cliente_TipoDocumento CHECK (TipoDocumento IN ('C','R')),
    CONSTRAINT CK_Cliente_Documento CHECK
    (
        (TipoDocumento = 'C' AND dbo.fn_CedulaEcuadorValida(NumeroDocumento) = 1)
        OR
        (TipoDocumento = 'R' AND dbo.fn_RucEcuadorValido(NumeroDocumento) = 1)
    ),
    CONSTRAINT CK_Cliente_Nombre CHECK
    (
        (TipoDocumento = 'C' AND Nombres IS NOT NULL AND Apellidos IS NOT NULL)
        OR
        (TipoDocumento = 'R' AND (RazonSocial IS NOT NULL OR (Nombres IS NOT NULL AND Apellidos IS NOT NULL)))
    ),
    CONSTRAINT CK_Cliente_Telefono CHECK
    (
        Telefono IS NULL OR
        (LEN(Telefono) BETWEEN 7 AND 10 AND dbo.fn_SoloDigitos(Telefono) = 1)
    ),
    CONSTRAINT CK_Cliente_Correo CHECK
    (
        CorreoElectronico IS NULL OR CorreoElectronico LIKE N'%_@_%._%'
    ),
    CONSTRAINT CK_Cliente_Limite CHECK (LimiteCredito >= 0),
    CONSTRAINT CK_Cliente_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE mae.HistorialEstadoCliente
(
    HistorialId     bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_HistorialEstadoCliente PRIMARY KEY,
    ClienteId       int NOT NULL,
    EstadoAnterior  char(1) NOT NULL,
    EstadoNuevo     char(1) NOT NULL,
    Motivo          nvarchar(250) NULL,
    UsuarioId       int NULL,
    FechaHora       datetime2(0) NOT NULL CONSTRAINT DF_HistCliente_Fecha DEFAULT(SYSDATETIME()),
    CONSTRAINT FK_HistCliente_Cliente FOREIGN KEY (ClienteId) REFERENCES mae.Cliente(ClienteId),
    CONSTRAINT FK_HistCliente_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId)
);
GO

CREATE TABLE mae.Proveedor
(
    ProveedorId         int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Proveedor PRIMARY KEY,
    CodigoProveedor     AS ('PRV' + RIGHT(REPLICATE('0',8) + CONVERT(varchar(8), ProveedorId),8)) PERSISTED,
    Ruc                 varchar(13) NOT NULL,
    RazonSocial         nvarchar(100) NOT NULL,
    Telefono            varchar(10) NULL,
    CorreoElectronico   nvarchar(254) NULL,
    Direccion           nvarchar(100) NULL,
    CiudadId            int NOT NULL,
    CondicionesPago     nvarchar(200) NULL,
    Estado              char(1) NOT NULL CONSTRAINT DF_Proveedor_Estado DEFAULT('A'),
    FechaRegistro       datetime2(0) NOT NULL CONSTRAINT DF_Proveedor_Fecha DEFAULT(SYSDATETIME()),
    FechaActualizacion  datetime2(0) NULL,
    CONSTRAINT UQ_Proveedor_Ruc UNIQUE (Ruc),
    CONSTRAINT FK_Proveedor_Ciudad FOREIGN KEY (CiudadId) REFERENCES cat.Ciudad(CiudadId),
    CONSTRAINT CK_Proveedor_Ruc CHECK (dbo.fn_RucEcuadorValido(Ruc) = 1),
    CONSTRAINT CK_Proveedor_RazonSocial CHECK (LEN(LTRIM(RTRIM(RazonSocial))) BETWEEN 1 AND 100),
    CONSTRAINT CK_Proveedor_Telefono CHECK
    (
        Telefono IS NULL OR
        (LEN(Telefono) BETWEEN 7 AND 10 AND dbo.fn_SoloDigitos(Telefono) = 1)
    ),
    CONSTRAINT CK_Proveedor_Correo CHECK
    (
        CorreoElectronico IS NULL OR CorreoElectronico LIKE N'%_@_%._%'
    ),
    CONSTRAINT CK_Proveedor_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE mae.HistorialEstadoProveedor
(
    HistorialId     bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_HistorialEstadoProveedor PRIMARY KEY,
    ProveedorId     int NOT NULL,
    EstadoAnterior  char(1) NOT NULL,
    EstadoNuevo     char(1) NOT NULL,
    Motivo          nvarchar(250) NULL,
    UsuarioId       int NULL,
    FechaHora       datetime2(0) NOT NULL CONSTRAINT DF_HistProveedor_Fecha DEFAULT(SYSDATETIME()),
    CONSTRAINT FK_HistProveedor_Proveedor FOREIGN KEY (ProveedorId) REFERENCES mae.Proveedor(ProveedorId),
    CONSTRAINT FK_HistProveedor_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId)
);
GO

/* =========================================================
   7. INVENTARIO
   ========================================================= */
CREATE TABLE inv.Categoria
(
    CategoriaId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Categoria PRIMARY KEY,
    CodigoCategoria    AS ('CAT' + RIGHT(REPLICATE('0',6) + CONVERT(varchar(6), CategoriaId),6)) PERSISTED,
    Nombre             nvarchar(30) NOT NULL,
    Descripcion        nvarchar(100) NULL,
    Estado             char(1) NOT NULL CONSTRAINT DF_Categoria_Estado DEFAULT('A'),
    CONSTRAINT UQ_Categoria_Nombre UNIQUE (Nombre),
    CONSTRAINT CK_Categoria_Nombre CHECK (LEN(LTRIM(RTRIM(Nombre))) BETWEEN 1 AND 30),
    CONSTRAINT CK_Categoria_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE inv.Producto
(
    ProductoId          int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Producto PRIMARY KEY,
    CodigoProducto      varchar(13) NOT NULL,
    CodigoBarras        varchar(50) NULL,
    Nombre              nvarchar(30) NOT NULL,
    Descripcion         nvarchar(50) NULL,
    CategoriaId         int NOT NULL,
    PrecioCosto         decimal(12,2) NOT NULL,
    PrecioVenta         decimal(12,2) NOT NULL,
    FechaCaducidad      date NULL,
    Estado              char(1) NOT NULL CONSTRAINT DF_Producto_Estado DEFAULT('A'),
    FechaRegistro       datetime2(0) NOT NULL CONSTRAINT DF_Producto_Fecha DEFAULT(SYSDATETIME()),
    FechaActualizacion  datetime2(0) NULL,
    CONSTRAINT UQ_Producto_Codigo UNIQUE (CodigoProducto),
    CONSTRAINT FK_Producto_Categoria FOREIGN KEY (CategoriaId) REFERENCES inv.Categoria(CategoriaId),
    CONSTRAINT CK_Producto_Codigo CHECK
    (
        LEN(CodigoProducto) BETWEEN 1 AND 13
        AND CodigoProducto NOT LIKE '%[^A-Za-z0-9]%'
    ),
    CONSTRAINT CK_Producto_Nombre CHECK (LEN(LTRIM(RTRIM(Nombre))) BETWEEN 1 AND 30),
    CONSTRAINT CK_Producto_Precios CHECK (PrecioCosto > 0 AND PrecioVenta > 0),
    CONSTRAINT CK_Producto_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE UNIQUE INDEX UX_Producto_CodigoBarras
ON inv.Producto(CodigoBarras)
WHERE CodigoBarras IS NOT NULL;
GO

CREATE TABLE inv.InventarioProducto
(
    SucursalId      smallint NOT NULL,
    ProductoId      int NOT NULL,
    StockActual     int NOT NULL CONSTRAINT DF_Inventario_Stock DEFAULT(0),
    StockMinimo     int NOT NULL CONSTRAINT DF_Inventario_Minimo DEFAULT(0),
    UltimoMovimiento datetime2(0) NULL,
    VersionFila     rowversion NOT NULL,
    CONSTRAINT PK_InventarioProducto PRIMARY KEY (SucursalId, ProductoId),
    CONSTRAINT FK_Inventario_Sucursal FOREIGN KEY (SucursalId) REFERENCES cat.Sucursal(SucursalId),
    CONSTRAINT FK_Inventario_Producto FOREIGN KEY (ProductoId) REFERENCES inv.Producto(ProductoId),
    CONSTRAINT CK_Inventario_Stock CHECK (StockActual >= 0 AND StockMinimo >= 0)
);
GO

CREATE TABLE inv.MovimientoInventario
(
    MovimientoInventarioId bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_MovimientoInventario PRIMARY KEY,
    SucursalId              smallint NOT NULL,
    ProductoId              int NOT NULL,
    TipoMovimiento          char(1) NOT NULL,
    Cantidad                int NOT NULL,
    StockAnterior           int NOT NULL,
    StockPosterior          int NOT NULL,
    Origen                  varchar(30) NOT NULL,
    ReferenciaId            bigint NULL,
    UsuarioId               int NULL,
    FechaHora               datetime2(0) NOT NULL CONSTRAINT DF_MovInventario_Fecha DEFAULT(SYSDATETIME()),
    Observacion             nvarchar(250) NULL,
    CONSTRAINT FK_MovInventario_Sucursal FOREIGN KEY (SucursalId) REFERENCES cat.Sucursal(SucursalId),
    CONSTRAINT FK_MovInventario_Producto FOREIGN KEY (ProductoId) REFERENCES inv.Producto(ProductoId),
    CONSTRAINT FK_MovInventario_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_MovInventario_Tipo CHECK (TipoMovimiento IN ('E','S','A')),
    CONSTRAINT CK_MovInventario_Cantidad CHECK (Cantidad > 0),
    CONSTRAINT CK_MovInventario_Stock CHECK (StockAnterior >= 0 AND StockPosterior >= 0)
);
GO

/* =========================================================
   8. INGRESOS DE MERCADERÍA
   ========================================================= */
CREATE TABLE comp.IngresoMercaderia
(
    IngresoId              bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_IngresoMercaderia PRIMARY KEY,
    CodigoIngreso          AS ('ING' + RIGHT(REPLICATE('0',10) + CONVERT(varchar(10), IngresoId),10)) PERSISTED,
    SucursalId             smallint NOT NULL,
    ProveedorId            int NOT NULL,
    UsuarioId              int NOT NULL,
    NumeroFacturaProveedor nvarchar(50) NULL,
    FechaIngreso           datetime2(0) NOT NULL CONSTRAINT DF_Ingreso_Fecha DEFAULT(SYSDATETIME()),
    TotalCosto             decimal(14,2) NOT NULL CONSTRAINT DF_Ingreso_Total DEFAULT(0),
    Estado                 char(1) NOT NULL CONSTRAINT DF_Ingreso_Estado DEFAULT('C'),
    Observacion            nvarchar(250) NULL,
    CONSTRAINT FK_Ingreso_Sucursal FOREIGN KEY (SucursalId) REFERENCES cat.Sucursal(SucursalId),
    CONSTRAINT FK_Ingreso_Proveedor FOREIGN KEY (ProveedorId) REFERENCES mae.Proveedor(ProveedorId),
    CONSTRAINT FK_Ingreso_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_Ingreso_Total CHECK (TotalCosto >= 0),
    CONSTRAINT CK_Ingreso_Estado CHECK (Estado IN ('C','A'))
);
GO

CREATE TABLE comp.IngresoMercaderiaDetalle
(
    IngresoDetalleId   bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_IngresoMercaderiaDetalle PRIMARY KEY,
    IngresoId          bigint NOT NULL,
    ProductoId         int NOT NULL,
    Cantidad           int NOT NULL,
    PrecioCostoUnitario decimal(12,2) NOT NULL,
    NumeroLote         nvarchar(50) NULL,
    FechaCaducidad     date NULL,
    Subtotal AS (CONVERT(decimal(14,2), Cantidad * PrecioCostoUnitario)) PERSISTED,
    CONSTRAINT FK_IngresoDetalle_Ingreso FOREIGN KEY (IngresoId) REFERENCES comp.IngresoMercaderia(IngresoId),
    CONSTRAINT FK_IngresoDetalle_Producto FOREIGN KEY (ProductoId) REFERENCES inv.Producto(ProductoId),
    CONSTRAINT CK_IngresoDetalle_Cantidad CHECK (Cantidad > 0),
    CONSTRAINT CK_IngresoDetalle_Precio CHECK (PrecioCostoUnitario > 0)
);
GO

/* =========================================================
   9. CAJA
   ========================================================= */
CREATE TABLE caja.SesionCaja
(
    SesionCajaId       bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_SesionCaja PRIMARY KEY,
    SucursalId         smallint NOT NULL,
    CajeroId           int NOT NULL,
    FechaApertura      datetime2(0) NOT NULL CONSTRAINT DF_Caja_Apertura DEFAULT(SYSDATETIME()),
    MontoInicial       decimal(12,2) NOT NULL,
    FechaCierre        datetime2(0) NULL,
    EfectivoEsperado   decimal(12,2) NULL,
    EfectivoContado    decimal(12,2) NULL,
    Diferencia         decimal(12,2) NULL,
    ResultadoCierre    varchar(10) NULL,
    Estado             char(1) NOT NULL CONSTRAINT DF_Caja_Estado DEFAULT('A'),
    ObservacionCierre  nvarchar(250) NULL,
    CONSTRAINT FK_Caja_Sucursal FOREIGN KEY (SucursalId) REFERENCES cat.Sucursal(SucursalId),
    CONSTRAINT FK_Caja_Cajero FOREIGN KEY (CajeroId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_Caja_MontoInicial CHECK (MontoInicial >= 0),
    CONSTRAINT CK_Caja_Estado CHECK (Estado IN ('A','C')),
    CONSTRAINT CK_Caja_Resultado CHECK (ResultadoCierre IS NULL OR ResultadoCierre IN ('CUADRADA','SOBRANTE','FALTANTE')),
    CONSTRAINT CK_Caja_Fechas CHECK (FechaCierre IS NULL OR FechaCierre >= FechaApertura)
);
GO

CREATE UNIQUE INDEX UX_SesionCaja_Abierta_Cajero
ON caja.SesionCaja(CajeroId)
WHERE Estado = 'A';
GO

/* =========================================================
   10. VENTAS, COMPROBANTES Y PROMOCIONES
   ========================================================= */
CREATE SEQUENCE ven.SeqComprobante
    AS bigint
    START WITH 1
    INCREMENT BY 1
    CACHE 50;
GO

CREATE TABLE ven.Promocion
(
    PromocionId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Promocion PRIMARY KEY,
    Codigo             varchar(20) NOT NULL CONSTRAINT UQ_Promocion_Codigo UNIQUE,
    Nombre             nvarchar(100) NOT NULL,
    TipoDescuento      char(1) NOT NULL,
    ValorDescuento     decimal(12,2) NOT NULL,
    ProductoId         int NULL,
    CategoriaId        int NULL,
    CantidadMinima     int NULL,
    ValorMinimoCompra  decimal(12,2) NULL,
    FechaInicio        date NOT NULL,
    FechaFin           date NOT NULL,
    Estado             char(1) NOT NULL CONSTRAINT DF_Promocion_Estado DEFAULT('A'),
    CONSTRAINT FK_Promocion_Producto FOREIGN KEY (ProductoId) REFERENCES inv.Producto(ProductoId),
    CONSTRAINT FK_Promocion_Categoria FOREIGN KEY (CategoriaId) REFERENCES inv.Categoria(CategoriaId),
    CONSTRAINT CK_Promocion_Tipo CHECK (TipoDescuento IN ('P','F')),
    CONSTRAINT CK_Promocion_Valor CHECK
    (
        ValorDescuento >= 0
        AND (TipoDescuento = 'F' OR ValorDescuento <= 100)
    ),
    CONSTRAINT CK_Promocion_Condicion CHECK (NOT (ProductoId IS NOT NULL AND CategoriaId IS NOT NULL)),
    CONSTRAINT CK_Promocion_Cantidad CHECK (CantidadMinima IS NULL OR CantidadMinima > 0),
    CONSTRAINT CK_Promocion_Compra CHECK (ValorMinimoCompra IS NULL OR ValorMinimoCompra >= 0),
    CONSTRAINT CK_Promocion_Fechas CHECK (FechaFin >= FechaInicio),
    CONSTRAINT CK_Promocion_Estado CHECK (Estado IN ('A','I'))
);
GO

CREATE TABLE ven.Venta
(
    VentaId             bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_Venta PRIMARY KEY,
    CodigoVenta         AS ('VTA' + RIGHT(REPLICATE('0',10) + CONVERT(varchar(10), VentaId),10)) PERSISTED,
    SucursalId          smallint NOT NULL,
    SesionCajaId        bigint NOT NULL,
    CajeroId            int NOT NULL,
    ClienteId           int NULL,
    FechaHora           datetime2(0) NOT NULL CONSTRAINT DF_Venta_Fecha DEFAULT(SYSDATETIME()),
    Estado              char(1) NOT NULL CONSTRAINT DF_Venta_Estado DEFAULT('P'),
    TipoComprobante     char(1) NOT NULL CONSTRAINT DF_Venta_TipoComprobante DEFAULT('N'),
    Subtotal            decimal(14,2) NOT NULL CONSTRAINT DF_Venta_Subtotal DEFAULT(0),
    Descuento           decimal(14,2) NOT NULL CONSTRAINT DF_Venta_Descuento DEFAULT(0),
    PorcentajeIva       decimal(5,2) NOT NULL CONSTRAINT DF_Venta_IvaPct DEFAULT(0),
    Iva                 decimal(14,2) NOT NULL CONSTRAINT DF_Venta_Iva DEFAULT(0),
    Total               decimal(14,2) NOT NULL CONSTRAINT DF_Venta_Total DEFAULT(0),
    Observacion         nvarchar(250) NULL,
    CONSTRAINT FK_Venta_Sucursal FOREIGN KEY (SucursalId) REFERENCES cat.Sucursal(SucursalId),
    CONSTRAINT FK_Venta_SesionCaja FOREIGN KEY (SesionCajaId) REFERENCES caja.SesionCaja(SesionCajaId),
    CONSTRAINT FK_Venta_Cajero FOREIGN KEY (CajeroId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT FK_Venta_Cliente FOREIGN KEY (ClienteId) REFERENCES mae.Cliente(ClienteId),
    CONSTRAINT CK_Venta_Estado CHECK (Estado IN ('P','C','A')),
    CONSTRAINT CK_Venta_TipoComprobante CHECK (TipoComprobante IN ('N','F')),
    CONSTRAINT CK_Venta_Valores CHECK
    (
        Subtotal >= 0 AND Descuento >= 0 AND PorcentajeIva BETWEEN 0 AND 100
        AND Iva >= 0 AND Total >= 0 AND Descuento <= Subtotal
    )
);
GO

CREATE TABLE ven.VentaDetalle
(
    VentaDetalleId      bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_VentaDetalle PRIMARY KEY,
    VentaId             bigint NOT NULL,
    ProductoId          int NOT NULL,
    CodigoProducto      varchar(13) NOT NULL,
    DescripcionProducto nvarchar(100) NOT NULL,
    Cantidad            int NOT NULL,
    PrecioUnitario      decimal(12,2) NOT NULL,
    CostoUnitario       decimal(12,2) NOT NULL,
    DescuentoLinea      decimal(12,2) NOT NULL CONSTRAINT DF_VentaDetalle_Descuento DEFAULT(0),
    Subtotal AS (CONVERT(decimal(14,2), Cantidad * PrecioUnitario - DescuentoLinea)) PERSISTED,
    CONSTRAINT FK_VentaDetalle_Venta FOREIGN KEY (VentaId) REFERENCES ven.Venta(VentaId),
    CONSTRAINT FK_VentaDetalle_Producto FOREIGN KEY (ProductoId) REFERENCES inv.Producto(ProductoId),
    CONSTRAINT UQ_VentaDetalle UNIQUE (VentaId, ProductoId),
    CONSTRAINT CK_VentaDetalle_Cantidad CHECK (Cantidad > 0),
    CONSTRAINT CK_VentaDetalle_Precios CHECK (PrecioUnitario > 0 AND CostoUnitario > 0),
    CONSTRAINT CK_VentaDetalle_Descuento CHECK (DescuentoLinea >= 0 AND DescuentoLinea <= Cantidad * PrecioUnitario)
);
GO

CREATE TABLE ven.ComprobanteVenta
(
    ComprobanteId          bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_ComprobanteVenta PRIMARY KEY,
    VentaId                bigint NOT NULL,
    NumeroComprobante      varchar(30) NOT NULL,
    FechaEmision           datetime2(0) NOT NULL CONSTRAINT DF_Comprobante_Fecha DEFAULT(SYSDATETIME()),
    TipoComprobante        char(1) NOT NULL,
    TipoIdentificacion     char(1) NULL,
    NumeroIdentificacion   varchar(13) NULL,
    NombreCliente          nvarchar(150) NOT NULL,
    DireccionCliente       nvarchar(150) NULL,
    CorreoCliente          nvarchar(254) NULL,
    TelefonoCliente        varchar(10) NULL,
    EstadoSri              varchar(20) NULL,
    ClaveAccesoSri         varchar(49) NULL,
    CONSTRAINT UQ_Comprobante_Venta UNIQUE (VentaId),
    CONSTRAINT UQ_Comprobante_Numero UNIQUE (NumeroComprobante),
    CONSTRAINT FK_Comprobante_Venta FOREIGN KEY (VentaId) REFERENCES ven.Venta(VentaId),
    CONSTRAINT CK_Comprobante_Tipo CHECK (TipoComprobante IN ('N','F')),
    CONSTRAINT CK_Comprobante_Identificacion CHECK
    (
        (NombreCliente = N'Consumidor final' AND NumeroIdentificacion IS NULL)
        OR
        (NumeroIdentificacion IS NOT NULL AND TipoIdentificacion IN ('C','R'))
    )
);
GO

CREATE TABLE ven.VentaPago
(
    VentaPagoId       bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_VentaPago PRIMARY KEY,
    VentaId           bigint NOT NULL,
    MetodoPagoId      tinyint NOT NULL,
    Monto             decimal(14,2) NOT NULL,
    Referencia        nvarchar(100) NULL,
    CONSTRAINT FK_VentaPago_Venta FOREIGN KEY (VentaId) REFERENCES ven.Venta(VentaId),
    CONSTRAINT FK_VentaPago_Metodo FOREIGN KEY (MetodoPagoId) REFERENCES cat.MetodoPago(MetodoPagoId),
    CONSTRAINT CK_VentaPago_Monto CHECK (Monto > 0)
);
GO

CREATE TABLE ven.VentaPromocion
(
    VentaPromocionId  bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_VentaPromocion PRIMARY KEY,
    VentaId           bigint NOT NULL,
    PromocionId       int NOT NULL,
    DescuentoAplicado decimal(14,2) NOT NULL,
    CONSTRAINT FK_VentaPromocion_Venta FOREIGN KEY (VentaId) REFERENCES ven.Venta(VentaId),
    CONSTRAINT FK_VentaPromocion_Promocion FOREIGN KEY (PromocionId) REFERENCES ven.Promocion(PromocionId),
    CONSTRAINT UQ_VentaPromocion UNIQUE (VentaId, PromocionId),
    CONSTRAINT CK_VentaPromocion_Descuento CHECK (DescuentoAplicado >= 0)
);
GO

/* =========================================================
   11. CUENTAS POR COBRAR (FIADO)
   ========================================================= */
CREATE TABLE ven.CuentaPorCobrar
(
    CuentaPorCobrarId  bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_CuentaPorCobrar PRIMARY KEY,
    VentaId            bigint NOT NULL,
    ClienteId          int NOT NULL,
    FechaOrigen        datetime2(0) NOT NULL CONSTRAINT DF_CxC_Fecha DEFAULT(SYSDATETIME()),
    FechaVencimiento   date NULL,
    MontoOriginal      decimal(14,2) NOT NULL,
    SaldoPendiente     decimal(14,2) NOT NULL,
    Estado             char(1) NOT NULL CONSTRAINT DF_CxC_Estado DEFAULT('P'),
    CONSTRAINT UQ_CxC_Venta UNIQUE (VentaId),
    CONSTRAINT FK_CxC_Venta FOREIGN KEY (VentaId) REFERENCES ven.Venta(VentaId),
    CONSTRAINT FK_CxC_Cliente FOREIGN KEY (ClienteId) REFERENCES mae.Cliente(ClienteId),
    CONSTRAINT CK_CxC_Montos CHECK (MontoOriginal > 0 AND SaldoPendiente BETWEEN 0 AND MontoOriginal),
    CONSTRAINT CK_CxC_Estado CHECK (Estado IN ('P','M','C'))
);
GO

CREATE TABLE ven.AbonoCuenta
(
    AbonoId             bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_AbonoCuenta PRIMARY KEY,
    CuentaPorCobrarId   bigint NOT NULL,
    MetodoPagoId        tinyint NOT NULL,
    SesionCajaId        bigint NULL,
    UsuarioId           int NOT NULL,
    FechaHora           datetime2(0) NOT NULL CONSTRAINT DF_Abono_Fecha DEFAULT(SYSDATETIME()),
    Monto               decimal(14,2) NOT NULL,
    Observacion         nvarchar(200) NULL,
    CONSTRAINT FK_Abono_Cuenta FOREIGN KEY (CuentaPorCobrarId) REFERENCES ven.CuentaPorCobrar(CuentaPorCobrarId),
    CONSTRAINT FK_Abono_Metodo FOREIGN KEY (MetodoPagoId) REFERENCES cat.MetodoPago(MetodoPagoId),
    CONSTRAINT FK_Abono_Caja FOREIGN KEY (SesionCajaId) REFERENCES caja.SesionCaja(SesionCajaId),
    CONSTRAINT FK_Abono_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_Abono_Monto CHECK (Monto > 0)
);
GO

/* =========================================================
   12. MOVIMIENTOS DE CAJA
   ========================================================= */
CREATE TABLE caja.MovimientoCaja
(
    MovimientoCajaId   bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_MovimientoCaja PRIMARY KEY,
    SesionCajaId       bigint NOT NULL,
    TipoMovimiento     char(1) NOT NULL,
    Monto              decimal(12,2) NOT NULL,
    Concepto           nvarchar(150) NOT NULL,
    UsuarioId          int NOT NULL,
    FechaHora          datetime2(0) NOT NULL CONSTRAINT DF_MovCaja_Fecha DEFAULT(SYSDATETIME()),
    VentaId            bigint NULL,
    AbonoId            bigint NULL,
    CONSTRAINT FK_MovCaja_Sesion FOREIGN KEY (SesionCajaId) REFERENCES caja.SesionCaja(SesionCajaId),
    CONSTRAINT FK_MovCaja_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT FK_MovCaja_Venta FOREIGN KEY (VentaId) REFERENCES ven.Venta(VentaId),
    CONSTRAINT FK_MovCaja_Abono FOREIGN KEY (AbonoId) REFERENCES ven.AbonoCuenta(AbonoId),
    CONSTRAINT CK_MovCaja_Tipo CHECK (TipoMovimiento IN ('I','E')),
    CONSTRAINT CK_MovCaja_Monto CHECK (Monto > 0)
);
GO

/* =========================================================
   13. RESPALDOS, RESTAURACIONES Y EVENTOS
   ========================================================= */
CREATE TABLE adm.Respaldo
(
    RespaldoId       bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_Respaldo PRIMARY KEY,
    Tipo             char(1) NOT NULL,
    NombreArchivo    nvarchar(260) NOT NULL,
    RutaDestino      nvarchar(500) NULL,
    UsuarioId        int NULL,
    SesionCajaId     bigint NULL,
    FechaSolicitud   datetime2(0) NOT NULL CONSTRAINT DF_Respaldo_Solicitud DEFAULT(SYSDATETIME()),
    FechaEjecucion   datetime2(0) NULL,
    Estado           char(1) NOT NULL CONSTRAINT DF_Respaldo_Estado DEFAULT('P'),
    MensajeError     nvarchar(1000) NULL,
    CONSTRAINT FK_Respaldo_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT FK_Respaldo_Caja FOREIGN KEY (SesionCajaId) REFERENCES caja.SesionCaja(SesionCajaId),
    CONSTRAINT CK_Respaldo_Tipo CHECK (Tipo IN ('M','A')),
    CONSTRAINT CK_Respaldo_Estado CHECK (Estado IN ('P','E','F'))
);
GO

CREATE TABLE adm.Restauracion
(
    RestauracionId   bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_Restauracion PRIMARY KEY,
    RespaldoId       bigint NOT NULL,
    UsuarioId        int NOT NULL,
    FechaHora        datetime2(0) NOT NULL CONSTRAINT DF_Restauracion_Fecha DEFAULT(SYSDATETIME()),
    Confirmada       bit NOT NULL,
    Estado           char(1) NOT NULL,
    MensajeError     nvarchar(1000) NULL,
    CONSTRAINT FK_Restauracion_Respaldo FOREIGN KEY (RespaldoId) REFERENCES adm.Respaldo(RespaldoId),
    CONSTRAINT FK_Restauracion_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_Restauracion_Estado CHECK (Estado IN ('E','F'))
);
GO

CREATE TABLE adm.EventoSistema
(
    EventoId        bigint IDENTITY(1,1) NOT NULL CONSTRAINT PK_EventoSistema PRIMARY KEY,
    Componente      nvarchar(80) NOT NULL,
    Nivel           varchar(10) NOT NULL,
    Mensaje         nvarchar(1000) NOT NULL,
    DetalleTecnico  nvarchar(max) NULL,
    FechaHora       datetime2(0) NOT NULL CONSTRAINT DF_Evento_Fecha DEFAULT(SYSDATETIME()),
    UsuarioId       int NULL,
    CONSTRAINT FK_Evento_Usuario FOREIGN KEY (UsuarioId) REFERENCES seg.Usuario(UsuarioId),
    CONSTRAINT CK_Evento_Nivel CHECK (Nivel IN ('INFO','WARN','ERROR'))
);
GO

/* =========================================================
   14. TRIGGERS DE TRAZABILIDAD DE ESTADO
   ========================================================= */
CREATE OR ALTER TRIGGER mae.tr_Cliente_CambioEstado
ON mae.Cliente
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT mae.HistorialEstadoCliente(ClienteId, EstadoAnterior, EstadoNuevo, Motivo, UsuarioId)
    SELECT
        i.ClienteId,
        d.Estado,
        i.Estado,
        COALESCE(TRY_CONVERT(nvarchar(250), SESSION_CONTEXT(N'MotivoEstado')), N'Cambio registrado directamente en la entidad'),
        TRY_CONVERT(int, SESSION_CONTEXT(N'UsuarioId'))
    FROM inserted i
    INNER JOIN deleted d ON d.ClienteId = i.ClienteId
    WHERE i.Estado <> d.Estado;
END;
GO

CREATE OR ALTER TRIGGER mae.tr_Proveedor_CambioEstado
ON mae.Proveedor
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT mae.HistorialEstadoProveedor(ProveedorId, EstadoAnterior, EstadoNuevo, Motivo, UsuarioId)
    SELECT
        i.ProveedorId,
        d.Estado,
        i.Estado,
        COALESCE(TRY_CONVERT(nvarchar(250), SESSION_CONTEXT(N'MotivoEstado')), N'Cambio registrado directamente en la entidad'),
        TRY_CONVERT(int, SESSION_CONTEXT(N'UsuarioId'))
    FROM inserted i
    INNER JOIN deleted d ON d.ProveedorId = i.ProveedorId
    WHERE i.Estado <> d.Estado;
END;
GO

/* =========================================================
   15. ÍNDICES DE CONSULTA
   ========================================================= */
CREATE INDEX IX_Cliente_NombreEstado
ON mae.Cliente(Apellidos, Nombres, Estado)
INCLUDE (NumeroDocumento, TipoDocumento, Telefono);
GO

CREATE INDEX IX_Proveedor_RazonEstado
ON mae.Proveedor(RazonSocial, Estado)
INCLUDE (Ruc, Telefono, CiudadId);
GO

CREATE INDEX IX_Producto_NombreCategoriaEstado
ON inv.Producto(Nombre, CategoriaId, Estado)
INCLUDE (CodigoProducto, CodigoBarras, PrecioVenta, PrecioCosto);
GO

CREATE INDEX IX_MovInventario_ProductoFecha
ON inv.MovimientoInventario(ProductoId, FechaHora DESC)
INCLUDE (TipoMovimiento, Cantidad, StockAnterior, StockPosterior, Origen);
GO

CREATE INDEX IX_Ingreso_ProveedorFecha
ON comp.IngresoMercaderia(ProveedorId, FechaIngreso DESC)
INCLUDE (Estado, TotalCosto, NumeroFacturaProveedor);
GO

CREATE INDEX IX_Venta_FechaEstado
ON ven.Venta(FechaHora DESC, Estado)
INCLUDE (ClienteId, CajeroId, Total, TipoComprobante);
GO

CREATE INDEX IX_Venta_ClienteFecha
ON ven.Venta(ClienteId, FechaHora DESC)
INCLUDE (Estado, Total, TipoComprobante);
GO

CREATE INDEX IX_Venta_CajeroFecha
ON ven.Venta(CajeroId, FechaHora DESC)
INCLUDE (Estado, Total);
GO

CREATE INDEX IX_CxC_ClienteEstado
ON ven.CuentaPorCobrar(ClienteId, Estado)
INCLUDE (SaldoPendiente, FechaOrigen, FechaVencimiento);
GO

CREATE INDEX IX_Respaldo_Fecha
ON adm.Respaldo(FechaSolicitud DESC)
INCLUDE (Estado, Tipo, NombreArchivo, UsuarioId);
GO

/* =========================================================
   16. DATOS INICIALES
   ========================================================= */
IF NOT EXISTS (SELECT 1 FROM cat.Rol WHERE Codigo = 'ADMINISTRADOR')
    INSERT cat.Rol(Codigo, Nombre) VALUES ('ADMINISTRADOR', N'Administrador');
IF NOT EXISTS (SELECT 1 FROM cat.Rol WHERE Codigo = 'CAJERO')
    INSERT cat.Rol(Codigo, Nombre) VALUES ('CAJERO', N'Cajero');
GO

INSERT cat.Permiso(Codigo, Nombre, Modulo)
SELECT v.Codigo, v.Nombre, v.Modulo
FROM (VALUES
    ('CLIENTES_USAR', N'Gestionar clientes', N'Clientes'),
    ('PROVEEDORES_USAR', N'Gestionar proveedores', N'Proveedores'),
    ('INVENTARIO_USAR', N'Gestionar inventario', N'Inventario'),
    ('VENTAS_USAR', N'Registrar y consultar ventas', N'Ventas y Facturación'),
    ('CAJA_USAR', N'Gestionar caja', N'Ventas y Facturación'),
    ('USUARIOS_ADMIN', N'Administrar usuarios y parámetros', N'Gestión de Usuarios'),
    ('RESPALDOS_ADMIN', N'Gestionar respaldos y restauraciones', N'Administración del Sistema'),
    ('REPORTES_VER', N'Consultar reportes', N'Reportes')
) v(Codigo, Nombre, Modulo)
WHERE NOT EXISTS (SELECT 1 FROM cat.Permiso p WHERE p.Codigo = v.Codigo);
GO

DECLARE @Admin smallint = (SELECT RolId FROM cat.Rol WHERE Codigo='ADMINISTRADOR');
DECLARE @Cajero smallint = (SELECT RolId FROM cat.Rol WHERE Codigo='CAJERO');

INSERT cat.RolPermiso(RolId, PermisoId)
SELECT @Admin, p.PermisoId
FROM cat.Permiso p
WHERE NOT EXISTS
(
    SELECT 1 FROM cat.RolPermiso rp WHERE rp.RolId=@Admin AND rp.PermisoId=p.PermisoId
);

INSERT cat.RolPermiso(RolId, PermisoId)
SELECT @Cajero, p.PermisoId
FROM cat.Permiso p
WHERE p.Codigo IN ('CLIENTES_USAR','VENTAS_USAR','CAJA_USAR')
AND NOT EXISTS
(
    SELECT 1 FROM cat.RolPermiso rp WHERE rp.RolId=@Cajero AND rp.PermisoId=p.PermisoId
);
GO

INSERT cat.MetodoPago(Codigo, Nombre, AfectaCaja, GeneraCxC)
SELECT v.Codigo, v.Nombre, v.AfectaCaja, v.GeneraCxC
FROM (VALUES
    ('EFECTIVO', N'Efectivo', 1, 0),
    ('TRANSFERENCIA', N'Transferencia', 0, 0),
    ('CREDITO', N'Crédito / fiado', 0, 1)
) v(Codigo, Nombre, AfectaCaja, GeneraCxC)
WHERE NOT EXISTS (SELECT 1 FROM cat.MetodoPago m WHERE m.Codigo=v.Codigo);
GO

IF NOT EXISTS (SELECT 1 FROM cat.Sucursal WHERE Codigo='MATRIZ')
    INSERT cat.Sucursal(Codigo, Nombre, Direccion)
    VALUES ('MATRIZ', N'Víveres El Carrizal - Matriz', N'Tumbaco, barrio Tola Grande, calle El Carrizal');
GO

INSERT cat.Ciudad(Nombre, Provincia)
SELECT v.Nombre, v.Provincia
FROM (VALUES
    (N'Quito',N'Pichincha'),(N'Guayaquil',N'Guayas'),(N'Cuenca',N'Azuay'),
    (N'Ambato',N'Tungurahua'),(N'Riobamba',N'Chimborazo'),(N'Loja',N'Loja'),
    (N'Ibarra',N'Imbabura'),(N'Latacunga',N'Cotopaxi'),(N'Portoviejo',N'Manabí'),
    (N'Esmeraldas',N'Esmeraldas'),(N'Machala',N'El Oro'),(N'Babahoyo',N'Los Ríos'),
    (N'Guaranda',N'Bolívar'),(N'Azogues',N'Cañar'),(N'Tulcán',N'Carchi'),
    (N'Nueva Loja',N'Sucumbíos'),(N'Tena',N'Napo'),(N'Puyo',N'Pastaza'),
    (N'Macas',N'Morona Santiago'),(N'Zamora',N'Zamora Chinchipe'),
    (N'Puerto Francisco de Orellana',N'Orellana'),(N'Santo Domingo',N'Santo Domingo de los Tsáchilas'),
    (N'Santa Elena',N'Santa Elena'),(N'Puerto Baquerizo Moreno',N'Galápagos')
) v(Nombre, Provincia)
WHERE NOT EXISTS
(
    SELECT 1 FROM cat.Ciudad c WHERE c.Nombre=v.Nombre AND c.Provincia=v.Provincia
);
GO

/* La configuración inicial debe actualizarse con el RUC real del negocio antes de usar producción.
   No se inserta un RUC ficticio para no incumplir la validación de integridad. */
GO

/* =========================================================
   17. TIPOS DE TABLA PARA OPERACIONES TRANSACCIONALES
   ========================================================= */
IF TYPE_ID(N'comp.TipoDetalleIngreso') IS NULL
    EXEC(N'CREATE TYPE comp.TipoDetalleIngreso AS TABLE
    (
        ProductoId          int NOT NULL,
        Cantidad            int NOT NULL,
        PrecioCostoUnitario decimal(12,2) NOT NULL,
        NumeroLote          nvarchar(50) NULL,
        FechaCaducidad      date NULL,
        PRIMARY KEY (ProductoId)
    )');
GO

IF TYPE_ID(N'ven.TipoDetalleVenta') IS NULL
    EXEC(N'CREATE TYPE ven.TipoDetalleVenta AS TABLE
    (
        ProductoId int NOT NULL PRIMARY KEY,
        Cantidad   int NOT NULL
    )');
GO

/* =========================================================
   18. PROCEDIMIENTOS DE SESIONES Y CAJA
   ========================================================= */
CREATE OR ALTER PROCEDURE seg.sp_AbrirSesionUsuario
    @UsuarioId  int,
    @Equipo     nvarchar(100),
    @DireccionIp varchar(45) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF NOT EXISTS (SELECT 1 FROM seg.Usuario WHERE UsuarioId=@UsuarioId AND Estado='A')
        THROW 51000, 'La cuenta de usuario no existe o se encuentra inactiva.', 1;

    IF EXISTS (SELECT 1 FROM seg.SesionUsuario WHERE UsuarioId=@UsuarioId AND FechaFin IS NULL)
        THROW 51001, 'El usuario ya mantiene una sesión activa en otro equipo.', 1;

    DECLARE @SesionId uniqueidentifier = NEWID();
    INSERT seg.SesionUsuario(SesionId, UsuarioId, Equipo, DireccionIp)
    VALUES (@SesionId, @UsuarioId, @Equipo, @DireccionIp);

    SELECT @SesionId AS SesionId;
END;
GO

CREATE OR ALTER PROCEDURE seg.sp_CerrarSesionUsuario
    @SesionId uniqueidentifier
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE seg.SesionUsuario
    SET FechaFin = SYSDATETIME()
    WHERE SesionId=@SesionId AND FechaFin IS NULL;

    IF @@ROWCOUNT = 0
        THROW 51002, 'La sesión no existe o ya fue cerrada.', 1;
END;
GO

CREATE OR ALTER PROCEDURE caja.sp_AbrirCaja
    @SucursalId smallint,
    @CajeroId   int,
    @MontoInicial decimal(12,2)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @MontoInicial < 0
        THROW 51100, 'El monto inicial no puede ser negativo.', 1;

    IF NOT EXISTS
    (
        SELECT 1
        FROM seg.Usuario u
        INNER JOIN cat.Rol r ON r.RolId=u.RolId
        WHERE u.UsuarioId=@CajeroId AND u.Estado='A'
          AND r.Codigo IN ('ADMINISTRADOR','CAJERO')
    )
        THROW 51101, 'El usuario no existe, está inactivo o no tiene un rol autorizado.', 1;

    IF NOT EXISTS (SELECT 1 FROM cat.Sucursal WHERE SucursalId=@SucursalId AND Estado='A')
        THROW 51102, 'La sucursal no existe o está inactiva.', 1;

    IF EXISTS (SELECT 1 FROM caja.SesionCaja WHERE CajeroId=@CajeroId AND Estado='A')
        THROW 51103, 'El cajero ya posee una caja abierta.', 1;

    INSERT caja.SesionCaja(SucursalId, CajeroId, MontoInicial)
    VALUES (@SucursalId, @CajeroId, @MontoInicial);

    SELECT CONVERT(bigint, SCOPE_IDENTITY()) AS SesionCajaId;
END;
GO

CREATE OR ALTER PROCEDURE caja.sp_RegistrarMovimiento
    @SesionCajaId   bigint,
    @TipoMovimiento char(1),
    @Monto           decimal(12,2),
    @Concepto        nvarchar(150),
    @UsuarioId       int
AS
BEGIN
    SET NOCOUNT ON;

    IF @TipoMovimiento NOT IN ('I','E')
        THROW 51110, 'El tipo de movimiento debe ser I (ingreso) o E (egreso).', 1;
    IF @Monto <= 0
        THROW 51111, 'El monto debe ser mayor que cero.', 1;
    IF NOT EXISTS (SELECT 1 FROM caja.SesionCaja WHERE SesionCajaId=@SesionCajaId AND Estado='A')
        THROW 51112, 'La caja no existe o ya está cerrada.', 1;

    INSERT caja.MovimientoCaja(SesionCajaId, TipoMovimiento, Monto, Concepto, UsuarioId)
    VALUES (@SesionCajaId, @TipoMovimiento, @Monto, @Concepto, @UsuarioId);

    SELECT CONVERT(bigint, SCOPE_IDENTITY()) AS MovimientoCajaId;
END;
GO

/* =========================================================
   19. PROCEDIMIENTOS DE MAESTROS
   ========================================================= */
CREATE OR ALTER PROCEDURE mae.sp_CambiarEstadoCliente
    @ClienteId int,
    @EstadoNuevo char(1),
    @Motivo nvarchar(250),
    @UsuarioId int
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @EstadoNuevo NOT IN ('A','I')
        THROW 51200, 'El estado del cliente debe ser A o I.', 1;
    IF NOT EXISTS (SELECT 1 FROM mae.Cliente WHERE ClienteId=@ClienteId)
        THROW 51201, 'El cliente no existe.', 1;
    IF EXISTS (SELECT 1 FROM mae.Cliente WHERE ClienteId=@ClienteId AND Estado=@EstadoNuevo)
        RETURN;

    BEGIN TRY
        EXEC sys.sp_set_session_context @key=N'UsuarioId', @value=@UsuarioId;
        EXEC sys.sp_set_session_context @key=N'MotivoEstado', @value=@Motivo;

        UPDATE mae.Cliente
        SET Estado=@EstadoNuevo, FechaActualizacion=SYSDATETIME()
        WHERE ClienteId=@ClienteId;

        EXEC sys.sp_set_session_context @key=N'UsuarioId', @value=NULL;
        EXEC sys.sp_set_session_context @key=N'MotivoEstado', @value=NULL;
    END TRY
    BEGIN CATCH
        EXEC sys.sp_set_session_context @key=N'UsuarioId', @value=NULL;
        EXEC sys.sp_set_session_context @key=N'MotivoEstado', @value=NULL;
        THROW;
    END CATCH;
END;
GO

CREATE OR ALTER PROCEDURE mae.sp_CambiarEstadoProveedor
    @ProveedorId int,
    @EstadoNuevo char(1),
    @Motivo nvarchar(250),
    @UsuarioId int
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @EstadoNuevo NOT IN ('A','I')
        THROW 51210, 'El estado del proveedor debe ser A o I.', 1;
    IF NOT EXISTS (SELECT 1 FROM mae.Proveedor WHERE ProveedorId=@ProveedorId)
        THROW 51211, 'El proveedor no existe.', 1;
    IF EXISTS (SELECT 1 FROM mae.Proveedor WHERE ProveedorId=@ProveedorId AND Estado=@EstadoNuevo)
        RETURN;

    BEGIN TRY
        EXEC sys.sp_set_session_context @key=N'UsuarioId', @value=@UsuarioId;
        EXEC sys.sp_set_session_context @key=N'MotivoEstado', @value=@Motivo;

        UPDATE mae.Proveedor
        SET Estado=@EstadoNuevo, FechaActualizacion=SYSDATETIME()
        WHERE ProveedorId=@ProveedorId;

        EXEC sys.sp_set_session_context @key=N'UsuarioId', @value=NULL;
        EXEC sys.sp_set_session_context @key=N'MotivoEstado', @value=NULL;
    END TRY
    BEGIN CATCH
        EXEC sys.sp_set_session_context @key=N'UsuarioId', @value=NULL;
        EXEC sys.sp_set_session_context @key=N'MotivoEstado', @value=NULL;
        THROW;
    END CATCH;
END;
GO

/* =========================================================
   19A. CONFIGURACIÓN Y REGISTRO DE PRODUCTOS
   ========================================================= */
CREATE OR ALTER PROCEDURE cfg.sp_GuardarConfiguracionNegocio
    @Ruc varchar(13),
    @NombreComercial nvarchar(120),
    @Telefono varchar(10) = NULL,
    @Direccion nvarchar(150) = NULL,
    @PorcentajeIva decimal(5,2),
    @MensajeComprobante nvarchar(250) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF dbo.fn_RucEcuadorValido(@Ruc)=0
        THROW 51220, 'El RUC del minimarket no es válido.', 1;
    IF @PorcentajeIva NOT BETWEEN 0 AND 100
        THROW 51221, 'El porcentaje de IVA debe estar entre 0 y 100.', 1;

    IF EXISTS (SELECT 1 FROM cfg.ConfiguracionNegocio WHERE ConfiguracionId=1)
        UPDATE cfg.ConfiguracionNegocio
        SET Ruc=@Ruc,
            NombreComercial=@NombreComercial,
            Telefono=@Telefono,
            Direccion=@Direccion,
            PorcentajeIva=@PorcentajeIva,
            MensajeComprobante=@MensajeComprobante,
            FechaActualizacion=SYSDATETIME()
        WHERE ConfiguracionId=1;
    ELSE
        INSERT cfg.ConfiguracionNegocio
        (
            ConfiguracionId, Ruc, NombreComercial, Telefono,
            Direccion, PorcentajeIva, MensajeComprobante
        )
        VALUES
        (
            1, @Ruc, @NombreComercial, @Telefono,
            @Direccion, @PorcentajeIva, @MensajeComprobante
        );
END;
GO

CREATE OR ALTER PROCEDURE inv.sp_RegistrarProducto
    @SucursalId      smallint,
    @CodigoProducto  varchar(13),
    @CodigoBarras    varchar(50) = NULL,
    @Nombre          nvarchar(30),
    @Descripcion     nvarchar(50) = NULL,
    @CategoriaId     int,
    @PrecioCosto     decimal(12,2),
    @PrecioVenta     decimal(12,2),
    @StockInicial    int,
    @StockMinimo     int,
    @FechaCaducidad  date = NULL,
    @UsuarioId       int
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @StockInicial <= 0
        THROW 51230, 'El stock inicial debe ser un entero mayor que cero.', 1;
    IF @StockMinimo < 0
        THROW 51231, 'El stock mínimo no puede ser negativo.', 1;
    IF @PrecioCosto <= 0 OR @PrecioVenta <= 0
        THROW 51232, 'Los precios de costo y venta deben ser mayores que cero.', 1;
    IF NOT EXISTS (SELECT 1 FROM inv.Categoria WHERE CategoriaId=@CategoriaId AND Estado='A')
        THROW 51233, 'La categoría no existe o está inactiva.', 1;
    IF NOT EXISTS (SELECT 1 FROM cat.Sucursal WHERE SucursalId=@SucursalId AND Estado='A')
        THROW 51234, 'La sucursal no existe o está inactiva.', 1;
    IF NOT EXISTS (SELECT 1 FROM seg.Usuario WHERE UsuarioId=@UsuarioId AND Estado='A')
        THROW 51235, 'El usuario no existe o está inactivo.', 1;

    BEGIN TRY
        BEGIN TRAN;

        INSERT inv.Producto
        (
            CodigoProducto, CodigoBarras, Nombre, Descripcion, CategoriaId,
            PrecioCosto, PrecioVenta, FechaCaducidad, Estado
        )
        VALUES
        (
            @CodigoProducto, NULLIF(LTRIM(RTRIM(@CodigoBarras)),''), @Nombre, @Descripcion, @CategoriaId,
            @PrecioCosto, @PrecioVenta, @FechaCaducidad, 'A'
        );

        DECLARE @ProductoId int=CONVERT(int,SCOPE_IDENTITY());

        INSERT inv.InventarioProducto
        (
            SucursalId, ProductoId, StockActual, StockMinimo, UltimoMovimiento
        )
        VALUES
        (
            @SucursalId, @ProductoId, @StockInicial, @StockMinimo, SYSDATETIME()
        );

        INSERT inv.MovimientoInventario
        (
            SucursalId, ProductoId, TipoMovimiento, Cantidad,
            StockAnterior, StockPosterior, Origen, UsuarioId, Observacion
        )
        VALUES
        (
            @SucursalId, @ProductoId, 'A', @StockInicial,
            0, @StockInicial, 'STOCK_INICIAL', @UsuarioId, N'Registro inicial del producto'
        );

        COMMIT;
        SELECT @ProductoId AS ProductoId;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO

/* =========================================================
   20. REGISTRO DE INGRESO DE MERCADERÍA
   ========================================================= */
CREATE OR ALTER PROCEDURE comp.sp_RegistrarIngresoMercaderia
    @SucursalId             smallint,
    @ProveedorId            int,
    @UsuarioId              int,
    @NumeroFacturaProveedor nvarchar(50) = NULL,
    @Observacion            nvarchar(250) = NULL,
    @Detalle                comp.TipoDetalleIngreso READONLY
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF NOT EXISTS (SELECT 1 FROM @Detalle)
        THROW 51300, 'El ingreso debe contener al menos un producto.', 1;

    IF EXISTS (SELECT 1 FROM @Detalle WHERE Cantidad <= 0 OR PrecioCostoUnitario <= 0)
        THROW 51301, 'Las cantidades y precios de costo deben ser mayores que cero.', 1;

    IF NOT EXISTS (SELECT 1 FROM mae.Proveedor WHERE ProveedorId=@ProveedorId AND Estado='A')
        THROW 51302, 'El proveedor no existe o se encuentra inactivo.', 1;

    IF NOT EXISTS (SELECT 1 FROM seg.Usuario WHERE UsuarioId=@UsuarioId AND Estado='A')
        THROW 51303, 'El usuario no existe o se encuentra inactivo.', 1;

    IF EXISTS
    (
        SELECT 1
        FROM @Detalle d
        LEFT JOIN inv.Producto p ON p.ProductoId=d.ProductoId
        WHERE p.ProductoId IS NULL OR p.Estado <> 'A'
    )
        THROW 51304, 'El detalle contiene productos inexistentes o inactivos.', 1;

    DECLARE @Total decimal(14,2) =
    (
        SELECT SUM(CONVERT(decimal(14,2), Cantidad * PrecioCostoUnitario)) FROM @Detalle
    );
    DECLARE @IngresoId bigint;

    BEGIN TRY
        BEGIN TRAN;

        INSERT comp.IngresoMercaderia
        (
            SucursalId, ProveedorId, UsuarioId, NumeroFacturaProveedor,
            TotalCosto, Estado, Observacion
        )
        VALUES
        (
            @SucursalId, @ProveedorId, @UsuarioId, @NumeroFacturaProveedor,
            @Total, 'C', @Observacion
        );

        SET @IngresoId = CONVERT(bigint, SCOPE_IDENTITY());

        INSERT comp.IngresoMercaderiaDetalle
        (
            IngresoId, ProductoId, Cantidad, PrecioCostoUnitario, NumeroLote, FechaCaducidad
        )
        SELECT @IngresoId, ProductoId, Cantidad, PrecioCostoUnitario, NumeroLote, FechaCaducidad
        FROM @Detalle;

        /* Crea inventario si el producto todavía no tiene registro en la sucursal. */
        INSERT inv.InventarioProducto(SucursalId, ProductoId, StockActual, StockMinimo, UltimoMovimiento)
        SELECT @SucursalId, d.ProductoId, 0, 0, NULL
        FROM @Detalle d
        WHERE NOT EXISTS
        (
            SELECT 1 FROM inv.InventarioProducto i WITH (UPDLOCK, HOLDLOCK)
            WHERE i.SucursalId=@SucursalId AND i.ProductoId=d.ProductoId
        );

        INSERT inv.MovimientoInventario
        (
            SucursalId, ProductoId, TipoMovimiento, Cantidad,
            StockAnterior, StockPosterior, Origen, ReferenciaId, UsuarioId, Observacion
        )
        SELECT
            i.SucursalId, i.ProductoId, 'E', d.Cantidad,
            i.StockActual, i.StockActual + d.Cantidad,
            'INGRESO_MERCADERIA', @IngresoId, @UsuarioId,
            N'Ingreso confirmado de mercadería'
        FROM inv.InventarioProducto i WITH (UPDLOCK, HOLDLOCK)
        INNER JOIN @Detalle d ON d.ProductoId=i.ProductoId
        WHERE i.SucursalId=@SucursalId;

        UPDATE i
        SET i.StockActual = i.StockActual + d.Cantidad,
            i.UltimoMovimiento = SYSDATETIME()
        FROM inv.InventarioProducto i
        INNER JOIN @Detalle d ON d.ProductoId=i.ProductoId
        WHERE i.SucursalId=@SucursalId;

        UPDATE p
        SET p.PrecioCosto=d.PrecioCostoUnitario,
            p.FechaCaducidad=COALESCE(d.FechaCaducidad,p.FechaCaducidad),
            p.FechaActualizacion=SYSDATETIME()
        FROM inv.Producto p
        INNER JOIN @Detalle d ON d.ProductoId=p.ProductoId;

        COMMIT;

        SELECT @IngresoId AS IngresoId, @Total AS TotalCosto;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO

/* =========================================================
   21. CONFIRMACIÓN DE VENTA
   ========================================================= */
CREATE OR ALTER PROCEDURE ven.sp_ConfirmarVenta
    @SucursalId          smallint,
    @SesionCajaId        bigint,
    @CajeroId            int,
    @ClienteId           int = NULL,
    @TipoComprobante     char(1) = 'N',
    @MetodoPagoCodigo    varchar(20),
    @TipoDescuento       char(1) = NULL,
    @ValorDescuento      decimal(12,2) = 0,
    @PromocionId         int = NULL,
    @Detalle             ven.TipoDetalleVenta READONLY
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF NOT EXISTS (SELECT 1 FROM @Detalle)
        THROW 51400, 'La venta debe contener al menos un producto.', 1;
    IF EXISTS (SELECT 1 FROM @Detalle WHERE Cantidad <= 0)
        THROW 51401, 'La cantidad de cada producto debe ser un entero positivo.', 1;
    IF @TipoComprobante NOT IN ('N','F')
        THROW 51402, 'El tipo de comprobante debe ser N (nota interna) o F (factura).', 1;
    IF @TipoDescuento IS NOT NULL AND @TipoDescuento NOT IN ('P','F')
        THROW 51403, 'El tipo de descuento debe ser P (porcentaje) o F (valor fijo).', 1;

    DECLARE @MetodoPagoId tinyint;
    DECLARE @AfectaCaja bit;
    DECLARE @GeneraCxC bit;
    SELECT @MetodoPagoId=MetodoPagoId, @AfectaCaja=AfectaCaja, @GeneraCxC=GeneraCxC
    FROM cat.MetodoPago
    WHERE Codigo=@MetodoPagoCodigo AND Estado='A';
    IF @MetodoPagoId IS NULL
        THROW 51404, 'El método de pago no existe o se encuentra inactivo.', 1;

    IF NOT EXISTS
    (
        SELECT 1 FROM caja.SesionCaja
        WHERE SesionCajaId=@SesionCajaId AND SucursalId=@SucursalId
          AND CajeroId=@CajeroId AND Estado='A'
    )
        THROW 51405, 'No existe una caja abierta asociada al cajero y sucursal indicados.', 1;

    IF @ClienteId IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM mae.Cliente WHERE ClienteId=@ClienteId AND Estado='A')
        THROW 51406, 'El cliente no existe o se encuentra inactivo.', 1;

    IF (@TipoComprobante='F' OR @GeneraCxC=1) AND @ClienteId IS NULL
        THROW 51407, 'La factura o venta a crédito requiere un cliente activo.', 1;

    DECLARE @IvaPct decimal(5,2);
    SELECT @IvaPct=PorcentajeIva FROM cfg.ConfiguracionNegocio WHERE ConfiguracionId=1;
    IF @IvaPct IS NULL
        THROW 51408, 'Debe registrar la configuración del negocio y el porcentaje de IVA.', 1;

    CREATE TABLE #Calculo
    (
        ProductoId int NOT NULL PRIMARY KEY,
        CodigoProducto varchar(13) NOT NULL,
        Nombre nvarchar(30) NOT NULL,
        CategoriaId int NOT NULL,
        Cantidad int NOT NULL,
        PrecioVenta decimal(12,2) NOT NULL,
        PrecioCosto decimal(12,2) NOT NULL,
        StockActual int NOT NULL,
        Importe decimal(14,2) NOT NULL
    );

    BEGIN TRY
        BEGIN TRAN;

        INSERT #Calculo
        (
            ProductoId, CodigoProducto, Nombre, CategoriaId, Cantidad,
            PrecioVenta, PrecioCosto, StockActual, Importe
        )
        SELECT
            p.ProductoId, p.CodigoProducto, p.Nombre, p.CategoriaId, d.Cantidad,
            p.PrecioVenta, p.PrecioCosto, i.StockActual,
            CONVERT(decimal(14,2), d.Cantidad * p.PrecioVenta)
        FROM @Detalle d
        INNER JOIN inv.Producto p ON p.ProductoId=d.ProductoId AND p.Estado='A'
        INNER JOIN inv.InventarioProducto i WITH (UPDLOCK, HOLDLOCK)
            ON i.ProductoId=p.ProductoId AND i.SucursalId=@SucursalId;

        IF (SELECT COUNT(*) FROM #Calculo) <> (SELECT COUNT(*) FROM @Detalle)
            THROW 51409, 'Uno o más productos no existen, están inactivos o no tienen inventario en la sucursal.', 1;

        IF EXISTS (SELECT 1 FROM #Calculo WHERE Cantidad > StockActual)
            THROW 51410, 'La cantidad solicitada supera el stock disponible de uno o más productos.', 1;

        DECLARE @Subtotal decimal(14,2) = (SELECT SUM(Importe) FROM #Calculo);
        DECLARE @Descuento decimal(14,2) = 0;
        DECLARE @BasePromocion decimal(14,2) = @Subtotal;

        IF @PromocionId IS NOT NULL
        BEGIN
            DECLARE @PromoTipo char(1), @PromoValor decimal(12,2), @PromoProducto int,
                    @PromoCategoria int, @CantidadMinima int, @ValorMinimo decimal(12,2);

            SELECT
                @PromoTipo=TipoDescuento, @PromoValor=ValorDescuento,
                @PromoProducto=ProductoId, @PromoCategoria=CategoriaId,
                @CantidadMinima=CantidadMinima, @ValorMinimo=ValorMinimoCompra
            FROM ven.Promocion
            WHERE PromocionId=@PromocionId AND Estado='A'
              AND CONVERT(date,SYSDATETIME()) BETWEEN FechaInicio AND FechaFin;

            IF @PromoTipo IS NULL
                THROW 51411, 'La promoción no existe, está inactiva o está fuera de vigencia.', 1;

            IF @ValorMinimo IS NOT NULL AND @Subtotal < @ValorMinimo
                THROW 51412, 'La venta no cumple el valor mínimo de compra de la promoción.', 1;

            IF @PromoProducto IS NOT NULL
            BEGIN
                IF NOT EXISTS
                (
                    SELECT 1 FROM #Calculo
                    WHERE ProductoId=@PromoProducto
                      AND (@CantidadMinima IS NULL OR Cantidad>=@CantidadMinima)
                )
                    THROW 51413, 'La venta no cumple la condición de producto o cantidad mínima de la promoción.', 1;
                SELECT @BasePromocion=Importe FROM #Calculo WHERE ProductoId=@PromoProducto;
            END
            ELSE IF @PromoCategoria IS NOT NULL
            BEGIN
                IF NOT EXISTS
                (
                    SELECT 1 FROM #Calculo
                    WHERE CategoriaId=@PromoCategoria
                    GROUP BY CategoriaId
                    HAVING @CantidadMinima IS NULL OR SUM(Cantidad)>=@CantidadMinima
                )
                    THROW 51414, 'La venta no cumple la condición de categoría o cantidad mínima de la promoción.', 1;
                SELECT @BasePromocion=SUM(Importe) FROM #Calculo WHERE CategoriaId=@PromoCategoria;
            END

            SET @TipoDescuento=@PromoTipo;
            SET @ValorDescuento=@PromoValor;
        END

        IF @TipoDescuento='P'
        BEGIN
            IF @ValorDescuento < 0 OR @ValorDescuento > 100
                THROW 51415, 'El descuento porcentual debe estar entre 0 y 100.', 1;
            SET @Descuento=ROUND(@BasePromocion * @ValorDescuento / 100.0, 2);
        END
        ELSE IF @TipoDescuento='F'
        BEGIN
            IF @ValorDescuento < 0 OR @ValorDescuento > @BasePromocion
                THROW 51416, 'El descuento fijo debe estar entre 0 y la base aplicable.', 1;
            SET @Descuento=@ValorDescuento;
        END
        ELSE IF @ValorDescuento <> 0
            THROW 51417, 'Debe indicar el tipo de descuento.', 1;

        DECLARE @BaseIva decimal(14,2) = @Subtotal - @Descuento;
        DECLARE @Iva decimal(14,2) = ROUND(@BaseIva * @IvaPct / 100.0, 2);
        DECLARE @Total decimal(14,2) = @BaseIva + @Iva;

        IF @GeneraCxC=1
        BEGIN
            DECLARE @Limite decimal(12,2);
            DECLARE @DeudaActual decimal(14,2);
            SELECT @Limite=LimiteCredito FROM mae.Cliente WITH (UPDLOCK, HOLDLOCK) WHERE ClienteId=@ClienteId;
            SELECT @DeudaActual=COALESCE(SUM(SaldoPendiente),0)
            FROM ven.CuentaPorCobrar WITH (UPDLOCK, HOLDLOCK)
            WHERE ClienteId=@ClienteId AND Estado IN ('P','M');

            IF @DeudaActual + @Total > @Limite
                THROW 51418, 'La venta supera el límite de crédito disponible del cliente.', 1;
        END

        INSERT ven.Venta
        (
            SucursalId, SesionCajaId, CajeroId, ClienteId, Estado, TipoComprobante,
            Subtotal, Descuento, PorcentajeIva, Iva, Total
        )
        VALUES
        (
            @SucursalId, @SesionCajaId, @CajeroId, @ClienteId, 'P', @TipoComprobante,
            @Subtotal, @Descuento, @IvaPct, @Iva, @Total
        );

        DECLARE @VentaId bigint=CONVERT(bigint,SCOPE_IDENTITY());

        INSERT ven.VentaDetalle
        (
            VentaId, ProductoId, CodigoProducto, DescripcionProducto,
            Cantidad, PrecioUnitario, CostoUnitario, DescuentoLinea
        )
        SELECT
            @VentaId, ProductoId, CodigoProducto, Nombre,
            Cantidad, PrecioVenta, PrecioCosto, 0
        FROM #Calculo;

        INSERT ven.VentaPago(VentaId, MetodoPagoId, Monto)
        VALUES (@VentaId, @MetodoPagoId, @Total);

        IF @PromocionId IS NOT NULL
            INSERT ven.VentaPromocion(VentaId, PromocionId, DescuentoAplicado)
            VALUES (@VentaId, @PromocionId, @Descuento);

        INSERT inv.MovimientoInventario
        (
            SucursalId, ProductoId, TipoMovimiento, Cantidad,
            StockAnterior, StockPosterior, Origen, ReferenciaId, UsuarioId, Observacion
        )
        SELECT
            @SucursalId, ProductoId, 'S', Cantidad,
            StockActual, StockActual-Cantidad,
            'VENTA', @VentaId, @CajeroId, N'Venta confirmada'
        FROM #Calculo;

        UPDATE i
        SET i.StockActual=i.StockActual-c.Cantidad,
            i.UltimoMovimiento=SYSDATETIME()
        FROM inv.InventarioProducto i
        INNER JOIN #Calculo c ON c.ProductoId=i.ProductoId
        WHERE i.SucursalId=@SucursalId;

        DECLARE @Secuencia bigint;
        SELECT @Secuencia = NEXT VALUE FOR ven.SeqComprobante;
        DECLARE @NumeroComprobante varchar(30) =
            'INT-' + CONVERT(char(8), SYSDATETIME(), 112) + '-' +
            RIGHT(REPLICATE('0',8) + CONVERT(varchar(20),@Secuencia),8);

        DECLARE @TipoIdentificacion char(1)=NULL;
        DECLARE @NumeroIdentificacion varchar(13)=NULL;
        DECLARE @NombreCliente nvarchar(150)=N'Consumidor final';
        DECLARE @DireccionCliente nvarchar(150)=NULL;
        DECLARE @CorreoCliente nvarchar(254)=NULL;
        DECLARE @TelefonoCliente varchar(10)=NULL;

        IF @ClienteId IS NOT NULL
        BEGIN
            SELECT
                @TipoIdentificacion=TipoDocumento,
                @NumeroIdentificacion=NumeroDocumento,
                @NombreCliente=CASE
                    WHEN TipoDocumento='R' AND RazonSocial IS NOT NULL THEN RazonSocial
                    ELSE LTRIM(RTRIM(COALESCE(Nombres,N'') + N' ' + COALESCE(Apellidos,N'')))
                END,
                @DireccionCliente=Direccion,
                @CorreoCliente=CorreoElectronico,
                @TelefonoCliente=Telefono
            FROM mae.Cliente
            WHERE ClienteId=@ClienteId;
        END

        INSERT ven.ComprobanteVenta
        (
            VentaId, NumeroComprobante, TipoComprobante, TipoIdentificacion,
            NumeroIdentificacion, NombreCliente, DireccionCliente,
            CorreoCliente, TelefonoCliente
        )
        VALUES
        (
            @VentaId, @NumeroComprobante, @TipoComprobante, @TipoIdentificacion,
            @NumeroIdentificacion, @NombreCliente, @DireccionCliente,
            @CorreoCliente, @TelefonoCliente
        );

        IF @GeneraCxC=1
        BEGIN
            INSERT ven.CuentaPorCobrar
            (
                VentaId, ClienteId, MontoOriginal, SaldoPendiente, Estado
            )
            VALUES (@VentaId, @ClienteId, @Total, @Total, 'P');
        END

        UPDATE ven.Venta SET Estado='C' WHERE VentaId=@VentaId;

        COMMIT;

        SELECT
            @VentaId AS VentaId,
            @NumeroComprobante AS NumeroComprobante,
            @Subtotal AS Subtotal,
            @Descuento AS Descuento,
            @Iva AS Iva,
            @Total AS Total;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO

/* =========================================================
   22. ABONOS Y CIERRE DE CAJA
   ========================================================= */
CREATE OR ALTER PROCEDURE ven.sp_RegistrarAbonoCuenta
    @CuentaPorCobrarId bigint,
    @MetodoPagoCodigo varchar(20),
    @SesionCajaId bigint = NULL,
    @UsuarioId int,
    @Monto decimal(14,2),
    @Observacion nvarchar(200) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @Monto <= 0 THROW 51500, 'El monto del abono debe ser mayor que cero.', 1;

    DECLARE @MetodoPagoId tinyint, @AfectaCaja bit;
    SELECT @MetodoPagoId=MetodoPagoId, @AfectaCaja=AfectaCaja
    FROM cat.MetodoPago
    WHERE Codigo=@MetodoPagoCodigo AND Estado='A' AND GeneraCxC=0;
    IF @MetodoPagoId IS NULL THROW 51501, 'El método de pago no es válido para registrar un abono.', 1;

    BEGIN TRY
        BEGIN TRAN;

        DECLARE @Saldo decimal(14,2);
        SELECT @Saldo=SaldoPendiente
        FROM ven.CuentaPorCobrar WITH (UPDLOCK,HOLDLOCK)
        WHERE CuentaPorCobrarId=@CuentaPorCobrarId AND Estado IN ('P','M');

        IF @Saldo IS NULL THROW 51502, 'La cuenta no existe o ya se encuentra cancelada.', 1;
        IF @Monto > @Saldo THROW 51503, 'El abono no puede superar el saldo pendiente.', 1;

        IF @AfectaCaja=1
        BEGIN
            IF @SesionCajaId IS NULL OR NOT EXISTS
            (
                SELECT 1 FROM caja.SesionCaja WHERE SesionCajaId=@SesionCajaId AND Estado='A'
            )
                THROW 51504, 'Los abonos en efectivo requieren una caja abierta.', 1;
        END

        INSERT ven.AbonoCuenta
        (
            CuentaPorCobrarId, MetodoPagoId, SesionCajaId, UsuarioId, Monto, Observacion
        )
        VALUES
        (
            @CuentaPorCobrarId, @MetodoPagoId, @SesionCajaId, @UsuarioId, @Monto, @Observacion
        );

        DECLARE @AbonoId bigint=CONVERT(bigint,SCOPE_IDENTITY());
        DECLARE @NuevoSaldo decimal(14,2)=@Saldo-@Monto;

        UPDATE ven.CuentaPorCobrar
        SET SaldoPendiente=@NuevoSaldo,
            Estado=CASE WHEN @NuevoSaldo=0 THEN 'C' ELSE 'P' END
        WHERE CuentaPorCobrarId=@CuentaPorCobrarId;

        IF @AfectaCaja=1
            INSERT caja.MovimientoCaja
            (
                SesionCajaId, TipoMovimiento, Monto, Concepto, UsuarioId, AbonoId
            )
            VALUES
            (
                @SesionCajaId, 'I', @Monto, N'Abono de cuenta por cobrar', @UsuarioId, @AbonoId
            );

        COMMIT;

        SELECT @AbonoId AS AbonoId, @NuevoSaldo AS SaldoPendiente;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO

CREATE OR ALTER PROCEDURE adm.sp_SolicitarRespaldo
    @Tipo char(1),
    @UsuarioId int = NULL,
    @SesionCajaId bigint = NULL,
    @RutaDestino nvarchar(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF @Tipo NOT IN ('M','A')
        THROW 51600, 'El tipo de respaldo debe ser M (manual) o A (automático).', 1;

    DECLARE @Nombre nvarchar(260)=
        N'respaldo_' + CONVERT(char(8),SYSDATETIME(),112) + N'_' +
        REPLACE(CONVERT(char(8),SYSDATETIME(),108),':','') + N'.bak';

    INSERT adm.Respaldo(Tipo, NombreArchivo, RutaDestino, UsuarioId, SesionCajaId)
    VALUES (@Tipo, @Nombre, @RutaDestino, @UsuarioId, @SesionCajaId);

    SELECT CONVERT(bigint,SCOPE_IDENTITY()) AS RespaldoId, @Nombre AS NombreArchivo;
END;
GO

CREATE OR ALTER PROCEDURE caja.sp_CerrarCaja
    @SesionCajaId bigint,
    @CajeroId int,
    @EfectivoContado decimal(12,2),
    @Observacion nvarchar(250) = NULL,
    @RutaRespaldo nvarchar(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @EfectivoContado < 0
        THROW 51610, 'El efectivo contado no puede ser negativo.', 1;

    BEGIN TRY
        BEGIN TRAN;

        DECLARE @MontoInicial decimal(12,2);
        SELECT @MontoInicial=MontoInicial
        FROM caja.SesionCaja WITH (UPDLOCK,HOLDLOCK)
        WHERE SesionCajaId=@SesionCajaId AND CajeroId=@CajeroId AND Estado='A';

        IF @MontoInicial IS NULL
            THROW 51611, 'La caja no existe, no pertenece al cajero o ya está cerrada.', 1;

        DECLARE @VentasEfectivo decimal(14,2)=
        (
            SELECT COALESCE(SUM(vp.Monto),0)
            FROM ven.Venta v
            INNER JOIN ven.VentaPago vp ON vp.VentaId=v.VentaId
            INNER JOIN cat.MetodoPago mp ON mp.MetodoPagoId=vp.MetodoPagoId
            WHERE v.SesionCajaId=@SesionCajaId AND v.Estado='C' AND mp.Codigo='EFECTIVO'
        );

        DECLARE @Ingresos decimal(14,2)=
        (
            SELECT COALESCE(SUM(Monto),0) FROM caja.MovimientoCaja
            WHERE SesionCajaId=@SesionCajaId AND TipoMovimiento='I'
        );
        DECLARE @Egresos decimal(14,2)=
        (
            SELECT COALESCE(SUM(Monto),0) FROM caja.MovimientoCaja
            WHERE SesionCajaId=@SesionCajaId AND TipoMovimiento='E'
        );

        DECLARE @Esperado decimal(14,2)=@MontoInicial+@VentasEfectivo+@Ingresos-@Egresos;
        DECLARE @Diferencia decimal(14,2)=@EfectivoContado-@Esperado;
        DECLARE @Resultado varchar(10)=CASE
            WHEN @Diferencia=0 THEN 'CUADRADA'
            WHEN @Diferencia>0 THEN 'SOBRANTE'
            ELSE 'FALTANTE' END;

        UPDATE caja.SesionCaja
        SET FechaCierre=SYSDATETIME(),
            EfectivoEsperado=@Esperado,
            EfectivoContado=@EfectivoContado,
            Diferencia=@Diferencia,
            ResultadoCierre=@Resultado,
            Estado='C',
            ObservacionCierre=@Observacion
        WHERE SesionCajaId=@SesionCajaId;

        COMMIT;

        /* Solicitud fuera de la transacción de cierre. La aplicación o servicio ejecuta el archivo .bak. */
        EXEC adm.sp_SolicitarRespaldo
            @Tipo='A', @UsuarioId=@CajeroId, @SesionCajaId=@SesionCajaId, @RutaDestino=@RutaRespaldo;

        SELECT @Esperado AS EfectivoEsperado,
               @EfectivoContado AS EfectivoContado,
               @Diferencia AS Diferencia,
               @Resultado AS ResultadoCierre;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO

/* =========================================================
   23. PROCEDIMIENTO OPCIONAL DE RESPALDO FÍSICO
   ========================================================= */
CREATE OR ALTER PROCEDURE adm.sp_EjecutarRespaldoFisico
    @RespaldoId bigint
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @Ruta nvarchar(500), @Nombre nvarchar(260), @Archivo nvarchar(800);
    SELECT @Ruta=RutaDestino, @Nombre=NombreArchivo
    FROM adm.Respaldo
    WHERE RespaldoId=@RespaldoId AND Estado='P';

    IF @Nombre IS NULL THROW 51620, 'La solicitud de respaldo no existe o ya fue procesada.', 1;
    IF @Ruta IS NULL OR LEN(LTRIM(RTRIM(@Ruta)))=0
        THROW 51621, 'La solicitud no tiene una ruta de destino configurada.', 1;

    SET @Archivo =
        CASE WHEN RIGHT(@Ruta,1) IN ('\','/') THEN @Ruta ELSE @Ruta + N'\' END + @Nombre;

    BEGIN TRY
        DECLARE @Sql nvarchar(max)=N'BACKUP DATABASE ' + QUOTENAME(DB_NAME()) +
            N' TO DISK = @Archivo WITH INIT, CHECKSUM, STATS = 10;';
        EXEC sys.sp_executesql @Sql, N'@Archivo nvarchar(800)', @Archivo=@Archivo;

        UPDATE adm.Respaldo
        SET Estado='E', FechaEjecucion=SYSDATETIME(), MensajeError=NULL
        WHERE RespaldoId=@RespaldoId;
    END TRY
    BEGIN CATCH
        UPDATE adm.Respaldo
        SET Estado='F', FechaEjecucion=SYSDATETIME(), MensajeError=ERROR_MESSAGE()
        WHERE RespaldoId=@RespaldoId;
        THROW;
    END CATCH;
END;
GO

/* =========================================================
   24. VISTAS DE CONSULTA Y REPORTES
   ========================================================= */
CREATE OR ALTER VIEW inv.vw_AlertasStockMinimo
AS
SELECT
    i.SucursalId,
    s.Nombre AS Sucursal,
    p.ProductoId,
    p.CodigoProducto,
    p.CodigoBarras,
    p.Nombre AS Producto,
    c.Nombre AS Categoria,
    i.StockActual,
    i.StockMinimo,
    p.FechaCaducidad,
    CASE WHEN i.StockActual=0 THEN N'Sin stock' ELSE N'Stock mínimo' END AS TipoAlerta
FROM inv.InventarioProducto i
INNER JOIN inv.Producto p ON p.ProductoId=i.ProductoId
INNER JOIN inv.Categoria c ON c.CategoriaId=p.CategoriaId
INNER JOIN cat.Sucursal s ON s.SucursalId=i.SucursalId
WHERE p.Estado='A' AND i.StockActual<=i.StockMinimo;
GO

CREATE OR ALTER VIEW ven.vw_HistorialComprasCliente
AS
SELECT
    v.ClienteId,
    c.NumeroDocumento,
    c.Nombres,
    c.Apellidos,
    c.RazonSocial,
    v.VentaId,
    cv.NumeroComprobante,
    v.FechaHora,
    v.TipoComprobante,
    v.Subtotal,
    v.Descuento,
    v.Iva,
    v.Total,
    u.CodigoUsuario AS CodigoCajero,
    u.Nombres AS NombreCajero,
    u.Apellidos AS ApellidoCajero
FROM ven.Venta v
INNER JOIN mae.Cliente c ON c.ClienteId=v.ClienteId
INNER JOIN ven.ComprobanteVenta cv ON cv.VentaId=v.VentaId
INNER JOIN seg.Usuario u ON u.UsuarioId=v.CajeroId
WHERE v.Estado='C';
GO

CREATE OR ALTER VIEW comp.vw_HistorialIngresosProveedor
AS
SELECT
    i.ProveedorId,
    p.Ruc,
    p.RazonSocial,
    i.IngresoId,
    i.CodigoIngreso,
    i.FechaIngreso,
    i.NumeroFacturaProveedor,
    d.ProductoId,
    pr.CodigoProducto,
    pr.Nombre AS Producto,
    d.Cantidad,
    d.PrecioCostoUnitario,
    d.Subtotal,
    d.NumeroLote,
    d.FechaCaducidad
FROM comp.IngresoMercaderia i
INNER JOIN mae.Proveedor p ON p.ProveedorId=i.ProveedorId
INNER JOIN comp.IngresoMercaderiaDetalle d ON d.IngresoId=i.IngresoId
INNER JOIN inv.Producto pr ON pr.ProductoId=d.ProductoId
WHERE i.Estado='C';
GO

CREATE OR ALTER VIEW ven.vw_ReporteVentasConfirmadas
AS
SELECT
    v.VentaId,
    cv.NumeroComprobante,
    v.FechaHora,
    v.SucursalId,
    v.CajeroId,
    u.CodigoUsuario AS CodigoCajero,
    LTRIM(RTRIM(u.Nombres + N' ' + u.Apellidos)) AS Cajero,
    v.ClienteId,
    cv.NombreCliente,
    v.Subtotal,
    v.Descuento,
    v.Iva,
    v.Total,
    v.Subtotal - v.Descuento AS IngresoSinIva,
    SUM(vd.Cantidad * vd.CostoUnitario) AS CostoEstimado,
    (v.Subtotal - v.Descuento) - SUM(vd.Cantidad * vd.CostoUnitario) AS MargenEstimado
FROM ven.Venta v
INNER JOIN ven.VentaDetalle vd ON vd.VentaId=v.VentaId
INNER JOIN ven.ComprobanteVenta cv ON cv.VentaId=v.VentaId
INNER JOIN seg.Usuario u ON u.UsuarioId=v.CajeroId
WHERE v.Estado='C'
GROUP BY
    v.VentaId, cv.NumeroComprobante, v.FechaHora, v.SucursalId,
    v.CajeroId, u.CodigoUsuario, u.Nombres, u.Apellidos,
    v.ClienteId, cv.NombreCliente, v.Subtotal, v.Descuento, v.Iva, v.Total;
GO

CREATE OR ALTER VIEW ven.vw_ProductosMasVendidos
AS
SELECT
    CONVERT(date, v.FechaHora) AS FechaVenta,
    vd.ProductoId,
    vd.CodigoProducto,
    vd.DescripcionProducto,
    SUM(vd.Cantidad) AS CantidadVendida,
    SUM(vd.Subtotal) AS ImporteVendido
FROM ven.VentaDetalle vd
INNER JOIN ven.Venta v ON v.VentaId=vd.VentaId
WHERE v.Estado='C'
GROUP BY CONVERT(date, v.FechaHora), vd.ProductoId, vd.CodigoProducto, vd.DescripcionProducto;
GO

CREATE OR ALTER VIEW ven.vw_CuentasPorCobrar
AS
SELECT
    cxc.CuentaPorCobrarId,
    cxc.ClienteId,
    c.NumeroDocumento,
    CASE WHEN c.RazonSocial IS NOT NULL THEN c.RazonSocial
         ELSE LTRIM(RTRIM(COALESCE(c.Nombres,N'') + N' ' + COALESCE(c.Apellidos,N''))) END AS Cliente,
    cxc.VentaId,
    cv.NumeroComprobante,
    cxc.FechaOrigen,
    cxc.FechaVencimiento,
    cxc.MontoOriginal,
    cxc.SaldoPendiente,
    cxc.Estado,
    CASE
        WHEN cxc.Estado='C' THEN N'Cancelada'
        WHEN cxc.FechaVencimiento IS NOT NULL AND cxc.FechaVencimiento<CONVERT(date,SYSDATETIME()) THEN N'En mora'
        ELSE N'Pendiente'
    END AS EstadoDescripcion
FROM ven.CuentaPorCobrar cxc
INNER JOIN mae.Cliente c ON c.ClienteId=cxc.ClienteId
INNER JOIN ven.ComprobanteVenta cv ON cv.VentaId=cxc.VentaId;
GO

/* =========================================================
   25. CONSULTAS DE EJEMPLO
   =========================================================

-- Productos con stock mínimo:
SELECT * FROM inv.vw_AlertasStockMinimo ORDER BY StockActual;

-- Historial de compras por cliente y rango de fechas:
SELECT *
FROM ven.vw_HistorialComprasCliente
WHERE NumeroDocumento='1712345678'
  AND FechaHora >= '2026-07-01'
  AND FechaHora <  '2026-08-01'
ORDER BY FechaHora DESC;

-- Ingresos de mercadería por proveedor:
SELECT *
FROM comp.vw_HistorialIngresosProveedor
WHERE Ruc='1790012345001'
ORDER BY FechaIngreso DESC;

-- Reporte de ventas del día:
SELECT *
FROM ven.vw_ReporteVentasConfirmadas
WHERE FechaHora >= CONVERT(date,SYSDATETIME())
  AND FechaHora < DATEADD(day,1,CONVERT(date,SYSDATETIME()));

*/

PRINT N'Base de datos SGMVC creada o actualizada correctamente.';
GO

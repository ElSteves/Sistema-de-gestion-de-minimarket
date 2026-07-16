from modulos.db.config import get_default_branch_id, get_default_user_id
from modulos.db.connection import execute, fetch_all, fetch_one, get_connection


def estado_db_a_ui(valor):
    return "Activo" if valor == "A" else "Inactivo"


def estado_ui_a_db(valor):
    return "A" if valor == "Activo" else "I"


def listar_usuarios():
    rows = fetch_all(
        """
        SELECT u.UsuarioId, u.Nombres, u.Apellidos, u.Cedula, u.NombreUsuario,
               u.ClaveHash, r.Nombre AS Rol, u.Estado
        FROM seg.Usuario u
        INNER JOIN cat.Rol r ON r.RolId = u.RolId
        ORDER BY u.UsuarioId
        """
    )
    return [
        {
            "id": row["UsuarioId"],
            "nombres": row["Nombres"],
            "apellidos": row["Apellidos"],
            "cedula": row["Cedula"],
            "usuario": row["NombreUsuario"],
            "clave": row["ClaveHash"],
            "rol": row["Rol"],
            "estado": estado_db_a_ui(row["Estado"]),
        }
        for row in rows
    ]


def autenticar_usuario(nombre_usuario, clave):
    row = fetch_one(
        """
        SELECT u.UsuarioId, u.Nombres, u.Apellidos, u.Cedula, u.NombreUsuario,
               u.ClaveHash, r.Nombre AS Rol, u.Estado
        FROM seg.Usuario u
        INNER JOIN cat.Rol r ON r.RolId = u.RolId
        WHERE u.NombreUsuario = ?
        """,
        [nombre_usuario],
    )
    if not row or row["ClaveHash"] != clave:
        return None
    return {
        "id": row["UsuarioId"],
        "nombres": row["Nombres"],
        "apellidos": row["Apellidos"],
        "cedula": row["Cedula"],
        "usuario": row["NombreUsuario"],
        "clave": row["ClaveHash"],
        "rol": row["Rol"],
        "estado": estado_db_a_ui(row["Estado"]),
    }


def crear_usuario(usuario):
    execute(
        """
        INSERT seg.Usuario(Nombres, Apellidos, Cedula, NombreUsuario, ClaveHash, RolId, Estado)
        SELECT ?, ?, ?, ?, ?, r.RolId, 'A'
        FROM cat.Rol r
        WHERE r.Nombre = ?
        """,
        [
            usuario["nombres"],
            usuario["apellidos"],
            usuario["cedula"],
            usuario["usuario"],
            usuario["clave"],
            usuario["rol"],
        ],
    )


def actualizar_estado_usuario(usuario_id, estado):
    execute(
        "UPDATE seg.Usuario SET Estado = ?, FechaActualizacion = SYSDATETIME() WHERE UsuarioId = ?",
        [estado_ui_a_db(estado), usuario_id],
    )


def obtener_usuario_operativo_id():
    usuario_id = get_default_user_id()
    row = fetch_one(
        "SELECT UsuarioId FROM seg.Usuario WHERE UsuarioId = ? AND Estado = 'A'",
        [usuario_id],
    )
    if row:
        return row["UsuarioId"]

    row = fetch_one(
        """
        SELECT TOP 1 u.UsuarioId
        FROM seg.Usuario u
        INNER JOIN cat.Rol r ON r.RolId = u.RolId
        WHERE u.Estado = 'A' AND r.Codigo IN ('ADMINISTRADOR', 'CAJERO')
        ORDER BY u.UsuarioId
        """
    )
    if row:
        return row["UsuarioId"]

    rol = fetch_one(
        """
        SELECT TOP 1 RolId
        FROM cat.Rol
        WHERE Codigo IN ('ADMINISTRADOR', 'CAJERO') AND Estado = 'A'
        ORDER BY CASE WHEN Codigo = 'ADMINISTRADOR' THEN 0 ELSE 1 END
        """
    )
    if not rol:
        raise ValueError("No existe un rol activo para registrar movimientos de inventario.")

    existente = fetch_one(
        "SELECT UsuarioId FROM seg.Usuario WHERE NombreUsuario = 'sistema'",
    )
    if existente:
        execute(
            "UPDATE seg.Usuario SET Estado = 'A', FechaActualizacion = SYSDATETIME() WHERE UsuarioId = ?",
            [existente["UsuarioId"]],
        )
        return existente["UsuarioId"]

    execute(
        """
        INSERT seg.Usuario
        (Nombres, Apellidos, Cedula, NombreUsuario, ClaveHash, RolId, Estado)
        VALUES (N'Sistema', N'Inventario', '1712345675', 'sistema', 'sistema123', ?, 'A')
        """,
        [rol["RolId"]],
    )
    return fetch_one("SELECT UsuarioId FROM seg.Usuario WHERE NombreUsuario = 'sistema'")["UsuarioId"]


def listar_clientes():
    rows = fetch_all(
        """
        SELECT c.ClienteId, c.NumeroDocumento, c.Nombres, c.Apellidos, c.RazonSocial,
               c.Telefono, c.CorreoElectronico, c.Direccion, c.Estado,
               COUNT(v.VentaId) AS Facturas
        FROM mae.Cliente c
        LEFT JOIN ven.Venta v ON v.ClienteId = c.ClienteId AND v.Estado = 'C'
        GROUP BY c.ClienteId, c.NumeroDocumento, c.Nombres, c.Apellidos, c.RazonSocial,
                 c.Telefono, c.CorreoElectronico, c.Direccion, c.Estado
        ORDER BY c.ClienteId
        """
    )
    return [
        {
            "id": row["ClienteId"],
            "cedula": row["NumeroDocumento"],
            "nombres": row["Nombres"] or row["RazonSocial"] or "",
            "apellidos": row["Apellidos"] or "",
            "telefono": row["Telefono"] or "",
            "correo": row["CorreoElectronico"] or "",
            "direccion": row["Direccion"] or "",
            "estado": estado_db_a_ui(row["Estado"]),
            "facturas": row["Facturas"],
        }
        for row in rows
    ]


def crear_cliente(cliente):
    tipo_documento = "R" if len(cliente["cedula"]) == 13 else "C"
    execute(
        """
        INSERT mae.Cliente
        (TipoDocumento, NumeroDocumento, Nombres, Apellidos, RazonSocial,
         Telefono, CorreoElectronico, Direccion, Estado)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            tipo_documento,
            cliente["cedula"],
            cliente["nombres"],
            cliente["apellidos"],
            None,
            cliente["telefono"] or None,
            cliente["correo"] or None,
            cliente["direccion"] or None,
            estado_ui_a_db(cliente["estado"]),
        ],
    )


def actualizar_cliente(cliente):
    execute(
        """
        UPDATE mae.Cliente
        SET Nombres = ?, Apellidos = ?, Telefono = ?, CorreoElectronico = ?,
            Direccion = ?, Estado = ?, FechaActualizacion = SYSDATETIME()
        WHERE NumeroDocumento = ?
        """,
        [
            cliente["nombres"],
            cliente["apellidos"],
            cliente["telefono"] or None,
            cliente["correo"] or None,
            cliente["direccion"] or None,
            estado_ui_a_db(cliente["estado"]),
            cliente["cedula"],
        ],
    )


def eliminar_cliente(numero_documento):
    execute("DELETE mae.Cliente WHERE NumeroDocumento = ?", [numero_documento])


def listar_compras_cliente():
    rows = fetch_all(
        """
        SELECT NumeroDocumento, CONVERT(varchar(10), FechaHora, 23) AS Fecha,
               TipoComprobante, NumeroComprobante, Total
        FROM ven.vw_HistorialComprasCliente
        ORDER BY FechaHora DESC
        """
    )
    return [
        {
            "cedula": row["NumeroDocumento"],
            "fecha": row["Fecha"],
            "tipo": row["TipoComprobante"],
            "numero": row["NumeroComprobante"],
            "monto": f"${float(row['Total']):.2f}",
        }
        for row in rows
    ]


def listar_proveedores():
    rows = fetch_all(
        """
        SELECT p.ProveedorId, p.Ruc, p.RazonSocial, p.Telefono, p.CorreoElectronico,
               p.Direccion, c.Nombre AS Ciudad, p.Estado,
               COUNT(i.IngresoId) AS HistorialIngresos
        FROM mae.Proveedor p
        INNER JOIN cat.Ciudad c ON c.CiudadId = p.CiudadId
        LEFT JOIN comp.IngresoMercaderia i ON i.ProveedorId = p.ProveedorId AND i.Estado = 'C'
        GROUP BY p.ProveedorId, p.Ruc, p.RazonSocial, p.Telefono, p.CorreoElectronico,
                 p.Direccion, c.Nombre, p.Estado
        ORDER BY p.ProveedorId
        """
    )
    return [
        {
            "id": row["ProveedorId"],
            "ruc": row["Ruc"],
            "razon_social": row["RazonSocial"],
            "telefono": row["Telefono"] or "",
            "correo": row["CorreoElectronico"] or "",
            "direccion": row["Direccion"] or "",
            "ciudad": row["Ciudad"],
            "estado": estado_db_a_ui(row["Estado"]),
            "historial_ingresos": row["HistorialIngresos"],
        }
        for row in rows
    ]


def _obtener_o_crear_ciudad(nombre):
    nombre = nombre or "Quito"
    row = fetch_one("SELECT CiudadId FROM cat.Ciudad WHERE Nombre = ?", [nombre])
    if row:
        return row["CiudadId"]
    execute("INSERT cat.Ciudad(Nombre, Provincia) VALUES (?, N'Pendiente')", [nombre])
    return fetch_one("SELECT CiudadId FROM cat.Ciudad WHERE Nombre = ?", [nombre])["CiudadId"]


def crear_proveedor(proveedor):
    ciudad_id = _obtener_o_crear_ciudad(proveedor["ciudad"])
    execute(
        """
        INSERT mae.Proveedor
        (Ruc, RazonSocial, Telefono, CorreoElectronico, Direccion, CiudadId, Estado)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            proveedor["ruc"],
            proveedor["razon_social"],
            proveedor["telefono"] or None,
            proveedor["correo"] or None,
            proveedor["direccion"] or None,
            ciudad_id,
            estado_ui_a_db(proveedor["estado"]),
        ],
    )


def actualizar_proveedor(proveedor):
    ciudad_id = _obtener_o_crear_ciudad(proveedor["ciudad"])
    execute(
        """
        UPDATE mae.Proveedor
        SET RazonSocial = ?, Telefono = ?, CorreoElectronico = ?, Direccion = ?,
            CiudadId = ?, Estado = ?, FechaActualizacion = SYSDATETIME()
        WHERE Ruc = ?
        """,
        [
            proveedor["razon_social"],
            proveedor["telefono"] or None,
            proveedor["correo"] or None,
            proveedor["direccion"] or None,
            ciudad_id,
            estado_ui_a_db(proveedor["estado"]),
            proveedor["ruc"],
        ],
    )


def listar_abastecimientos():
    rows = fetch_all(
        """
        SELECT Ruc, CONVERT(varchar(10), FechaIngreso, 23) AS Fecha, Producto,
               Cantidad, NumeroFacturaProveedor
        FROM comp.vw_HistorialIngresosProveedor
        ORDER BY FechaIngreso DESC
        """
    )
    return [
        {
            "ruc": row["Ruc"],
            "fecha": row["Fecha"],
            "producto": row["Producto"],
            "cantidad": row["Cantidad"],
            "comprobante": row["NumeroFacturaProveedor"] or "",
        }
        for row in rows
    ]


def listar_categorias():
    rows = fetch_all(
        "SELECT CategoriaId, Nombre FROM inv.Categoria WHERE Estado = 'A' ORDER BY Nombre"
    )
    return [{"id": row["CategoriaId"], "nombre": row["Nombre"]} for row in rows]


def crear_categoria(nombre):
    execute("INSERT inv.Categoria(Nombre, Estado) VALUES (?, 'A')", [nombre])


def eliminar_categoria(categoria_id):
    execute(
        "UPDATE inv.Categoria SET Estado = 'I' WHERE CategoriaId = ?",
        [categoria_id],
    )


def listar_productos():
    rows = fetch_all(
        """
        SELECT p.ProductoId, p.CodigoProducto, p.CodigoBarras, p.Nombre, p.Descripcion,
               c.Nombre AS Categoria, p.PrecioCosto, p.PrecioVenta,
               i.StockActual, i.StockMinimo
        FROM inv.Producto p
        INNER JOIN inv.Categoria c ON c.CategoriaId = p.CategoriaId
        INNER JOIN inv.InventarioProducto i ON i.ProductoId = p.ProductoId
        WHERE p.Estado = 'A' AND i.SucursalId = ?
        ORDER BY p.Nombre
        """,
        [get_default_branch_id()],
    )
    return [
        {
            "id": row["ProductoId"],
            "codigo": row["CodigoProducto"],
            "codigo_barras": row["CodigoBarras"] or row["CodigoProducto"],
            "nombre": row["Nombre"],
            "descripcion": row["Descripcion"] or "",
            "categoria": row["Categoria"],
            "costo": float(row["PrecioCosto"]),
            "precio": float(row["PrecioVenta"]),
            "stock": row["StockActual"],
            "stock_minimo": row["StockMinimo"],
        }
        for row in rows
    ]


def crear_producto(producto):
    categoria = fetch_one(
        "SELECT CategoriaId FROM inv.Categoria WHERE Nombre = ? AND Estado = 'A'",
        [producto["categoria"]],
    )
    if not categoria:
        raise ValueError("La categoría seleccionada no existe en la base de datos.")

    precio_venta = producto.get("precio") or round(producto["costo"] * 1.15, 2)
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            EXEC inv.sp_RegistrarProducto
                @SucursalId = ?,
                @CodigoProducto = ?,
                @CodigoBarras = ?,
                @Nombre = ?,
                @Descripcion = ?,
                @CategoriaId = ?,
                @PrecioCosto = ?,
                @PrecioVenta = ?,
                @StockInicial = ?,
                @StockMinimo = ?,
                @FechaCaducidad = NULL,
                @UsuarioId = ?
            """,
            *[
                get_default_branch_id(),
                producto["codigo"],
                producto.get("codigo_barras") or producto["codigo"],
                producto["nombre"],
                producto["descripcion"] or None,
                categoria["CategoriaId"],
                producto["costo"],
                precio_venta,
                producto["stock"],
                producto["stock_minimo"],
                obtener_usuario_operativo_id(),
            ],
        )
        cursor.fetchone()
        conn.commit()


def listar_historial_ventas():
    rows = fetch_all(
        """
        SELECT NumeroComprobante, CONVERT(varchar(10), FechaHora, 23) AS Fecha,
               NombreCliente, Cajero, Total, CostoEstimado
        FROM ven.vw_ReporteVentasConfirmadas
        ORDER BY FechaHora DESC
        """
    )
    return [
        {
            "numero": row["NumeroComprobante"],
            "fecha": row["Fecha"],
            "cliente": row["NombreCliente"],
            "cajero": row["Cajero"],
            "total": float(row["Total"]),
            "estado": "Pagada",
            "costo": float(row["CostoEstimado"] or 0),
        }
        for row in rows
    ]

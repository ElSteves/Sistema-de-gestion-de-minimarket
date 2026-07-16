import customtkinter as ctk
from tkinter import ttk
from datetime import datetime

class TabPOS(ctk.CTkFrame):
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.setup_ui()

    def toggle_widget_state(self, widget, state):
        try:
            widget.configure(state=state)
        except Exception:
            pass
        for child in widget.winfo_children():
            self.toggle_widget_state(child, state)

    def toggle_estado_pos(self, estado):
        self.toggle_widget_state(self.frame_pos, estado)
        # El botón de nuevo cliente siempre debe estar disponible.
        boton = getattr(self, "btn_nuevo_cliente", None)
        if boton is not None:
            boton.configure(state="normal")

    def setup_ui(self):
        # --- SECCIÓN SUPERIOR: CAJA ---
        frame_caja = ctk.CTkFrame(self)
        frame_caja.pack(fill="x", padx=10, pady=5)
        
        lbl_apertura = ctk.CTkLabel(frame_caja, text="Apertura de Caja:", font=("Roboto", 14, "bold"))
        lbl_apertura.pack(side="left", padx=10, pady=10)
        
        self.entry_monto_ini = ctk.CTkEntry(frame_caja, placeholder_text="Monto Inicial ($)", width=120)
        self.entry_monto_ini.pack(side="left", padx=10)
        
        self.lbl_cajero_sesion = ctk.CTkLabel(
            frame_caja,
            text="Cajero: sesión actual",
            font=("Roboto", 13, "bold"),
            text_color="#3498DB",
        )
        self.lbl_cajero_sesion.pack(side="left", padx=15)
        
        self.btn_abrir_caja = ctk.CTkButton(frame_caja, text="Abrir Caja", command=self.abrir_caja, fg_color="#27AE60", hover_color="#2ECC71")
        self.btn_abrir_caja.pack(side="left", padx=10)
        
        self.btn_cerrar_caja = ctk.CTkButton(frame_caja, text="Cierre de Caja", command=self.cerrar_caja, fg_color="#E74C3C", hover_color="#C0392B", state="disabled")
        self.btn_cerrar_caja.pack(side="left", padx=10)
        
        estado_caja_frame = ctk.CTkFrame(frame_caja, fg_color="transparent")
        estado_caja_frame.pack(side="right", padx=20, pady=4)

        self.btn_pagar_superior = ctk.CTkButton(
            estado_caja_frame,
            text="Pagar y ver factura",
            width=175,
            height=30,
            fg_color="#F39C12",
            hover_color="#D68910",
            state="disabled",
            command=self.confirmar_venta,
        )
        self.btn_pagar_superior.pack(pady=(0, 3))

        self.lbl_estado_caja = ctk.CTkLabel(
            estado_caja_frame,
            text="CAJA CERRADA",
            font=("Roboto", 16, "bold"),
            text_color="#E74C3C",
        )
        self.lbl_estado_caja.pack()

        # --- SECCIÓN CENTRAL: POS ---
        self.frame_pos = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_pos.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Buscadores
        frame_buscadores = ctk.CTkFrame(self.frame_pos, fg_color="transparent")
        frame_buscadores.pack(fill="x", pady=5)
        
        # Producto
        lbl_prod = ctk.CTkLabel(frame_buscadores, text="Producto:")
        lbl_prod.grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_buscar_prod = ctk.CTkEntry(frame_buscadores, placeholder_text="Código o Nombre...", width=200)
        self.entry_buscar_prod.grid(row=0, column=1, padx=5, pady=5)
        self.entry_buscar_prod.bind("<Return>", self.agregar_al_carrito_desde_teclado)
        
        lbl_cant = ctk.CTkLabel(frame_buscadores, text="Cant:")
        lbl_cant.grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.entry_cant = ctk.CTkEntry(frame_buscadores, width=60)
        self.entry_cant.insert(0, "1")
        self.entry_cant.grid(row=0, column=3, padx=5, pady=5)
        
        btn_agregar = ctk.CTkButton(frame_buscadores, text="Agregar al Carrito", command=self.agregar_al_carrito, width=140)
        btn_agregar.grid(row=0, column=4, padx=15, pady=5)
        
        # Cliente
        lbl_cli = ctk.CTkLabel(frame_buscadores, text="Cliente:")
        lbl_cli.grid(row=1, column=0, padx=5, pady=5, sticky="e")
        
        valores_cli = [f"{c['cedula']} - {c['nombre']}" for c in self.controller.clientes]
        self.combo_cliente = ctk.CTkComboBox(frame_buscadores, values=valores_cli, width=200)
        self.combo_cliente.set(valores_cli[2] if len(valores_cli) > 2 else "") 
        self.combo_cliente.grid(row=1, column=1, padx=5, pady=5)
        self.combo_cliente.bind("<Button-1>", self._refrescar_clientes_al_abrir)

        self.btn_nuevo_cliente = ctk.CTkButton(
            frame_buscadores,
            text="Añadir cliente",
            width=125,
            fg_color="#3498DB",
            hover_color="#2980B9",
            command=self.abrir_nuevo_cliente,
        )
        self.btn_nuevo_cliente.grid(row=1, column=4, padx=5, pady=5)
        
        self.chk_cons_final = ctk.CTkCheckBox(frame_buscadores, text="Consumidor Final", command=self.toggle_consumidor_final)
        self.chk_cons_final.select()
        self.chk_cons_final.grid(row=1, column=2, columnspan=2, padx=10, pady=5, sticky="w")
        
        self.lbl_alerta_pos = ctk.CTkLabel(frame_buscadores, text="", font=("Roboto", 13, "bold"))
        self.lbl_alerta_pos.grid(row=2, column=0, columnspan=5, padx=15, pady=(0, 4))

        # Tabla Carrito
        columns = ("codigo", "producto", "cantidad", "precio_u", "total")
        self.tree_carrito = ttk.Treeview(self.frame_pos, columns=columns, show="headings", height=8)
        self.tree_carrito.heading("codigo", text="Código")
        self.tree_carrito.heading("producto", text="Descripción del Producto")
        self.tree_carrito.heading("cantidad", text="Cant.")
        self.tree_carrito.heading("precio_u", text="Precio U.")
        self.tree_carrito.heading("total", text="Total")

        self.tree_carrito.column("codigo", width=100, anchor="center")
        self.tree_carrito.column("producto", width=350)
        self.tree_carrito.column("cantidad", width=80, anchor="center")
        self.tree_carrito.column("precio_u", width=100, anchor="e")
        self.tree_carrito.column("total", width=100, anchor="e")

        scrollbar = ttk.Scrollbar(self.frame_pos, orient="vertical", command=self.tree_carrito.yview)
        self.tree_carrito.configure(yscrollcommand=scrollbar.set)
        self.tree_carrito.pack(side="top", fill="both", expand=True, pady=10)

        # Sección inferior: totales y pago
        frame_totales = ctk.CTkFrame(self.frame_pos)
        frame_totales.configure(height=155)
        frame_totales.pack(fill="x", pady=5)
        frame_totales.pack_propagate(False)

        frame_pago = ctk.CTkFrame(frame_totales, fg_color="transparent")
        frame_pago.pack(side="left", fill="y", padx=20, pady=10)

        ctk.CTkLabel(frame_pago, text="Método de Pago:").pack(anchor="w")
        self.combo_pago = ctk.CTkOptionMenu(
            frame_pago,
            values=["Efectivo", "Tarjeta de Débito/Crédito", "Transferencia"],
        )
        self.combo_pago.pack(pady=5)

        self.btn_pagar = ctk.CTkButton(
            frame_pago,
            text="Pagar y ver factura",
            height=50,
            font=("Roboto", 14, "bold"),
            fg_color="#F39C12",
            hover_color="#D68910",
            command=self.confirmar_venta,
        )
        self.btn_pagar.pack(pady=10)

        frame_montos = ctk.CTkFrame(frame_totales, fg_color="#1E272E", corner_radius=10)
        frame_montos.pack(side="right", fill="y", padx=20, pady=10, ipadx=10, ipady=10)

        self.lbl_subtotal = ctk.CTkLabel(frame_montos, text="Subtotal: $0.00", font=("Roboto", 14))
        self.lbl_subtotal.pack(anchor="e", pady=2)

        self.lbl_descuento = ctk.CTkLabel(
            frame_montos,
            text="Descuento: $0.00",
            font=("Roboto", 14),
            text_color="#2ECC71",
        )
        self.lbl_descuento.pack(anchor="e", pady=2)

        self.lbl_iva = ctk.CTkLabel(frame_montos, text="IVA (15%): $0.00", font=("Roboto", 14))
        self.lbl_iva.pack(anchor="e", pady=2)

        self.lbl_total_pagar = ctk.CTkLabel(
            frame_montos,
            text="Total a Pagar: $0.00",
            font=("Roboto", 24, "bold"),
            text_color="#F1C40F",
        )
        self.lbl_total_pagar.pack(anchor="e", pady=10)

    def _refrescar_clientes_al_abrir(self, _event=None):
        """Actualiza clientes justo antes de abrir el selector del POS."""
        self.actualizar_clientes()
        return None

    def actualizar_clientes(self):
        """Recarga clientes desde la base de datos y actualiza el combo."""
        try:
            self.controller.refrescar_datos()
            self.controller.mostrar_alerta_temporal(
                self.lbl_alerta_pos,
                "Clientes actualizados correctamente.",
                "exito",
            )
        except Exception as exc:
            print(f"[SGMVC] No se pudo actualizar clientes en ventas: {exc}")
            self.controller.mostrar_alerta_temporal(
                self.lbl_alerta_pos,
                f"Error al actualizar clientes: {exc}",
                "error",
            )

    def actualizar_productos(self):
        """Recarga el catálogo y el stock desde la base de datos."""
        try:
            self.controller.refrescar_datos()
            self.controller.mostrar_alerta_temporal(
                self.lbl_alerta_pos,
                "Productos actualizados correctamente.",
                "exito",
            )
        except Exception as exc:
            print(f"[SGMVC] No se pudo actualizar productos en ventas: {exc}")
            self.controller.mostrar_alerta_temporal(
                self.lbl_alerta_pos,
                f"Error al actualizar productos: {exc}",
                "error",
            )

    def abrir_nuevo_cliente(self):
        dashboard = getattr(self.controller, "dashboard", None)
        if dashboard is None:
            self.controller.mostrar_alerta_temporal(
                self.lbl_alerta_pos,
                "Abra este módulo desde la pantalla principal.",
                "error",
            )
            return
        dashboard.abrir_clientes_para_registro()

    def actualizar_selector_clientes(self):
        """Sincroniza el combo con los clientes activos del controlador."""
        valores_cli = [f"{c['cedula']} - {c['nombre']}" for c in self.controller.clientes]
        if not any("9999999999" in valor for valor in valores_cli):
            valores_cli.append("9999999999 - Consumidor Final")

        valor_actual = self.combo_cliente.get() if hasattr(self, "combo_cliente") else ""
        self.combo_cliente.configure(values=valores_cli)
        if valor_actual in valores_cli:
            self.combo_cliente.set(valor_actual)
        elif valores_cli:
            self.combo_cliente.set(valores_cli[-1])

    def obtener_nombre_cajero(self):
        usuario = getattr(self.controller, "usuario_actual", None) or {}
        nombre = f"{usuario.get('nombres', '')} {usuario.get('apellidos', '')}".strip()
        return nombre or usuario.get("usuario") or "Cajero de sesión"

    def actualizar_cajero_sesion(self):
        if hasattr(self, "lbl_cajero_sesion"):
            self.lbl_cajero_sesion.configure(text=f"Cajero: {self.obtener_nombre_cajero()}")

    def abrir_caja(self):
        monto = self.entry_monto_ini.get().strip()
        
        if not monto:
            self.controller.mostrar_popup("Error", "Debe ingresar el monto inicial para aperturar la caja.")
            return
            
        try:
            self.controller.monto_inicial = float(monto)
        except ValueError:
            self.controller.mostrar_popup("Error", "El monto inicial debe ser un número válido.")
            return
            
        self.controller.cajero_actual = self.obtener_nombre_cajero()
        self.controller.caja_abierta = True
        
        self.lbl_estado_caja.configure(text="CAJA ABIERTA", text_color="#2ECC71")
        self.btn_abrir_caja.configure(state="disabled")
        self.entry_monto_ini.configure(state="disabled")
        self.btn_cerrar_caja.configure(state="normal")
        self.btn_pagar_superior.configure(state="normal")
        
        self.toggle_estado_pos("normal")
        self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Caja aperturada. POS habilitado.", "exito")

    def cerrar_caja(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Arqueo y Cierre de Caja")
        dialog.geometry("450x350")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 225
        y = self.winfo_y() + (self.winfo_height() // 2) - 175
        dialog.geometry(f"+{x}+{y}")
        
        ventas_efectivo = sum(v["total"] for v in self.controller.historial_ventas if v["cajero"] == self.controller.cajero_actual) 
        efectivo_esperado = self.controller.monto_inicial + ventas_efectivo
        
        ctk.CTkLabel(dialog, text="Arqueo de Caja", font=("Roboto", 18, "bold")).pack(pady=15)
        
        frame_datos = ctk.CTkFrame(dialog, fg_color="transparent")
        frame_datos.pack(fill="x", padx=20)
        
        ctk.CTkLabel(frame_datos, text=f"Cajero: {self.controller.cajero_actual}").pack(anchor="w")
        ctk.CTkLabel(frame_datos, text=f"Monto Inicial: ${self.controller.monto_inicial:.2f}").pack(anchor="w")
        ctk.CTkLabel(frame_datos, text=f"Ventas del Turno: ${ventas_efectivo:.2f}").pack(anchor="w")
        ctk.CTkLabel(frame_datos, text=f"Efectivo Esperado: ${efectivo_esperado:.2f}", font=("Roboto", 14, "bold")).pack(anchor="w", pady=10)
        
        ctk.CTkLabel(dialog, text="Ingrese el Efectivo Físico Contado:").pack(pady=(10, 0))
        entry_contado = ctk.CTkEntry(dialog, width=150)
        entry_contado.pack(pady=5)
        
        lbl_diferencia = ctk.CTkLabel(dialog, text="", font=("Roboto", 14, "bold"))
        lbl_diferencia.pack(pady=5)
        
        def calcular_diferencia(*args):
            try:
                contado = float(entry_contado.get())
                dif = contado - efectivo_esperado
                if dif == 0:
                    lbl_diferencia.configure(text="Caja Cuadrada ($0.00)", text_color="#2ECC71")
                elif dif > 0:
                    lbl_diferencia.configure(text=f"Sobrante: +${dif:.2f}", text_color="#3498DB")
                else:
                    lbl_diferencia.configure(text=f"Faltante: ${dif:.2f}", text_color="#E74C3C")
            except ValueError:
                lbl_diferencia.configure(text="")
                
        entry_contado.bind("<KeyRelease>", calcular_diferencia)
        
        def confirmar_cierre():
            self.controller.caja_abierta = False
            self.controller.cajero_actual = ""
            
            self.lbl_estado_caja.configure(text="CAJA CERRADA", text_color="#E74C3C")
            self.btn_abrir_caja.configure(state="normal")
            self.entry_monto_ini.configure(state="normal")
            self.entry_monto_ini.delete(0, 'end')
            self.btn_cerrar_caja.configure(state="disabled")
            self.btn_pagar_superior.configure(state="disabled")
            
            self.controller.carrito.clear()
            self.actualizar_carrito_ui()
            
            self.toggle_estado_pos("disabled")
            dialog.destroy()
            self.controller.mostrar_popup("Cierre de Caja", "La caja ha sido cerrada correctamente.")
            
        ctk.CTkButton(dialog, text="Confirmar Cierre Definitivo", command=confirmar_cierre, fg_color="#E74C3C", hover_color="#C0392B").pack(pady=15)

    def toggle_consumidor_final(self):
        if self.chk_cons_final.get() == 1:
            for val in self.combo_cliente._values:
                if "9999999999" in val:
                    self.combo_cliente.set(val)
                    break
            self.combo_cliente.configure(state="disabled")
        else:
            self.combo_cliente.configure(state="normal")

    def agregar_al_carrito(self):
        busqueda = self.entry_buscar_prod.get().strip().lower().replace(" ", "")
        cant_str = self.entry_cant.get().strip()
        
        if not busqueda:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: Ingrese un código o nombre.", "error")
            return
            
        try:
            cant = int(cant_str)
            if cant <= 0: raise ValueError
        except ValueError:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: Cantidad inválida.", "error")
            return
            
        producto = next(
            (
                p for p in self.controller.productos
                if p["codigo"].lower() == busqueda
                or p.get("codigo_barras", "").lower() == busqueda
                or busqueda in p["nombre"].lower()
            ),
            None,
        )
        
        if not producto:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: Código de barras no encontrado.", "error")
            return
            
        cant_en_carrito = sum(item["cantidad"] for item in self.controller.carrito if item["producto"]["codigo"] == producto["codigo"])
        cant_total_req = cant + cant_en_carrito
        
        if cant_total_req > producto["stock"]:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, f"Error: Solo quedan {producto['stock']} unidades de {producto['nombre']}.", "error")
            return
            
        item_existente = next((item for item in self.controller.carrito if item["producto"]["codigo"] == producto["codigo"]), None)
        if item_existente:
            item_existente["cantidad"] += cant
            item_existente["total"] = item_existente["cantidad"] * item_existente["producto"]["precio"]
        else:
            self.controller.carrito.append({
                "producto": producto,
                "cantidad": cant,
                "total": cant * producto["precio"]
            })
            
        # Reproducir sonido de escaneo (Beep de alta frecuencia y corta duración)
        try:
            import winsound
            winsound.Beep(2000, 150)  # 2000 Hz por 150 ms (sonido tipo scanner de código de barras)
        except Exception as e:
            print(f"[SGMVC] No se pudo reproducir el sonido: {e}")
            
        self.entry_buscar_prod.delete(0, 'end')
        self.entry_cant.delete(0, 'end')
        self.entry_cant.insert(0, "1")
        self.actualizar_carrito_ui()

    def agregar_al_carrito_desde_teclado(self, _event=None):
        """Agrega el producto al presionar Enter en el campo de búsqueda."""
        self.agregar_al_carrito()
        return "break"

    def actualizar_carrito_ui(self):
        for item in self.tree_carrito.get_children():
            self.tree_carrito.delete(item)
            
        subtotal = 0.0
        for item in self.controller.carrito:
            p = item["producto"]
            subtotal += item["total"]
            self.tree_carrito.insert("", "end", values=(p["codigo"], p["nombre"], item["cantidad"], f"${p['precio']:.2f}", f"${item['total']:.2f}"))
            
        subtotal_con_desc = max(0, subtotal - self.controller.descuento_actual)
        iva = subtotal_con_desc * 0.15 
        total = subtotal_con_desc + iva
        
        self.lbl_subtotal.configure(text=f"Subtotal: ${subtotal:.2f}")
        self.lbl_descuento.configure(text=f"Descuento: ${self.controller.descuento_actual:.2f}")
        self.lbl_iva.configure(text=f"IVA (15%): ${iva:.2f}")
        self.lbl_total_pagar.configure(text=f"Total a Pagar: ${total:.2f}")
        
        self.controller.total_actual = total
        self.controller.costo_actual = sum(item["cantidad"] * item["producto"]["costo"] for item in self.controller.carrito)

    def confirmar_venta(self):
        if not self.controller.carrito:
            self.controller.mostrar_alerta_temporal(self.lbl_alerta_pos, "Error: El carrito está vacío.", "error")
            return
            
        cliente_str = self.combo_cliente.get()
        cliente_cedula = cliente_str.split(" - ")[0] if " - " in cliente_str else "9999999999"
        cliente_nombre = cliente_str.split(" - ")[1] if " - " in cliente_str else "Consumidor Final"

        items_factura = [
            {
                "codigo": item["producto"]["codigo"],
                "nombre": item["producto"]["nombre"],
                "cantidad": item["cantidad"],
                "precio": item["producto"]["precio"],
                "total": item["total"],
            }
            for item in self.controller.carrito
        ]
        subtotal_factura = sum(item["total"] for item in items_factura)
        descuento_factura = self.controller.descuento_actual
        iva_factura = max(0, subtotal_factura - descuento_factura) * 0.15
        total_factura = max(0, subtotal_factura - descuento_factura) + iva_factura
        fecha_factura = datetime.now()
        
        for item in self.controller.carrito:
            item["producto"]["stock"] -= item["cantidad"]
            
        num_comprobante = f"FAC-001-{(len(self.controller.historial_ventas) + 1):05d}"
        
        nueva_venta = {
            "numero": num_comprobante,
            "fecha": fecha_factura.strftime("%Y-%m-%d"),
            "cliente": cliente_nombre,
            "cajero": self.controller.cajero_actual,
            "total": self.controller.total_actual,
            "estado": "Pagada",
            "costo": self.controller.costo_actual
        }
        self.controller.historial_ventas.append(nueva_venta)
        
        self.controller.carrito.clear()
        self.controller.descuento_actual = 0.0
        self.actualizar_carrito_ui()
        
        self.controller.actualizar_vistas_post_venta()
        self.mostrar_factura(
            nueva_venta,
            items_factura,
            cliente_cedula,
            fecha_factura,
            subtotal_factura,
            descuento_factura,
            iva_factura,
            total_factura,
        )

    def mostrar_factura(
        self,
        venta,
        items,
        cliente_cedula,
        fecha,
        subtotal,
        descuento,
        iva,
        total,
    ):
        """Muestra el comprobante de la venta con formato de factura."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Factura {venta['numero']}")
        dialog.geometry("680x720")
        dialog.minsize(620, 650)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        factura = ctk.CTkFrame(dialog, fg_color="#F8F9FA", corner_radius=0)
        factura.pack(fill="both", expand=True, padx=18, pady=18)

        encabezado = ctk.CTkFrame(factura, fg_color="#1F2933", corner_radius=0)
        encabezado.pack(fill="x")
        ctk.CTkLabel(
            encabezado,
            text="VÍVERES EL CARRIZAL",
            font=("Roboto", 24, "bold"),
            text_color="white",
        ).pack(pady=(18, 2))
        ctk.CTkLabel(
            encabezado,
            text="FACTURA / COMPROBANTE DE VENTA",
            font=("Roboto", 13, "bold"),
            text_color="#8BE28B",
        ).pack(pady=(0, 18))

        datos = ctk.CTkFrame(factura, fg_color="#E9ECEF", corner_radius=0)
        datos.pack(fill="x", pady=(12, 8), padx=12)
        datos.grid_columnconfigure(1, weight=1)
        datos.grid_columnconfigure(3, weight=1)
        campos = [
            ("N. comprobante", venta["numero"]),
            ("Fecha", fecha.strftime("%d/%m/%Y %H:%M")),
            ("Cliente", venta["cliente"]),
            ("Cédula/RUC", cliente_cedula),
            ("Cajero", venta["cajero"]),
            ("Pago", self.combo_pago.get()),
        ]
        for indice, (etiqueta, valor) in enumerate(campos):
            fila = indice // 2
            columna = (indice % 2) * 2
            ctk.CTkLabel(
                datos,
                text=f"{etiqueta}:",
                font=("Roboto", 11, "bold"),
                text_color="#343A40",
            ).grid(row=fila, column=columna, padx=(12, 4), pady=7, sticky="e")
            ctk.CTkLabel(
                datos,
                text=valor,
                font=("Roboto", 11),
                text_color="#343A40",
                anchor="w",
            ).grid(row=fila, column=columna + 1, padx=(0, 12), pady=7, sticky="ew")

        detalle = ctk.CTkFrame(factura, fg_color="white", corner_radius=0)
        detalle.pack(fill="both", expand=True, padx=12, pady=8)
        detalle.grid_columnconfigure(1, weight=1)
        encabezados = [(0, "Código", "w"), (1, "Descripción", "w"), (2, "Cant.", "e"), (3, "P. unitario", "e"), (4, "Importe", "e")]
        for columna, texto, ancla in encabezados:
            ctk.CTkLabel(
                detalle,
                text=texto,
                font=("Roboto", 11, "bold"),
                text_color="#FFFFFF",
                fg_color="#2F855A",
                anchor=ancla,
            ).grid(row=0, column=columna, padx=1, pady=1, sticky="ew")

        for fila, item in enumerate(items, start=1):
            valores = (
                item["codigo"],
                item["nombre"],
                str(item["cantidad"]),
                f"${item['precio']:.2f}",
                f"${item['total']:.2f}",
            )
            for columna, valor in enumerate(valores):
                ctk.CTkLabel(
                    detalle,
                    text=valor,
                    text_color="#343A40",
                    anchor="w" if columna in (0, 1) else "e",
                ).grid(row=fila, column=columna, padx=8, pady=6, sticky="ew")

        totales = ctk.CTkFrame(factura, fg_color="#E9ECEF", corner_radius=0)
        totales.pack(fill="x", padx=12, pady=(8, 12))
        for fila, (etiqueta, valor, color, fuente) in enumerate([
            ("Subtotal", subtotal, "#343A40", ("Roboto", 12)),
            ("Descuento", descuento, "#2F855A", ("Roboto", 12)),
            ("IVA 15%", iva, "#343A40", ("Roboto", 12)),
            ("TOTAL A PAGAR", total, "#1F2933", ("Roboto", 18, "bold")),
        ]):
            ctk.CTkLabel(
                totales,
                text=f"{etiqueta}:",
                font=fuente,
                text_color=color,
            ).grid(row=fila, column=0, padx=20, pady=4, sticky="e")
            ctk.CTkLabel(
                totales,
                text=f"${valor:.2f}",
                font=fuente,
                text_color=color,
            ).grid(row=fila, column=1, padx=20, pady=4, sticky="e")

        ctk.CTkLabel(
            factura,
            text="Gracias por su compra",
            font=("Roboto", 11, "italic"),
            text_color="#6C757D",
        ).pack(pady=(0, 8))
        ctk.CTkButton(dialog, text="Cerrar factura", command=dialog.destroy, width=140).pack(pady=(0, 12))

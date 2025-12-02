import customtkinter as ctk
import numpy as np

class OperacionesMatricesFrame(ctk.CTkFrame):
    def __init__(self, master, menu_command=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.menu_command = menu_command
        
        # --- Configuración de Layout y Adaptabilidad ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1) 

        # --- Fila 0: Título y Botón de Menú ---
        ctk.CTkLabel(self, text="🧮 Operaciones con Matrices y Vectores (N x M)", 
                     font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        if self.menu_command:
            ctk.CTkButton(self, text="🏠 Menú Principal", command=lambda: self.menu_command("dashboard")).grid(
                row=0, column=0, padx=20, pady=10, sticky="e"
            )
        
        # --- Frame Principal de Entradas y Controles (Fila 1) ---
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.controls_frame.grid_columnconfigure(0, weight=1)
        self.controls_frame.grid_columnconfigure(1, weight=1)

        # --- Sub-Frame Matriz A (Columna 0) ---
        frame_a_data = self._create_matrix_control_frame(self.controls_frame, "Matriz A:", 0)
        self.matrix_frame_a = frame_a_data['matrix_frame']
        self.scalar_entry_a = frame_a_data['scalar_entry'] 
        self.entries_a = []
        self.mat_a_dims = (2, 2)
        
        # --- Sub-Frame Matriz B (Columna 1) ---
        frame_b_data = self._create_matrix_control_frame(self.controls_frame, "Matriz B (Opcional):", 1)
        self.matrix_frame_b = frame_b_data['matrix_frame']
        self.scalar_entry_b = frame_b_data['scalar_entry'] 
        self.entries_b = []
        self.mat_b_dims = (2, 2)
        
        self.generar_celdas(self.matrix_frame_a, self.entries_a, 2, 2, "A")
        self.generar_celdas(self.matrix_frame_b, self.entries_b, 2, 2, "B")
        '''
        # --- Textbox de Entrada Rápida (Fila 2) ---
        self.quick_input_frame = ctk.CTkFrame(self)
        self.quick_input_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.quick_input_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self.quick_input_frame, text="Entrada Rápida (Filas con ';', Columnas con ' '):").pack(pady=5)
        self.quick_textbox = ctk.CTkTextbox(self.quick_input_frame, height=50)
        self.quick_textbox.insert("1.0", "Ej: 1 2; 3 4")
        self.quick_textbox.pack(fill="x", padx=10, pady=5)
        
        quick_button_frame = ctk.CTkFrame(self.quick_input_frame, fg_color="transparent")
        quick_button_frame.pack(pady=5)
        '''
        #ctk.CTkButton(quick_button_frame, text="Paste & Fill Matriz A", command=lambda: self.parsear_y_llenar_matriz("A")).pack(side="left", padx=10)
        #ctk.CTkButton(quick_button_frame, text="Paste & Fill Matriz B", command=lambda: self.parsear_y_llenar_matriz("B")).pack(side="left", padx=10)
        # ----------------------------------------------------

        # --- Botones de Operaciones (Fila 3) ---
        self.ops_frame = ctk.CTkFrame(self)
        self.ops_frame.grid(row=3, column=0, padx=20, pady=10, sticky="w") 

        # Operación Combinada de Suma/Resta con Escalares
        ctk.CTkButton(self.ops_frame, text="k₁A + k₂B (Suma)", command=lambda: self.operate("Suma Combinada")).pack(side="left", padx=5)
        ctk.CTkButton(self.ops_frame, text="k₁A - k₂B (Resta)", command=lambda: self.operate("Resta Combinada")).pack(side="left", padx=5)
        
        # Multiplicación y Operaciones Unarias Clásicas (Matriz A)
        ctk.CTkButton(self.ops_frame, text="A × B", command=lambda: self.operate("Multiplicacion")).pack(side="left", padx=(15, 5))
        ctk.CTkButton(self.ops_frame, text="Transpuesta de A", command=lambda: self.operate("Transpuesta A")).pack(side="left", padx=5)
        ctk.CTkButton(self.ops_frame, text="Inversa de A", command=lambda: self.operate("Inversa A")).pack(side="left", padx=5)
        ctk.CTkButton(self.ops_frame, text="Dependencia Lineal", command=lambda: self.operate("Dependencia")).pack(side="left", padx=5)
        
        # Botones unarios de B y Matriz Identidad/Leontief
        ctk.CTkButton(self.ops_frame, text="Transpuesta de B", command=lambda: self.operate("Transpuesta B")).pack(side="left", padx=(15, 5))
        ctk.CTkButton(self.ops_frame, text="Inversa de B", command=lambda: self.operate("Inversa B")).pack(side="left", padx=5)
        #ctk.CTkButton(self.ops_frame, text="Identidad (A)", command=lambda: self.operate("Identidad A")).pack(side="left", padx=(15, 5))
        
        # --- MODELO LEONTIEF ---
        ctk.CTkButton(self.ops_frame, text="Leontief (A, B)", command=lambda: self.operate("Leontief")).pack(side="left", padx=(15, 5))

        # --- Área de Resultados (Fila 4) ---
        ctk.CTkLabel(self, text="🔍 Pasos y Resultado:", font=ctk.CTkFont(weight="bold")).grid(row=4, column=0, padx=20, pady=5, sticky="w")
        self.steps_textbox = ctk.CTkTextbox(self, width=800, height=350)
        self.steps_textbox.grid(row=5, column=0, padx=20, pady=10, sticky="nsew")

    def _create_matrix_control_frame(self, parent_frame, label_text, col):
        """Crea el contenedor con inputs de filas/columnas, el campo de escalar local y los botones unarios."""
        main_frame = ctk.CTkFrame(parent_frame)
        main_frame.grid(row=0, column=col, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(main_frame, text=label_text, font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=4, padx=5, pady=5, sticky="w")

        # Controles de Dimensión
        ctk.CTkLabel(main_frame, text="Filas (m):").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        rows_entry = ctk.CTkEntry(main_frame, width=40)
        rows_entry.insert(0, "2")
        rows_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")
        
        ctk.CTkLabel(main_frame, text="Cols (n):").grid(row=1, column=2, padx=5, pady=2, sticky="w")
        cols_entry = ctk.CTkEntry(main_frame, width=40)
        cols_entry.insert(0, "2")
        cols_entry.grid(row=1, column=3, padx=5, pady=2, sticky="w")
        
        # Botón Generar
        btn = ctk.CTkButton(main_frame, text="Generar", command=lambda: self._trigger_generate(rows_entry, cols_entry, main_frame, col))
        btn.grid(row=2, column=0, columnspan=4, padx=5, pady=5, sticky="ew")

        # Frame para las celdas de la matriz
        matrix_frame = ctk.CTkFrame(main_frame)
        matrix_frame.grid(row=3, column=0, columnspan=4, padx=5, pady=5)
        
        # --- CAMPO DE ESCALAR LOCAL (Fila 4) ---
        scalar_sub_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        scalar_sub_frame.grid(row=4, column=0, columnspan=4, padx=5, pady=(10, 5), sticky="w")
        
        ctk.CTkLabel(scalar_sub_frame, text="Escalar (k):").pack(side="left", padx=5)
        scalar_entry = ctk.CTkEntry(scalar_sub_frame, width=80)
        scalar_entry.insert(0, "1") 
        scalar_entry.pack(side="left", padx=5)
        # ----------------------------
        
        # --- BOTONES DE OPERACIÓN UNARIA LOCAL (Fila 5) ---
        op_unaria_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        op_unaria_frame.grid(row=5, column=0, columnspan=4, padx=5, pady=5, sticky="w")
        
        mat_id = "A" if col == 0 else "B"

        ctk.CTkButton(op_unaria_frame, text=f"k + {mat_id}", command=lambda: self.operate(f"Escalar Suma {mat_id}")).pack(side="left", padx=5) 
        ctk.CTkButton(op_unaria_frame, text=f"k × {mat_id}", command=lambda: self.operate(f"Escalar Multi {mat_id}")).pack(side="left", padx=5)
        ctk.CTkButton(op_unaria_frame, text=f"k - {mat_id}", command=lambda: self.operate(f"Escalar Resta {mat_id}")).pack(side="left", padx=5)

        return {'main_frame': main_frame, 'matrix_frame': matrix_frame, 'rows_entry': rows_entry, 'cols_entry': cols_entry, 'col_index': col, 'scalar_entry': scalar_entry}

    def _trigger_generate(self, rows_entry, cols_entry, main_frame, col_index):
        """Función de callback para el botón Generar."""
        try:
            rows = int(rows_entry.get())
            cols = int(cols_entry.get())
            
            if rows < 1 or cols < 1 or rows > 6 or cols > 6:
                raise ValueError("Filas/Cols debe estar entre 1 y 6.")
                
            matrix_frame = [w for w in main_frame.winfo_children() if w.grid_info().get('row') == 3][0]

            if col_index == 0:
                self.mat_a_dims = (rows, cols)
                self.generar_celdas(matrix_frame, self.entries_a, rows, cols, "A")
            else:
                self.mat_b_dims = (rows, cols)
                self.generar_celdas(matrix_frame, self.entries_b, rows, cols, "B")
                
        except ValueError as e:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"❌ Error de dimensión o valor: {e}")
        except IndexError:
             self.steps_textbox.insert("end", f"❌ Error interno: No se encontró el frame de la matriz.")

    def generar_celdas(self, matrix_frame, entries_list, rows, cols, mat_name):
        """Limpia el frame de una matriz y crea celdas de entrada."""
        for widget in matrix_frame.winfo_children():
            widget.destroy()
        entries_list.clear() 
        
        for i in range(rows):
            row_entries = []
            for j in range(cols):
                entry = ctk.CTkEntry(matrix_frame, width=40, justify='center')
                entry.insert(0, "0")
                entry.grid(row=i, column=j, padx=1, pady=1)
                row_entries.append(entry)
            entries_list.append(row_entries)
            
    def parsear_y_llenar_matriz(self, matrix_id):
        """Lee el texto del quick_textbox y llena la matriz A o B."""
        
        text_data = self.quick_textbox.get("1.0", "end-1c").strip()
        if not text_data:
            self.steps_textbox.insert("end", "Advertencia: El campo de entrada rápida está vacío.\n")
            return

        try:
            rows = [row.strip() for row in text_data.replace(',', ' ').split(';') if row.strip()]
            
            matrix_data = []
            max_cols = 0
            
            for r in rows:
                row_values = [float(val) for val in r.split() if val]
                matrix_data.append(row_values)
                if len(row_values) > max_cols:
                    max_cols = len(row_values)

            N_rows = len(matrix_data)
            M_cols = max_cols
            
            if N_rows == 0 or M_cols == 0:
                raise ValueError("No se pudieron extraer datos válidos.")

            control_frame_A = self.controls_frame.winfo_children()[0]
            control_frame_B = self.controls_frame.winfo_children()[1]
            
            if matrix_id == "A":
                target_frame = self.matrix_frame_a
                target_entries = self.entries_a
                rows_entry = control_frame_A.winfo_children()[1] 
                cols_entry = control_frame_A.winfo_children()[3] 
            else: 
                target_frame = self.matrix_frame_b
                target_entries = self.entries_b
                rows_entry = control_frame_B.winfo_children()[1] 
                cols_entry = control_frame_B.winfo_children()[3] 

            rows_entry.delete(0, "end"); rows_entry.insert(0, str(N_rows))
            cols_entry.delete(0, "end"); cols_entry.insert(0, str(M_cols))
            self.generar_celdas(target_frame, target_entries, N_rows, M_cols, matrix_id)


            for i in range(N_rows):
                for j in range(M_cols):
                    value = matrix_data[i][j] if j < len(matrix_data[i]) else 0.0 
                    target_entries[i][j].delete(0, "end")
                    target_entries[i][j].insert(0, str(value))
            
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"✅ Matriz {matrix_id} llenada: {N_rows}x{M_cols}.")

        except ValueError as ve:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"❌ Error de parsing/valor: {ve}. Asegúrese de usar solo números y ' ' o ';'.")
        except Exception as e:
            self.steps_textbox.delete("1.0", "end")
            self.steps_textbox.insert("end", f"❌ Error inesperado: {type(e).__name__}: {e}")

    def _parse_matrix(self, entries_list):
        """Lee los valores de las celdas de una matriz específica y forma la matriz NumPy."""
        if not entries_list:
            return None
        
        matrix_data = []
        try:
            for row in entries_list:
                row_data = [float(entry.get()) for entry in row]
                matrix_data.append(row_data)
            return np.array(matrix_data)
        except ValueError:
            raise ValueError("Todos los campos de la matriz deben contener números válidos.")

    def _ejecutar_gauss_jordan_inversa(self, M):
        """Implementa el cálculo de la inversa [M | I] -> [I | M⁻¹] paso a paso."""
        N = M.shape[0]
        if N != M:
            raise ValueError("La matriz debe ser cuadrada para calcular la inversa.")
            
        I = np.identity(N)
        M_aug = np.hstack((M, I)).astype(float)
        M_copy = M_aug.copy()
        steps = []
        
        steps.append("\n--- INVERSA POR GAUSS-JORDAN: [M | I] -> [I | M⁻¹] ---\n")
        steps.append(f"Matriz Aumentada Inicial:\n{np.array2string(M_aug, precision=4)}\n")

        # FASE 1 & 2: Reducción Total (Hacer I en el lado izquierdo)
        for i in range(N):
            # 1. Pivoteo
            max_row = i
            for k in range(i + 1, N):
                if abs(M_copy[k, i]) > abs(M_copy[max_row, i]):
                    max_row = k
            if max_row != i:
                M_copy[[i, max_row]] = M_copy[[max_row, i]]
                steps.append(f"Paso {len(steps)+1}: Intercambio R{i+1} <-> R{max_row+1} (Pivoteo)\n{np.array2string(M_copy, precision=4)}\n")

            if abs(M_copy[i, i]) < 1e-9:
                raise np.linalg.LinAlgError("Matriz Singular")

            # 2. Normalización del Pivote (Hacer M[i, i] = 1)
            pivot = M_copy[i, i]
            if abs(pivot - 1.0) > 1e-9:
                M_copy[i, :] = M_copy[i, :] / pivot
                steps.append(f"Paso {len(steps)+1}: Normalización R{i+1} = R{i+1} / {pivot:.4f}\n{np.array2string(M_copy, precision=4)}\n")
            
            # 3. Eliminación (Hacer ceros arriba y abajo del pivote)
            for k in range(N):
                if k != i:
                    factor = M_copy[k, i]
                    M_copy[k, :] -= factor * M_copy[i, :]
                    steps.append(f"Paso {len(steps)+1}: Eliminación R{k+1} = R{k+1} - ({factor:.4f})R{i+1}\n{np.array2string(M_copy, precision=4)}\n")

        # 4. Extraer la Matriz Inversa (lado derecho)
        A_inv = M_copy[:, N:]
        return steps, A_inv

    def operate(self, op):
        """Ejecuta la operación matricial seleccionada y muestra el resultado paso a paso."""
        self.steps_textbox.delete("1.0", "end")
        
        try:
            A = self._parse_matrix(self.entries_a)
            B = self._parse_matrix(self.entries_b)
            
            scalar_a = float(self.scalar_entry_a.get())
            scalar_b = float(self.scalar_entry_b.get())

            if op not in ["Dependencia", "Transpuesta A", "Inversa A", "Transpuesta B", "Inversa B", "Identidad A", "Leontief"] and A is None: 
                raise ValueError("Debe ingresar la Matriz A.")
            
            if op in ["Suma Combinada", "Resta Combinada", "Multiplicacion", "Escalar Suma B", "Escalar Multi B", "Escalar Resta B", "Transpuesta B", "Inversa B", "Leontief"] and B is None:
                raise ValueError(f"La operación {op} requiere que la Matriz B sea ingresada.")
            

            self.steps_textbox.insert("end", f"--- OPERACIÓN: {op} ---\n\n")
            
            # --- Lógica de Operaciones ---
            
            if op in ["Suma Combinada", "Resta Combinada"]:
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}) [k₁={scalar_a}]:\n{A}\n")
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}) [k₂={scalar_b}]:\n{B}\n")

                if A.shape != B.shape: 
                    raise ValueError(f"Las matrices deben tener las mismas dimensiones para sumarse/restarse. A es {A.shape}, B es {B.shape}")
                
                R_A = scalar_a * A
                R_B = scalar_b * B
                
                self.steps_textbox.insert("end", f"1. Calcular R₁ = k₁A:\n{R_A}\n")
                self.steps_textbox.insert("end", f"2. Calcular R₂ = k₂B:\n{R_B}\n")

                if op == "Suma Combinada":
                    R = R_A + R_B
                    op_symbol = '+'
                else: 
                    R = R_A - R_B
                    op_symbol = '-'
                
                self.steps_textbox.insert("end", f"3. Calcular R = R₁ {op_symbol} R₂.\n")
                self.steps_textbox.insert("end", f"✅ Resultado ({scalar_a}A {op_symbol} {scalar_b}B):\n{R}\n")


            elif op == "Multiplicacion":
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}):\n{A}\n")
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}):\n{B}\n")
                
                if A.shape[1] != B.shape[0]: 
                    raise ValueError(f"Columnas de A ({A.shape[1]}) deben ser igual a Filas de B ({B.shape[0]})")
                
                R = np.dot(A, B)
                self.steps_textbox.insert("end", f"Paso: R = A × B (Producto Punto).\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")

            # --- OPERACIONES UNARIAS CON ESCALAR ---
            
            elif op == "Escalar Suma A":
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}) [k={scalar_a}]:\n{A}\n")
                R = scalar_a + A 
                self.steps_textbox.insert("end", f"Paso: R = k + A. Cada elemento de A se suma al escalar {scalar_a}.\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")

            elif op == "Escalar Suma B":
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}) [k={scalar_b}]:\n{B}\n")
                R = scalar_b + B 
                self.steps_textbox.insert("end", f"Paso: R = k + B. Cada elemento de B se suma al escalar {scalar_b}.\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")

            elif op == "Escalar Multi A":
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}) [k={scalar_a}]:\n{A}\n")
                R = A * scalar_a
                self.steps_textbox.insert("end", f"Paso: R = k × A. Cada elemento de A se multiplica por {scalar_a}.\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")

            elif op == "Escalar Multi B":
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}) [k={scalar_b}]:\n{B}\n")
                R = B * scalar_b
                self.steps_textbox.insert("end", f"Paso: R = k × B. Cada elemento de B se multiplica por {scalar_b}.\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")
                
            elif op == "Escalar Resta A":
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}) [k={scalar_a}]:\n{A}\n")
                R = scalar_a - A 
                self.steps_textbox.insert("end", f"Paso: R = k - A. Cada elemento de A se resta del escalar {scalar_a}.\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")

            elif op == "Escalar Resta B":
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}) [k={scalar_b}]:\n{B}\n")
                R = scalar_b - B 
                self.steps_textbox.insert("end", f"Paso: R = k - B. Cada elemento de B se resta del escalar {scalar_b}.\n")
                self.steps_textbox.insert("end", f"✅ Resultado:\n{R}\n")
                
            # --- OPERACIONES UNARIAS CLÁSICAS ---

            elif op == "Transpuesta A":
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}):\n{A}\n")
                R = np.transpose(A)
                self.steps_textbox.insert("end", f"Paso: R = Aᵀ. Las filas de A se convierten en columnas.\n")
                self.steps_textbox.insert("end", f"✅ Resultado (Aᵀ):\n{R}\n")
                
            elif op == "Transpuesta B": 
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}):\n{B}\n")
                R = np.transpose(B)
                self.steps_textbox.insert("end", f"Paso: R = Bᵀ. Las filas de B se convierten en columnas.\n")
                self.steps_textbox.insert("end", f"✅ Resultado (Bᵀ):\n{R}\n")

            elif op == "Inversa A":
                self.steps_textbox.insert("end", f"Matriz A ({A.shape[0]}x{A.shape[1]}):\n{A}\n")
                steps, R = self._ejecutar_gauss_jordan_inversa(A)
                self.steps_textbox.insert("end", "\n".join(steps))
                self.steps_textbox.insert("end", f"\n✅ Resultado Final (A⁻¹):\n{R}\n")

            elif op == "Inversa B": 
                self.steps_textbox.insert("end", f"Matriz B ({B.shape[0]}x{B.shape[1]}):\n{B}\n")
                steps, R = self._ejecutar_gauss_jordan_inversa(B)
                self.steps_textbox.insert("end", "\n".join(steps))
                self.steps_textbox.insert("end", f"\n✅ Resultado Final (B⁻¹):\n{R}\n")

            elif op == "Identidad A":
                N_dim = A.shape[0]
                R = np.identity(N_dim)
                self.steps_textbox.insert("end", f"1. Determinar la dimensión N de la matriz cuadrada A: N = {N_dim}.\n")
                self.steps_textbox.insert("end", "2. Construir la Matriz Identidad I (N x N).\n")
                self.steps_textbox.insert("end", "   Criterio: Todo elemento en la diagonal principal (i=j) es 1.\n")
                self.steps_textbox.insert("end", "   Criterio: Todo elemento fuera de la diagonal (i≠j) es 0.\n")
                self.steps_textbox.insert("end", f"\n✅ Resultado (I {N_dim}x{N_dim}):\n{R}\n")
                
            elif op == "Dependencia":
                self.steps_textbox.insert("end", f"Matriz A (Vectores/Filas):\n{A}\n")
                V = A 
                rank = np.linalg.matrix_rank(V)
                num_vectors = V.shape[0] 
                
                self.steps_textbox.insert("end", f"1. Número de vectores (n): {num_vectors}\n")
                self.steps_textbox.insert("end", f"2. Rango de la matriz (Rank): {rank}\n")
                
                if rank < num_vectors:
                    self.steps_textbox.insert("end", "\n✅ El conjunto es **LINEALMENTE DEPENDIENTE** (Rank < n).")
                else:
                    self.steps_textbox.insert("end", "\n❌ El conjunto es **LINEALMENTE INDEPENDIENTE** (Rank = n).")
            
            # --- MODELO LEONTIEF ---
            elif op == "Leontief":
                # A es la Matriz Tecnológica, B es el Vector Demanda (d).
                if B.shape[1] != 1 or A.shape[0] != A.shape[1] or A.shape[0] != B.shape[0]:
                    raise ValueError("A debe ser cuadrada (NxN) y B (demanda) debe ser Nx1.")
                
                # 1. Calcular la matriz de Leontief B_mat = (I - A)
                I = np.identity(A.shape[0])
                B_mat = I - A
                
                self.steps_textbox.insert("end", f"Matriz Tecnológica A:\n{np.array2string(A, precision=4)}\n")
                self.steps_textbox.insert("end", f"Vector Demanda d (Matriz B):\n{np.array2string(B, precision=4)}\n\n")
                
                self.steps_textbox.insert("end", f"1. Calcular la Matriz de Leontief (I - A):\n{np.array2string(B_mat, precision=4)}\n\n")

                # 2. Calcular la inversa de Leontief B⁻¹
                DetB = np.linalg.det(B_mat)
                if abs(DetB) < 1e-9:
                    raise np.linalg.LinAlgError("La matriz (I - A) es singular. El sistema no es productivo.")
                
                B_inv = np.linalg.inv(B_mat)
                self.steps_textbox.insert("end", f"2. Calcular la Inversa de Leontief (I - A)⁻¹:\n{np.array2string(B_inv, precision=4)}\n\n")

                # 3. Calcular el vector de producción x = B⁻¹d
                R = B_inv @ B
                
                self.steps_textbox.insert("end", f"3. Calcular el Vector de Producción x = (I - A)⁻¹d.\n")
                self.steps_textbox.insert("end", f"✅ Resultado Final (Vector Producción x):\n{np.array2string(R, precision=4)}\n")


        except ValueError as ve:
            self.steps_textbox.insert("end", f"❌ Error de Validación: {ve}")
        except np.linalg.LinAlgError:
            self.steps_textbox.insert("end", "❌ Error de Cálculo: La matriz es singular (Determinante ≈ 0) o no es cuadrada.")
        except Exception as e:
            self.steps_textbox.insert("end", f"❌ Error inesperado: {type(e).__name__}: {e}")

    # --- MÉTODO AUXILIAR PARA PASOS DE INVERSA (GAUSS-JORDAN) ---

    def _ejecutar_gauss_jordan_inversa(self, M):
        """Implementa el cálculo de la inversa [M | I] -> [I | M⁻¹] paso a paso."""
        N = M.shape[0]
        if N != M:
            raise ValueError("La matriz debe ser cuadrada para calcular la inversa.")
            
        I = np.identity(N)
        M_aug = np.hstack((M, I)).astype(float)
        M_copy = M_aug.copy()
        steps = []
        
        steps.append("\n--- INVERSA POR GAUSS-JORDAN: [M | I] -> [I | M⁻¹] ---\n")
        steps.append(f"Matriz Aumentada Inicial:\n{np.array2string(M_aug, precision=4)}\n")

        # FASE 1 & 2: Reducción Total (Hacer I en el lado izquierdo)
        for i in range(N):
            # 1. Pivoteo
            max_row = i
            for k in range(i + 1, N):
                if abs(M_copy[k, i]) > abs(M_copy[max_row, i]):
                    max_row = k
            if max_row != i:
                M_copy[[i, max_row]] = M_copy[[max_row, i]]
                steps.append(f"Paso {len(steps)+1}: Intercambio R{i+1} <-> R{max_row+1} (Pivoteo)\n{np.array2string(M_copy, precision=4)}\n")

            if abs(M_copy[i, i]) < 1e-9:
                raise np.linalg.LinAlgError("Matriz Singular")

            # 2. Normalización del Pivote (Hacer M[i, i] = 1)
            pivot = M_copy[i, i]
            if abs(pivot - 1.0) > 1e-9:
                M_copy[i, :] = M_copy[i, :] / pivot
                steps.append(f"Paso {len(steps)+1}: Normalización R{i+1} = R{i+1} / {pivot:.4f}\n{np.array2string(M_copy, precision=4)}\n")
            
            # 3. Eliminación (Hacer ceros arriba y abajo del pivote)
            for k in range(N):
                if k != i:
                    factor = M_copy[k, i]
                    M_copy[k, :] -= factor * M_copy[i, :]
                    steps.append(f"Paso {len(steps)+1}: Eliminación R{k+1} = R{k+1} - ({factor:.4f})R{i+1}\n{np.array2string(M_copy, precision=4)}\n")

        # 4. Extraer la Matriz Inversa (lado derecho)
        A_inv = M_copy[:, N:]
        return steps, A_inv
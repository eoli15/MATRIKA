import customtkinter as ctk
import sys 

# Importar los módulos (Asegúrate que estos archivos existan)
from sistemas_ecuaciones import SistemasEcuacionesFrame
from operaciones_matrices import OperacionesMatricesFrame
from metodos_numericos import MetodosNumericosFrame
#from calculo_avanzado import CalculoAvanzadoFrame 
from vectores import VectoresFrame

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Configuración de la Ventana Principal ---
        self.title("M A T R I K A - Álgebra Lineal y Métodos Numéricos")
        self.geometry("1100x750")
        
        # Activar el modo Fullscreen exclusivo con retraso
        self.after(100, self._activar_fullscreen) 
        
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # --- Configuración de Layout ---
        self.grid_rowconfigure(0, weight=1)    
        self.grid_columnconfigure(0, weight=1) 
        
        # --- Frame Contenedor Principal (Para las vistas) ---
        self.content_container = ctk.CTkFrame(self)
        self.content_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10) 
        self.content_container.grid_rowconfigure(0, weight=1)
        self.content_container.grid_columnconfigure(0, weight=1)

        # 1. Dashboard (Vista inicial)
        # Pasamos la función de salida (self.salir_programa) al Dashboard
        self.dashboard_frame = DashboardFrame(self.content_container, 
                                              command=self.select_frame_by_name, 
                                              exit_command=self.salir_programa) 
        
        # 2. Frames Modulares
        self.sistemas_frame = SistemasEcuacionesFrame(self.content_container, menu_command=self.select_frame_by_name)
        self.matrices_frame = OperacionesMatricesFrame(self.content_container, menu_command=self.select_frame_by_name)
        self.numericos_frame = MetodosNumericosFrame(self.content_container, menu_command=self.select_frame_by_name)
        #self.calculo_avanzado_frame = CalculoAvanzadoFrame(self.content_container, menu_command=self.select_frame_by_name)
        self.vectores_frame = VectoresFrame(self.content_container, menu_command=self.select_frame_by_name)
        
        # --- Inicialización ---
        self.current_frame = None
        self.select_frame_by_name("dashboard")

    def _activar_fullscreen(self):
        """Activa el modo de pantalla completa sin bordes ni barra de tareas."""
        try:
            self.attributes('-zoomed', True) 
        except Exception:
            self.state('zoomed') 

    def salir_programa(self):
        """Función para cerrar la aplicación."""
        self.quit()
        sys.exit()

    def select_frame_by_name(self, name):
        """Muestra el frame de contenido solicitado."""
        
        if self.current_frame:
            self.current_frame.grid_forget()

        if name == "dashboard":
            self.current_frame = self.dashboard_frame
        elif name == "sistemas":
            self.current_frame = self.sistemas_frame
        elif name == "matrices":
            self.current_frame = self.matrices_frame
        elif name == "numericos":
            self.current_frame = self.numericos_frame
       #elif name == "calculo": 
           #self.current_frame = self.calculo_avanzado_frame
        elif name == "vectores":
            self.current_frame = self.vectores_frame
        
        if self.current_frame:
            self.current_frame.grid(row=0, column=0, sticky="nsew") 


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, command, exit_command, **kwargs):
        super().__init__(master, **kwargs)
        
        # Configurar la expansión para centrar los botones
        self.grid_rowconfigure((0, 2), weight=1) 
        self.grid_columnconfigure(0, weight=1) 
        
        self.title = ctk.CTkLabel(self, text="M A T R I K A", 
                                  font=ctk.CTkFont(size=30, weight="bold"))
        self.title.grid(row=0, column=0, padx=20, pady=(50, 0), sticky="s")

        self.button_container = ctk.CTkFrame(self)
        self.button_container.grid(row=1, column=0, padx=50, pady=50, sticky="nsew")
        self.button_container.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="group1")

        button_font = ctk.CTkFont(size=18, weight="bold")
        
        # Botones de Módulos (Filas)
        self.btn_sistemas = ctk.CTkButton(self.button_container, 
                                          text="🧩\nSistemas de Ecuaciones",
                                          font=button_font, height=200, width=200,
                                          command=lambda: command("sistemas"))
        self.btn_sistemas.grid(row=0, column=0, padx=10, pady=20, sticky="nsew")

        self.btn_matrices = ctk.CTkButton(self.button_container, 
                                          text="🔳\nOperaciones Matriciales",
                                          font=button_font, height=200, width=200,
                                          command=lambda: command("matrices"))
        self.btn_matrices.grid(row=0, column=1, padx=10, pady=20, sticky="nsew")

        self.btn_numericos = ctk.CTkButton(self.button_container, 
                                           text="🧪\nMétodos Numéricos",
                                           font=button_font, height=200, width=200,
                                           command=lambda: command("numericos"))
        self.btn_numericos.grid(row=0, column=2, padx=10, pady=20, sticky="nsew")
        
        self.btn_calculo = ctk.CTkButton(self.button_container, 
                                         text="🧠\nVectores",
                                         font=button_font, height=200, width=200,
                                         command=lambda: command("vectores"))
        self.btn_calculo.grid(row=0, column=3, padx=10, pady=20, sticky="nsew")

        # --- Botón de Salida (Posición inferior del Dashboard) ---
        ctk.CTkButton(self, 
                      text="❌ Salir del Programa", 
                      command=exit_command, 
                      width=200,
                      fg_color=("gray75", "red")).grid(row=2, column=0, pady=(0, 20), sticky="n")


if __name__ == "__main__":
    app = App()
    app.mainloop()
# main.py
import sys
try:
    import customtkinter as ctk
except ModuleNotFoundError:
    print("Error: missing dependency 'customtkinter'.\nInstall it with:\n\n  python -m pip install customtkinter\n\nIf you use a specific Python executable, run it instead, for example:\n\n  C:\\path\\to\\your\\python.exe -m pip install customtkinter\n")
    sys.exit(1)

from database import init_db
from admin import show_admin

# Global visual properties setup
ctk.set_appearance_mode("light")

class BeauteApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Enforce local backend sqlite database definitions table setups
        init_db()
        
        self.title("BEAUTÉ SHOP - Admin System")
        self.geometry("1000x750")
        self.configure(fg_color="#FFF9F9")
        
        # Center window on screen
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

        # Main container with gradient effect
        main_container = ctk.CTkFrame(self, fg_color="#FFF9F9")
        main_container.pack(fill="both", expand=True, padx=0, pady=0)

        # Top decorative header
        header = ctk.CTkFrame(main_container, fg_color="#5D101D", height=80, corner_radius=0)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="✨ BEAUTÉ SHOP ✨", font=("Georgia", 48, "bold"), text_color="#FFFFFF").pack(pady=(10, 0))
        ctk.CTkLabel(header, text="PREMIUM LASH & NAILS STUDIO", font=("Arial", 14), text_color="#F9EAEA").pack(pady=(0, 10))

        # Content container
        content_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=40, pady=60)

        # Tagline
        ctk.CTkLabel(content_frame, text="Welcome to Your Admin Dashboard", 
                    font=("Arial", 20, "bold"), text_color="#5D101D").pack(pady=(0, 20))
        
        ctk.CTkLabel(content_frame, text="Manage appointments, track payments, and organize your business effortlessly.", 
                    font=("Arial", 13), text_color="#888888").pack(pady=(0, 50))

        # Main button with hover effect
        btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_frame.pack(fill="x", expand=True)

        self.btn = ctk.CTkButton(
            btn_frame, 
            text="→ OPEN ADMIN PANEL →", 
            font=("Arial", 18, "bold"), 
            fg_color="#5D101D", 
            hover_color="#3D0A13", 
            text_color="#FFFFFF",
            height=70, 
            corner_radius=15, 
            command=self.open_admin_dashboard
        )
        self.btn.pack(pady=30, padx=40, fill="x")

        # Secondary info
        info_frame = ctk.CTkFrame(content_frame, fg_color="#F9EAEA", corner_radius=10, height=80)
        info_frame.pack(fill="x", pady=(30, 0), padx=20)
        info_frame.pack_propagate(False)
        
        ctk.CTkLabel(info_frame, text="💡 Tip: Use the admin panel to create, update, and manage all your appointments efficiently.",
                    font=("Arial", 12), text_color="#5D101D", wraplength=600).pack(pady=15, padx=20)

    def open_admin_dashboard(self):
        self.withdraw() 
        show_admin(self)

if __name__ == '__main__':
    app = BeauteApp()
    app.mainloop()
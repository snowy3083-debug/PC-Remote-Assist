
import customtkinter as ctk
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class RemoteClient(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("PC Remote Assist - CLIENT")
        self.geometry("600x450")
        self.resizable(False, False)

        self.active = False

        title = ctk.CTkLabel(
            self,
            text="ASSISTANCE À DISTANCE",
            font=("Arial", 25, "bold")
        )
        title.pack(pady=30)

        self.status = ctk.CTkLabel(
            self,
            text="● Aucune session active",
            text_color="orange",
            font=("Arial", 16)
        )
        self.status.pack(pady=15)

        description = ctk.CTkLabel(
            self,
            text="Une personne souhaite vous aider à distance.\n"
                 "Vérifiez son identité avant d'accepter.",
            font=("Arial", 14)
        )
        description.pack(pady=20)

        self.code = ctk.CTkEntry(
            self,
            placeholder_text="Code de session",
            width=280,
            height=40
        )
        self.code.pack(pady=15)

        accept = ctk.CTkButton(
            self,
            text="ACCEPTER",
            command=self.accept,
            width=220,
            height=45
        )
        accept.pack(pady=10)

        refuse = ctk.CTkButton(
            self,
            text="REFUSER / ARRÊTER",
            command=self.stop,
            fg_color="#B22222",
            hover_color="#8B0000",
            width=220,
            height=45
        )
        refuse.pack(pady=10)

    def accept(self):
        code = self.code.get().strip()

        if not code:
            messagebox.showwarning(
                "Attention",
                "Entre le code de session."
            )
            return

        confirmation = messagebox.askyesno(
            "Autorisation",
            "Autorisez-vous cette session d'assistance ?"
        )

        if confirmation:
            self.active = True
            self.status.configure(
                text="● Autorisation accordée",
                text_color="green"
            )

    def stop(self):
        self.active = False
        self.status.configure(
            text="● Session arrêtée",
            text_color="red"
        )


if __name__ == "__main__":
    app = RemoteClient()
    app.mainloop()

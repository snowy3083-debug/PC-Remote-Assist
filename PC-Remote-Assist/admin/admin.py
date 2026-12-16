
import customtkinter as ctk
import psutil
import platform
import subprocess
import datetime
from pathlib import Path
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class RemoteAssist(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("PC Remote Assist - Dashboard")
        self.geometry("1100x720")
        self.minsize(900, 600)

        self.project_dir = Path(__file__).resolve().parent.parent

        # TITRE
        header = ctk.CTkFrame(self, corner_radius=12)
        header.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            header,
            text="PC REMOTE ASSIST",
            font=("Arial", 27, "bold")
        ).pack(side="left", padx=20, pady=18)

        self.status = ctk.CTkLabel(
            header,
            text="● Diagnostic local",
            text_color="#45C878",
            font=("Arial", 14)
        )
        self.status.pack(side="right", padx=20)

        # ONGLETS
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=10)

        self.tabs.add("Dashboard")
        self.tabs.add("Processus")
        self.tabs.add("Antivirus")
        self.tabs.add("Rapports")

        self.create_dashboard()
        self.create_process_tab()
        self.create_antivirus_tab()
        self.create_reports_tab()

        self.refresh_processes()
        self.refresh_system()

    # DASHBOARD
    def create_dashboard(self):

        tab = self.tabs.tab("Dashboard")

        ctk.CTkLabel(
            tab,
            text="Tableau de bord",
            font=("Arial", 24, "bold")
        ).pack(pady=20)

        self.system_label = ctk.CTkLabel(
            tab,
            text="Chargement des informations...",
            font=("Arial", 16),
            justify="left"
        )
        self.system_label.pack(pady=20)

        self.process_count = ctk.CTkLabel(
            tab,
            text="Processus actifs : --",
            font=("Arial", 18)
        )
        self.process_count.pack(pady=15)

        ctk.CTkButton(
            tab,
            text="Actualiser le tableau de bord",
            command=self.refresh_system
        ).pack(pady=15)

    def refresh_system(self):

        system = platform.system()
        version = platform.version()
        processor = platform.processor()
        memory = psutil.virtual_memory()

        text = (
            f"Système : {system}\n"
            f"Version : {version}\n"
            f"Processeur : {processor}\n"
            f"Mémoire totale : "
            f"{round(memory.total / (1024**3), 2)} Go\n"
            f"Mémoire utilisée : {memory.percent}%"
        )

        self.system_label.configure(text=text)

        count = len(psutil.pids())
        self.process_count.configure(
            text=f"Processus actifs : {count}"
        )

    # PROCESSUS
    def create_process_tab(self):

        tab = self.tabs.tab("Processus")

        ctk.CTkLabel(
            tab,
            text="Analyse des processus",
            font=("Arial", 22, "bold")
        ).pack(pady=15)

        ctk.CTkButton(
            tab,
            text="Actualiser la liste",
            command=self.refresh_processes
        ).pack(pady=5)

        self.process_box = ctk.CTkTextbox(
            tab,
            width=850,
            height=450,
            font=("Consolas", 12)
        )
        self.process_box.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

    def refresh_processes(self):

        if not hasattr(self, "process_box"):
            return

        self.process_box.delete("1.0", "end")

        processes = []

        for proc in psutil.process_iter(
            ["pid", "name", "memory_info"]
        ):
            try:
                info = proc.info
                memory = info["memory_info"].rss / (1024**2)

                processes.append(
                    (info["pid"], info["name"] or "Inconnu", memory)
                )

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        processes.sort(key=lambda x: x[2], reverse=True)

        self.process_box.insert(
            "end",
            f"{'PID':<10}{'NOM':<38}{'MEMOIRE (MB)':>15}\n"
        )
        self.process_box.insert("end", "-" * 65 + "\n")

        for pid, name, memory in processes:
            self.process_box.insert(
                "end",
                f"{pid:<10}{name[:36]:<38}{memory:>12.2f}\n"
            )

    # ANTIVIRUS
    def create_antivirus_tab(self):

        tab = self.tabs.tab("Antivirus")

        ctk.CTkLabel(
            tab,
            text="Microsoft Defender",
            font=("Arial", 24, "bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            tab,
            text="Les analyses sont exécutées sur ce PC.",
            font=("Arial", 13)
        ).pack(pady=5)

        ctk.CTkButton(
            tab,
            text="Vérifier l'état de Defender",
            command=self.check_defender
        ).pack(pady=12)

        ctk.CTkButton(
            tab,
            text="Lancer une analyse rapide",
            command=self.quick_scan,
            fg_color="#16864A",
            hover_color="#116B3A"
        ).pack(pady=12)

        self.defender_box = ctk.CTkTextbox(
            tab,
            height=250,
            width=750
        )
        self.defender_box.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

    def check_defender(self):

        self.defender_box.delete("1.0", "end")
        self.defender_box.insert(
            "end",
            "Vérification de Microsoft Defender...\n"
        )

        command = (
            "Get-MpComputerStatus | "
            "Select-Object AMServiceEnabled, "
            "AntivirusEnabled, "
            "RealTimeProtectionEnabled | Format-List"
        )

        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile",
                 "-Command", command],
                capture_output=True,
                text=True,
                timeout=30
            )

            output = result.stdout or result.stderr

            self.defender_box.insert(
                "end",
                output if output else
                "Aucun résultat disponible."
            )

        except Exception as error:
            messagebox.showerror("Erreur", str(error))

    def quick_scan(self):

        confirmation = messagebox.askyesno(
            "Analyse antivirus",
            "Lancer une analyse rapide Microsoft Defender "
            "sur cet ordinateur ?"
        )

        if not confirmation:
            return

        try:
            subprocess.Popen(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-Command",
                    "Start-MpScan -ScanType QuickScan"
                ]
            )

            self.defender_box.insert(
                "end",
                "\nDemande d'analyse rapide envoyée à Defender.\n"
            )

        except Exception as error:
            messagebox.showerror("Erreur", str(error))

    # RAPPORTS
    def create_reports_tab(self):

        tab = self.tabs.tab("Rapports")

        ctk.CTkLabel(
            tab,
            text="Rapports de diagnostic",
            font=("Arial", 24, "bold")
        ).pack(pady=25)

        ctk.CTkLabel(
            tab,
            text="Créer un rapport contenant les informations "
                 "du système et les processus actifs."
        ).pack(pady=10)

        ctk.CTkButton(
            tab,
            text="Générer un rapport TXT",
            command=self.generate_report,
            width=260,
            height=45
        ).pack(pady=20)

        self.report_status = ctk.CTkLabel(
            tab,
            text="Aucun rapport généré."
        )
        self.report_status.pack(pady=10)

    def generate_report(self):

        filename = (
            self.project_dir /
            f"rapport_{datetime.datetime.now():%Y%m%d_%H%M%S}.txt"
        )

        try:
            with open(filename, "w", encoding="utf-8") as file:

                file.write("PC REMOTE ASSIST - RAPPORT\n")
                file.write(
                    str(datetime.datetime.now()) + "\n\n"
                )

                file.write(
                    f"Windows : {platform.platform()}\n"
                )

                file.write(
                    f"Processeur : {platform.processor()}\n"
                )

                memory = psutil.virtual_memory()

                file.write(
                    f"Mémoire : {memory.percent}% utilisée\n\n"
                )

                file.write("PROCESSUS ACTIFS\n")
                file.write("=" * 50 + "\n")

                for proc in psutil.process_iter(
                    ["pid", "name"]
                ):
                    try:
                        file.write(
                            f"PID: {proc.info['pid']} | "
                            f"Nom: {proc.info['name']}\n"
                        )
                    except (
                        psutil.NoSuchProcess,
                        psutil.AccessDenied
                    ):
                        continue

            self.report_status.configure(
                text=f"Rapport créé : {filename.name}",
                text_color="#45C878"
            )

            messagebox.showinfo(
                "Rapport terminé",
                f"Rapport enregistré ici :\n{filename}"
            )

        except Exception as error:
            messagebox.showerror("Erreur", str(error))


if __name__ == "__main__":
    app = RemoteAssist()
    app.mainloop()

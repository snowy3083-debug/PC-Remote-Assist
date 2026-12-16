
import psutil
import datetime

def scan_processes():
    results = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_info"]
    ):
        try:
            info = process.info

            memory = info["memory_info"].rss / (1024 * 1024)

            results.append({
                "pid": info["pid"],
                "name": info["name"],
                "username": info["username"],
                "memory": round(memory, 2)
            })

        except (psutil.NoSuchProcess,
                psutil.AccessDenied):
            continue

    return results


def generate_report():
    processes = scan_processes()

    filename = "rapport_analyse.txt"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("PC REMOTE ASSIST - RAPPORT\n")
        file.write(str(datetime.datetime.now()))
        file.write("\n\n")

        for process in processes:
            file.write(
                f"PID : {process['pid']}\n"
                f"Nom : {process['name']}\n"
                f"Utilisateur : {process['username']}\n"
                f"Mémoire : {process['memory']} MB\n"
                "--------------------------\n"
            )

    return filename


if __name__ == "__main__":
    processes = scan_processes()

    print("PROCESSUS DÉTECTÉS :", len(processes))

    for process in processes:
        print(
            process["pid"],
            process["name"],
            process["memory"], "MB"
        )

    print("\nRapport créé :", generate_report())

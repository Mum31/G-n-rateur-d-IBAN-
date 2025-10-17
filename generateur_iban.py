
# -- coding: utf-8 --
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import requests


# ------------------- Fonctions de calcul IBAN -------------------
def lettre_vers_chiffre(s):
    result = ""
    for c in s:
        if c.isalpha():
            result += str(ord(c.upper()) - 55)
        else:
            result += c
    return result

def calcul_cle_iban(banque, agence, compte, cle_rib):
    iban_artificiel = banque + agence + compte + cle_rib + "FR00"
    iban_numeric = lettre_vers_chiffre(iban_artificiel)

    reste = 0
    while iban_numeric:
        bloc = str(reste) + iban_numeric[:9]
        reste = int(bloc) % 97
        iban_numeric = iban_numeric[9:]

    cle_iban = 98 - reste
    return str(cle_iban).zfill(2)

def lire_rib(path):
    rib_data = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if "Code banque" in line:
                rib_data["banque"] = line.split()[-1]
            elif "Code agence" in line:
                rib_data["agence"] = line.split()[-1]
            elif "Numéro de compte" in line:
                rib_data["compte"] = line.split()[-1]
            elif "Chiffre d'indicatif national" in line:
                rib_data["cle_rib"] = line.split()[-1]
    return rib_data

# ------------------- Vérification IBAN via OpenIBAN -------------------
def verifier_iban_api(iban):
    """
    Vérifie un IBAN via l’API OpenIBAN :
    https://openiban.com/validate/IBAN?getBIC=true&validateBankCode=true
    """
    try:
        url = f"https://openiban.com/validate/{iban}?getBIC=true&validateBankCode=true"
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get("valid", False):
            bank_data = data.get("bankData", {})
            nom_banque = bank_data.get("name", "Banque inconnue")
            bic = bank_data.get("bic", "N/A")
            ville = bank_data.get("city", "")
            code_banque = bank_data.get("bankCode", "")
            return (
                f"✅ IBAN valide\n"
                f"Banque : {nom_banque}\n"
                f"BIC : {bic}\n"
                f"Ville : {ville}\n"
                f"Code banque : {code_banque}"
            )
        else:
            messages = data.get("messages", ["Aucune raison fournie."])
            msg = "\n".join(messages)
            return f"❌ IBAN invalide\nRaisons :\n{msg}"
    except Exception as e:
        return f"⚠️ Erreur lors de la vérification : {e}"

# ------------------- Interface graphique -------------------
rib_data = {}
iban_calcule = ""

def ouvrir_fichier():
    global rib_data, iban_calcule
    path = filedialog.askopenfilename(
        title="Ouvrir un fichier RIB",
        filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", ".*")]
    )
    if not path:
        return
    try:
        rib_data = lire_rib(path)
        messagebox.showinfo("Fichier chargé", "✅ Fichier RIB chargé avec succès.")
        status_var.set(f"Fichier : {path.split('/')[-1]}")
        afficher_infos_rib()
    except Exception as e:
        messagebox.showerror("Erreur", f"Impossible de lire le fichier : {e}")

def afficher_infos_rib():
    """
    Affiche les infos RIB chargées dans la zone de texte.
    """
    text_api.config(state=tk.NORMAL)
    text_api.delete("1.0", tk.END)
    for key, val in rib_data.items():
        text_api.insert(tk.END, f"{key.capitalize()} : {val}\n")
    text_api.config(state=tk.DISABLED)

def calculer_iban():
    global rib_data, iban_calcule
    if not rib_data:
        messagebox.showwarning("Attention", "Veuillez d'abord ouvrir un fichier RIB ou saisir manuellement l’IBAN.")
        return
    try:
        cle_iban = calcul_cle_iban(
            rib_data['banque'],
            rib_data['agence'],
            rib_data['compte'],
            rib_data['cle_rib']
        )
        iban_calcule = f"FR{cle_iban}{rib_data['banque']}{rib_data['agence']}{rib_data['compte']}{rib_data['cle_rib']}"
        result_var.set(iban_calcule)
        status_var.set("✅ IBAN calculé")
    except Exception as e:
        messagebox.showerror("Erreur", f"Impossible de calculer l’IBAN : {e}")

def verifier_iban():
    iban = result_var.get().strip()
    if not iban:
        messagebox.showwarning("Attention", "Veuillez d'abord saisir ou calculer un IBAN.")
        return
    result = verifier_iban_api(iban)
    text_api.config(state=tk.NORMAL)
    text_api.delete("1.0", tk.END)
    text_api.insert(tk.END, result)
    text_api.config(state=tk.DISABLED)
    status_var.set("Vérification terminée")

def copier_iban():
    iban = result_var.get()
    if iban:
        root.clipboard_clear()
        root.clipboard_append(iban)
        messagebox.showinfo("Copié", "📋 IBAN copié dans le presse-papiers.")

def saisir_manuellement():
    """
    Permet la saisie manuelle d’un IBAN sans fichier.
    """
    global rib_data
    iban_saisi = simpledialog.askstring("Saisie manuelle", "Entrez l’IBAN complet :")
    if iban_saisi:
        result_var.set(iban_saisi.strip())
        rib_data = {}  # Réinitialiser les anciens champs
        messagebox.showinfo("Saisi", "✅ IBAN saisi manuellement.")
        status_var.set("IBAN saisi manuellement")

# ------------------- Interface Tkinter -------------------
root = tk.Tk()
root.title("Calcul & Vérification IBAN (OpenIBAN)")
root.geometry("580x500")
root.resizable(False, False)
root.configure(bg="#f7f7f7")

style = ttk.Style()
style.configure("TButton", font=("Arial", 10))
style.configure("TLabel", background="#f7f7f7", font=("Arial", 10))
style.configure("Title.TLabel", font=("Arial", 14, "bold"), background="#f7f7f7")

# ----- Titre -----
ttk.Label(root, text="Générateur et Vérificateur d'IBAN (OpenIBAN)", style="Title.TLabel").pack(pady=10)

# ----- Cadre boutons -----
frame_btn = ttk.Frame(root)
frame_btn.pack(pady=10)
ttk.Button(frame_btn, text="📂 Ouvrir RIB", command=ouvrir_fichier).grid(row=0, column=0, padx=6)
ttk.Button(frame_btn, text="✍️ Saisie manuelle", command=saisir_manuellement).grid(row=0, column=1, padx=6)
ttk.Button(frame_btn, text="⚙️ Calculer IBAN", command=calculer_iban).grid(row=0, column=2, padx=6)
ttk.Button(frame_btn, text="🔍 Vérifier IBAN", command=verifier_iban).grid(row=0, column=3, padx=6)
ttk.Button(frame_btn, text="📋 Copier", command=copier_iban).grid(row=0, column=4, padx=6)

# ----- Résultat -----
ttk.Label(root, text="IBAN Calculé ou saisi :", style="TLabel").pack(pady=(15, 5))
entry_result = ttk.Entry(root, textvariable=(result_var := tk.StringVar()), width=48, font=("Courier", 11, "bold"), justify="center")
entry_result.pack(pady=5)

# ----- Zone résultat API -----
ttk.Label(root, text="Résultat / Informations :", style="TLabel").pack(pady=(15, 5))
text_api = tk.Text(root, height=10, width=68, font=("Courier", 9), bg="#ffffff", fg="#222")
text_api.pack(pady=5)
text_api.config(state=tk.DISABLED)

# ----- Barre de statut -----
status_var = tk.StringVar(value="Prêt à l’utilisation")
ttk.Label(root, textvariable=status_var, relief=tk.SUNKEN, anchor="w").pack(fill="x", side="bottom", ipady=3)

root.mainloop()

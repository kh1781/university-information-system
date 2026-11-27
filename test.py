
import os

dossier = r"C:\Users\tahar\OneDrive\Desktop\claude_projet\frontend\image"

for fichier in os.listdir(dossier):

    nom, extension = os.path.splitext(fichier)

    if extension.lower() in [".jpg", ".jpeg", ".png"]:

        nouveau_nom = "departement_" + nom + extension

        ancien = os.path.join(dossier, fichier)
        nouveau = os.path.join(dossier, nouveau_nom)

        os.rename(ancien, nouveau)

        print(f"{fichier} -> {nouveau_nom}")

print("Renommage terminé !")

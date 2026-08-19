import gmsh
from steel_profiles import CatalogueAcier

#chargement du catalogue par le package steel_profiles
catalogue = CatalogueAcier()


#L'utilisateur entre ici le profilé souhaité
profile = "IPE 240"
"""Choisir parmis les profilés suivants : 
IPE 750 X 220
IPE 600
IPE 550
IPE 500
IPE 450
IPE 400
IPE 360
IPE 330
IPE 300
IPE 270
IPE 240
IPE 220
IPE 200
IPE 180
IPE 160
IPE 140
IPE 120
IPE 100
IPE 80
HEB 1000
HEA 1000
HEB 800
HEA 800
HEB 600
HEA 600
HEB 500
HEA 500
HEB 400
HEA 400
HEB 300
HEA 300
HEB 200
HEA 200
HEB 100
HEA 100 """


#Récupération des caractéristiques du profil souhaité
mon_profil = catalogue.get_profile(profile)

# Initialisation de l'API
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 1)
gmsh.model.add(profile)

# --- Dimensions du profilé (en mm) ---
h = mon_profil.h_mm  # Hauteur totale
b = mon_profil.b_mm   # Largeur des semelles
tw = mon_profil.tw_mm    # Épaisseur de l'âme
tf = mon_profil.tf_mm    # Épaisseur des semelles
r = mon_profil.r_mm    # Rayon des congés de raccordement
L = 1000.0   # Longueur du tronçon 3D à extruder

# --- Création de la géométrie via le noyau OpenCASCADE ---
# 1. Création des trois volumes de base
semelle_inf = gmsh.model.occ.addBox(-b/2, -h/2, 0, b, tf, L)
ame = gmsh.model.occ.addBox(-tw/2, -h/2 + tf, 0, tw, h - 2*tf, L)
semelle_sup = gmsh.model.occ.addBox(-b/2, h/2 - tf, 0, b, tf, L)

# 2. Fusions booléennes pour créer un seul solide continu
fuse1, _ = gmsh.model.occ.fuse([(3, semelle_inf)], [(3, ame)])
poutre, _ = gmsh.model.occ.fuse(fuse1, [(3, semelle_sup)])
vol_tag = poutre[0][1]

# 3. Ajout des congés de raccordement
eps = 1e-3
edges_to_fillet = []
edges = gmsh.model.occ.getEntities(1) # Récupère toutes les arêtes

# Identification mathématique des 4 arêtes de jonction âme/semelles
for dim, tag in edges:
    xmin, ymin, zmin, xmax, ymax, zmax = gmsh.model.occ.getBoundingBox(1, tag)
    # Si l'arête est longitudinale (parallèle à l'axe Z)
    if abs(xmin - xmax) < eps and abs(ymin - ymax) < eps:
        # Si sa coordonnée X correspond à la face de l'âme et Y à la face interne de la semelle
        if abs(abs(xmin) - tw/2) < eps and abs(abs(ymin) - (h/2 - tf)) < eps:
            edges_to_fillet.append(tag)

if edges_to_fillet:
    gmsh.model.occ.fillet([vol_tag], edges_to_fillet, [r])

# --- Finalisation et Export ---
gmsh.model.occ.synchronize()

# Export en fichier STEP
gmsh.write(f"{profile}_3D.step")

gmsh.finalize()
print(f"Le fichier '{profile}_3D.step' a été généré avec succès !")

import pygame
import random
import math
import os

pygame.init()

BASE = os.path.dirname(os.path.abspath(__file__))

try:
    icon = pygame.image.load(os.path.join(BASE, "assets", "flappy.png"))
    pygame.display.set_icon(icon)
except Exception as e:
    print(e)

LARGEUR = 400
HAUTEUR = 600
screen = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
font = pygame.font.SysFont("monospace", 36)
font_petit = pygame.font.SysFont("monospace", 22)
font_grand = pygame.font.SysFont("monospace", 48)

oiseau_rayon = 20
LARGEUR_TUYAU = 60
ESPACE = 160
temps = 0

# ─── PAYSAGE ───────────────────────────────────────────────
PAYSAGES = [
    {"nom": "jour",   "ciel_haut": (135, 206, 235), "ciel_bas": (180, 230, 255)},
    {"nom": "brume",  "ciel_haut": (180, 180, 200), "ciel_bas": (220, 220, 230)},
    {"nom": "orage",  "ciel_haut": (50,  50,  80),  "ciel_bas": (80,  80, 110)},
    {"nom": "nuit",   "ciel_haut": (10,  10,  40),  "ciel_bas": (30,  30,  70)},
]
paysage_actuel = 0
transition = 0.0  # 0.0 = paysage actuel, 1.0 = paysage suivant

def interpoler(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def couleur_ciel(y, score):
    global paysage_actuel, transition
    idx_suivant = min(paysage_actuel + 1, len(PAYSAGES) - 1)
    p1 = PAYSAGES[paysage_actuel]
    p2 = PAYSAGES[idx_suivant]
    haut = interpoler(p1["ciel_haut"], p2["ciel_haut"], transition)
    bas  = interpoler(p1["ciel_bas"],  p2["ciel_bas"],  transition)
    ratio = y / HAUTEUR
    return interpoler(haut, bas, ratio)

# ─── UTILITAIRES ───────────────────────────────────────────
def couleur_arc_en_ciel(offset):
    r = int(127 + 127 * math.sin(offset))
    g = int(127 + 127 * math.sin(offset + 2.094))
    b = int(127 + 127 * math.sin(offset + 4.189))
    return (r, g, b)

def nouveau_tuyau():
    return {"x": LARGEUR, "hauteur": random.randint(120, 380), "passe": False}

def lire_meilleur():
    try:
        with open(os.path.join(BASE, "meilleur_flappy.txt"), "r") as f:
            return int(f.read())
    except:
        return 0

def sauvegarder(score):
    with open(os.path.join(BASE, "meilleur_flappy.txt"), "w") as f:
        f.write(str(score))

def reinitialiser():
    global paysage_actuel, transition
    paysage_actuel = 0
    transition = 0.0
    return 300.0, 0.0, 0, [nouveau_tuyau()], 0, False

# ─── NUAGES ────────────────────────────────────────────────
nuages = [
    {"x": random.randint(0, LARGEUR), "y": random.randint(40, 180),
     "taille": random.randint(30, 55), "vitesse": random.uniform(0.3, 0.7)}
    for _ in range(5)
]

# ─── PETITS OISEAUX ARRIERE-PLAN ───────────────────────────
oiseaux_bg = [
    {"x": random.randint(0, LARGEUR), "y": random.randint(60, 300),
     "vitesse": random.uniform(1.0, 2.5), "phase": random.uniform(0, 6)}
    for _ in range(6)
]

# ─── PARTICULES ────────────────────────────────────────────
particules = []

def ajouter_particules(x, y, nb=10):
    for _ in range(nb):
        particules.append({
            "x": float(x), "y": float(y),
            "vx": random.uniform(-4, 4),
            "vy": random.uniform(-5, -1),
            "duree": random.randint(15, 30),
            "max_duree": 30,
            "couleur": couleur_arc_en_ciel(random.uniform(0, 6)),
            "rayon": random.randint(3, 6),
        })

# ─── FEU D'ARTIFICE ────────────────────────────────────────
feux = []

def lancer_feu_artifice():
    for _ in range(6):
        cx = random.randint(60, LARGEUR - 60)
        cy = random.randint(80, 300)
        couleur = couleur_arc_en_ciel(random.uniform(0, 6))
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            vitesse = random.uniform(2, 6)
            feux.append({
                "x": float(cx), "y": float(cy),
                "vx": math.cos(angle) * vitesse,
                "vy": math.sin(angle) * vitesse,
                "duree": random.randint(20, 40),
                "couleur": couleur,
            })

# ─── ETOILES (nuit) ────────────────────────────────────────
etoiles = [
    {"x": random.randint(0, LARGEUR), "y": random.randint(0, HAUTEUR // 2),
     "rayon": random.uniform(0.5, 2)}
    for _ in range(60)
]

# ─── ECLAIRS (orage) ───────────────────────────────────────
eclair = None
eclair_duree = 0

# ─── INIT ──────────────────────────────────────────────────
oiseau_x = 80
oiseau_y, vitesse_y, score, tuyaux, compteur, game_over = reinitialiser()
meilleur = lire_meilleur()
feux_lances = False

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            if game_over:
                oiseau_y, vitesse_y, score, tuyaux, compteur, game_over = reinitialiser()
                particules.clear()
                feux.clear()
                feux_lances = False
            else:
                vitesse_y = -8
                ajouter_particules(oiseau_x, int(oiseau_y), 6)

    # ─── LOGIQUE ───────────────────────────────────────────
    if not game_over:
        temps += 0.05
        vitesse_y += 0.5
        oiseau_y += vitesse_y

        # Transition paysage progressive selon score
        seuil = 5
        progression = score / seuil
        paysage_actuel = min(int(progression), len(PAYSAGES) - 2)
        transition = progression - paysage_actuel
        transition = max(0.0, min(1.0, transition))

        # Tuyaux
        vitesse_tuyau = 3 + score * 0.05
        for t in tuyaux:
            t["x"] -= vitesse_tuyau

        compteur += 1
        intervalle = max(60, 90 - score * 2)
        if compteur >= intervalle:
            tuyaux.append(nouveau_tuyau())
            compteur = 0

        tuyaux = [t for t in tuyaux if t["x"] > -LARGEUR_TUYAU]

        for t in tuyaux:
            if not t["passe"] and t["x"] + LARGEUR_TUYAU < oiseau_x:
                t["passe"] = True
                score += 1
                ajouter_particules(oiseau_x, int(oiseau_y), 12)

        # Collisions
        if oiseau_y - oiseau_rayon <= 0 or oiseau_y + oiseau_rayon >= HAUTEUR - 30:
            game_over = True

        for t in tuyaux:
            haut_bas = t["hauteur"] - ESPACE // 2
            bas_haut = t["hauteur"] + ESPACE // 2
            if t["x"] < oiseau_x + oiseau_rayon < t["x"] + LARGEUR_TUYAU:
                if oiseau_y - oiseau_rayon < haut_bas or oiseau_y + oiseau_rayon > bas_haut:
                    game_over = True

        if game_over and score > meilleur:
            meilleur = score
            sauvegarder(meilleur)

        # Nuages
        for n in nuages:
            n["x"] -= n["vitesse"]
            if n["x"] < -100:
                n["x"] = LARGEUR + 40
                n["y"] = random.randint(40, 180)
                n["vitesse"] = random.uniform(0.3, 0.7)

        # Oiseaux arriere-plan
        for ob in oiseaux_bg:
            ob["x"] -= ob["vitesse"]
            ob["phase"] += 0.15
            if ob["x"] < -20:
                ob["x"] = LARGEUR + 20
                ob["y"] = random.randint(60, 300)
                ob["vitesse"] = random.uniform(1.0, 2.5)

        # Eclair orage
        if paysage_actuel >= 2 and random.randint(0, 120) == 0:
            eclair = random.randint(30, LARGEUR - 30)
            eclair_duree = 6

        if eclair_duree > 0:
            eclair_duree -= 1
        else:
            eclair = None

    else:
        # Feu d'artifice au game over
        temps += 0.05
        if not feux_lances:
            lancer_feu_artifice()
            feux_lances = True
        if random.randint(0, 30) == 0:
            lancer_feu_artifice()

    # Particules
    for p in particules:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.2
        p["duree"] -= 1
    particules[:] = [p for p in particules if p["duree"] > 0]

    # Feux d'artifice
    for f in feux:
        f["x"] += f["vx"]
        f["y"] += f["vy"]
        f["vy"] += 0.15
        f["duree"] -= 1
    feux[:] = [f for f in feux if f["duree"] > 0]

    # ─── DESSIN ────────────────────────────────────────────

    # Fond degrade dynamique
    for y in range(HAUTEUR):
        pygame.draw.line(screen, couleur_ciel(y, score), (0, y), (LARGEUR, y))

    # Etoiles si nuit
    if paysage_actuel >= 3 or (paysage_actuel == 2 and transition > 0.5):
        for e in etoiles:
            alpha = int(255 * transition) if paysage_actuel == 2 else 255
            scintille = int(200 + 55 * math.sin(temps * 3 + e["x"]))
            pygame.draw.circle(screen, (scintille, scintille, scintille),
                               (int(e["x"]), int(e["y"])), int(e["rayon"]))

    # Nuages
    nuage_couleur = interpoler((255, 255, 255), (100, 100, 120), transition if paysage_actuel >= 1 else 0)
    for n in nuages:
        pygame.draw.ellipse(screen, nuage_couleur,
                            (n["x"], n["y"], n["taille"] * 2, n["taille"]))
        pygame.draw.ellipse(screen, nuage_couleur,
                            (n["x"] + n["taille"] // 2, n["y"] - n["taille"] // 3,
                             n["taille"], n["taille"]))

    # Eclair
    if eclair:
        pygame.draw.line(screen, (255, 255, 150), (eclair, 0), (eclair + 15, 120), 3)
        pygame.draw.line(screen, (255, 255, 150), (eclair + 15, 120), (eclair - 5, 250), 3)

    # Oiseaux arriere-plan
    for ob in oiseaux_bg:
        bat = int(math.sin(ob["phase"]) * 5)
        ox, oy = int(ob["x"]), int(ob["y"])
        pygame.draw.circle(screen, (80, 50, 20), (ox, oy), 6)
        pygame.draw.line(screen, (80, 50, 20), (ox - 6, oy - bat), (ox, oy), 2)
        pygame.draw.line(screen, (80, 50, 20), (ox, oy), (ox + 6, oy - bat), 2)

    # Sol
    sol_couleur = interpoler((100, 200, 80), (40, 40, 60), min(1.0, score / 20))
    pygame.draw.rect(screen, (210, 180, 100), (0, HAUTEUR - 30, LARGEUR, 30))
    pygame.draw.rect(screen, sol_couleur, (0, HAUTEUR - 35, LARGEUR, 8))

    # Tuyaux
    for t in tuyaux:
        haut_bas = t["hauteur"] - ESPACE // 2
        bas_haut = t["hauteur"] + ESPACE // 2
        couleur_t = couleur_arc_en_ciel(temps + t["x"] * 0.01)
        pygame.draw.rect(screen, couleur_t, (t["x"], 0, LARGEUR_TUYAU, haut_bas))
        pygame.draw.rect(screen, (255, 255, 255),
                         (t["x"] + 5, 0, 6, haut_bas))
        pygame.draw.rect(screen, (30, 150, 30),
                         (t["x"] - 5, haut_bas - 20, LARGEUR_TUYAU + 10, 20))
        pygame.draw.rect(screen, couleur_t, (t["x"], bas_haut, LARGEUR_TUYAU, HAUTEUR))
        pygame.draw.rect(screen, (255, 255, 255),
                         (t["x"] + 5, bas_haut, 6, HAUTEUR - bas_haut))
        pygame.draw.rect(screen, (30, 150, 30),
                         (t["x"] - 5, bas_haut, LARGEUR_TUYAU + 10, 20))

    # Particules
    for p in particules:
        rayon = max(1, int(p["rayon"] * p["duree"] / p["max_duree"]))
        pygame.draw.circle(screen, p["couleur"], (int(p["x"]), int(p["y"])), rayon)

    # Feux d'artifice
    for f in feux:
        pygame.draw.circle(screen, f["couleur"], (int(f["x"]), int(f["y"])), 3)

    # Oiseau principal
    oiseau_surf = pygame.Surface((60, 50), pygame.SRCALPHA)
    pygame.draw.circle(oiseau_surf, (255, 220, 0), (20, 25), oiseau_rayon)
    pygame.draw.circle(oiseau_surf, (255, 180, 0), (20, 25), oiseau_rayon - 5)
    pygame.draw.circle(oiseau_surf, (0, 0, 0), (28, 18), 4)
    pygame.draw.circle(oiseau_surf, (255, 255, 255), (29, 17), 2)
    pygame.draw.polygon(oiseau_surf, (255, 140, 0),
                        [(38, 24), (52, 19), (52, 29)])
    bat_aile = int(math.sin(temps * 10) * 6)
    pygame.draw.ellipse(oiseau_surf, (255, 200, 0),
                        (8, 20 - bat_aile, 18, 10))
    angle_rot = max(-35, min(35, -vitesse_y * 3))
    oiseau_rot = pygame.transform.rotate(oiseau_surf, angle_rot)
    screen.blit(oiseau_rot, (oiseau_x - 20, int(oiseau_y) - 25))

    # HUD score
    if not game_over:
        couleur_s = couleur_arc_en_ciel(temps)
        t_score = font.render(str(score), True, couleur_s)
        pygame.draw.rect(screen, (0, 0, 0, 100),
                         (LARGEUR // 2 - 30, 20, 60, 45))
        screen.blit(t_score, (LARGEUR // 2 - t_score.get_width() // 2, 25))

        # Indicateur paysage
        noms = ["Jour", "Brume", "Orage", "Nuit"]
        nom = noms[min(paysage_actuel, 3)]
        t_paysage = font_petit.render(nom, True, (255, 255, 255))
        screen.blit(t_paysage, (10, 10))

    # Game Over
    if game_over:
        overlay = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        t1 = font_grand.render("GAME OVER", True, (220, 50, 50))
        t2 = font_petit.render(f"Score : {score}", True, (255, 255, 255))
        t3 = font_petit.render(f"Meilleur : {meilleur}", True, (255, 200, 0))
        t4 = font_petit.render("Clic ou Espace pour rejouer", True, (180, 180, 180))

        screen.blit(t1, (LARGEUR // 2 - t1.get_width() // 2, 190))
        screen.blit(t2, (LARGEUR // 2 - t2.get_width() // 2, 270))
        screen.blit(t3, (LARGEUR // 2 - t3.get_width() // 2, 305))
        screen.blit(t4, (LARGEUR // 2 - t4.get_width() // 2, 360))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

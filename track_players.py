import cv2
import pandas as pd
import os
import sys
from ultralytics import YOLO
from collections import defaultdict

print("=" * 60)
print("🚀 FOOTBALL PLAYER TRACKING - DÉMARRAGE")
print("=" * 60)

# =========================
# PATHS - CHEMIN ABSOLU
# =========================
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
print(f"📁 Racine du projet : {PROJECT_ROOT}")

INPUT_VIDEO = os.path.join(PROJECT_ROOT, "data", "input_videos", "football.mp4")
OUTPUT_VIDEO = os.path.join(PROJECT_ROOT, "data", "output_videos", "tracked_output.mp4")
CSV_OUTPUT = os.path.join(PROJECT_ROOT, "output", "player_positions.csv")
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "yolov8m.pt")

# =========================
# VÉRIFICATION DE LA VIDÉO
# =========================
print(f"\n🔍 Vérification de la vidéo...")
print(f"   Chemin : {INPUT_VIDEO}")
print(f"   Existe ? : {'✅ OUI' if os.path.exists(INPUT_VIDEO) else '❌ NON'}")

if not os.path.exists(INPUT_VIDEO):
    print(f"\n❌ ERREUR : Vidéo introuvable !")
    print(f"   Cherchée à : {INPUT_VIDEO}")
    print(f"\n📌 Vérifiez que :")
    print(f"   1. Le fichier s'appelle bien 'football.mp4'")
    print(f"   2. Il est dans : {os.path.join(PROJECT_ROOT, 'data', 'input_videos')}")
    print(f"\n📁 Contenu de data/input_videos/ :")
    videos_dir = os.path.join(PROJECT_ROOT, "data", "input_videos")
    if os.path.exists(videos_dir):
        for f in os.listdir(videos_dir):
            print(f"   - {f}")
    else:
        print(f"   Le dossier n'existe pas !")

    sys.exit(1)

# Vérifier que c'est une vidéo valide
try:
    cap_test = cv2.VideoCapture(INPUT_VIDEO)
    if not cap_test.isOpened():
        print("❌ ERREUR : Fichier vidéo corrompu ou format non supporté")
        sys.exit(1)

    frames = int(cap_test.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap_test.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap_test.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap_test.get(cv2.CAP_PROP_FPS)

    print(f"✅ Vidéo valide détectée !")
    print(f"   📏 Dimensions : {width}x{height}")
    print(f"   🎞️ FPS : {fps:.1f}")
    print(f"   🎯 Total frames : {frames}")

    cap_test.release()
except Exception as e:
    print(f"❌ Erreur lecture vidéo : {e}")
    sys.exit(1)

# =========================
# CRÉATION DES DOSSIERS
# =========================
print(f"\n📁 Création des dossiers...")
for folder in ["data/output_videos", "output", "models"]:
    folder_path = os.path.join(PROJECT_ROOT, folder)
    os.makedirs(folder_path, exist_ok=True)
    print(f"   ✅ {folder_path}")

# =========================
# CHARGEMENT DU MODÈLE YOLO
# =========================
print(f"\n🤖 Chargement du modèle YOLO...")
try:
    # Ultralytics gère automatiquement le téléchargement
    model = YOLO('yolov8m.pt')
    print("✅ Modèle YOLOv8m chargé avec succès !")

    # Sauvegarder localement
    import torch

    torch.save(model.model.state_dict(), MODEL_PATH)
    print(f"✅ Modèle sauvegardé : {MODEL_PATH}")

except Exception as e:
    print(f"❌ Erreur chargement modèle : {e}")
    print(f"\n🛠️ Tentative de téléchargement direct...")
    try:
        import urllib.request

        url = "https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8m.pt"
        print(f"   Téléchargement depuis : {url}")
        urllib.request.urlretrieve(url, MODEL_PATH)
        print(f"   ✅ Modèle téléchargé manuellement")

        # Recharger
        model = YOLO(MODEL_PATH)
        print(f"   ✅ Modèle chargé après téléchargement")
    except Exception as e2:
        print(f"❌ Échec complet : {e2}")
        sys.exit(1)

# =========================
# CONFIGURATION VIDÉO
# =========================
print(f"\n🎬 Configuration vidéo...")
cap = cv2.VideoCapture(INPUT_VIDEO)

out = cv2.VideoWriter(
    OUTPUT_VIDEO,
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)

# =========================
# STOCKAGE DES POSITIONS
# =========================
player_positions = defaultdict(list)
frame_number = 0

# =========================
# TRAITEMENT DE LA VIDÉO
# =========================
print(f"\n🚀 Démarrage du tracking...")
print(f"   (Appuyez sur 'q' pour arrêter, 'p' pour pause)")

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_number += 1

        # Affichage progression
        if frame_number % 50 == 0 or frame_number == frames:
            percent = (frame_number / frames) * 100
            print(f"   📊 Progression : {frame_number}/{frames} frames ({percent:.1f}%)")

        # Détection et suivi avec YOLO
        results = model.track(
            frame,
            persist=True,
            conf=0.5,
            iou=0.5,
            classes=[0],  # Classe "personne"
            tracker="bytetrack.yaml"
        )

        # Si des IDs sont disponibles
        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            ids = results[0].boxes.id.cpu().numpy()

            for box, pid in zip(boxes, ids):
                x1, y1, x2, y2 = map(int, box)
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)

                # Stockage des positions
                player_positions[int(pid)].append((frame_number, cx, cy))

                # Visualisation
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(
                    frame,
                    f"P{int(pid)}",
                    (x1, y1 - 8),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )
                cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

        # Affichage en direct
        cv2.imshow("Football Tracking - Appuyez sur 'q' pour quitter", frame)
        out.write(frame)

        # Contrôles
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print(f"\n⏹️ Arrêt demandé par l'utilisateur")
            break

except KeyboardInterrupt:
    print(f"\n⏹️ Traitement interrompu")
except Exception as e:
    print(f"\n❌ Erreur lors du traitement : {e}")
finally:
    # Nettoyage
    cap.release()
    out.release()
    cv2.destroyAllWindows()

# =========================
# SAUVEGARDE DES DONNÉES
# =========================
print(f"\n💾 Sauvegarde des données...")
if player_positions:
    rows = []
    for pid, points in player_positions.items():
        for frame, x, y in points:
            rows.append([pid, frame, x, y])

    df = pd.DataFrame(rows, columns=["player_id", "frame", "x", "y"])
    df.to_csv(CSV_OUTPUT, index=False)

    print(f"✅ Données sauvegardées : {CSV_OUTPUT}")
    print(f"   👥 Joueurs détectés : {len(player_positions)}")
    print(f"   📊 Points de suivi : {len(df)}")
else:
    print("⚠️ Aucune donnée de joueur à sauvegarder !")

print(f"\n✅ Vidéo générée : {OUTPUT_VIDEO}")
print(f"\n🎉 Suivi terminé avec succès !")
print(f"\n📌 Prochaine étape : python analyze_tracking.py")
print("=" * 60)
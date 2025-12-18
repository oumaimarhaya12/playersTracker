# test_video.py
import os
import cv2

print("🎬 TEST DE LA VIDÉO")
print("=" * 50)

# Plusieurs chemins possibles
possible_paths = [
    "data/input_videos/football.mp4",  # Relatif
    os.path.join(os.getcwd(), "data", "input_videos", "football.mp4"),  # Absolu depuis CWD
    os.path.join(os.path.dirname(__file__), "data", "input_videos", "football.mp4"),  # Absolu depuis script
]

print("📁 Dossier courant :", os.getcwd())
print("📁 Script location :", os.path.dirname(__file__))

for i, path in enumerate(possible_paths):
    print(f"\n🔍 Test chemin {i + 1}:")
    print(f"   {path}")
    print(f"   Existe ? : {'✅ OUI' if os.path.exists(path) else '❌ NON'}")

    if os.path.exists(path):
        try:
            cap = cv2.VideoCapture(path)
            if cap.isOpened():
                frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                cap.release()

                print(f"   ✅ VIDÉO VALIDE !")
                print(f"   📏 {width}x{height}")
                print(f"   🎞️ {fps} FPS")
                print(f"   🎯 {frames} frames")
                print(f"\n📌 Utilisez ce chemin dans track_players.py :")
                print(f"   INPUT_VIDEO = r'{path}'")
                break
            else:
                print(f"   ❌ Fichier non lisible comme vidéo")
        except Exception as e:
            print(f"   ❌ Erreur : {e}")

print("\n" + "=" * 50)
print("📁 Liste des fichiers dans data/input_videos/:")
videos_dir = os.path.join(os.path.dirname(__file__), "data", "input_videos")
if os.path.exists(videos_dir):
    files = os.listdir(videos_dir)
    if files:
        for f in files:
            print(f"   - {f}")
    else:
        print("   (dossier vide)")
else:
    print("   (dossier n'existe pas)")
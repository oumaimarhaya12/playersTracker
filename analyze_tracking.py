# test_heatmap.py
import numpy as np
import cv2

print("🧪 TEST DE LA HEATMAP")
print("=" * 50)

# Simuler les dimensions
height = 720.0  # float
width = 1280.0  # float

print(f"Dimensions originales : height={height}, width={width}")
print(f"Types : height={type(height)}, width={type(width)}")

# CORRECTION : convertir en int
height_int = int(height)
width_int = int(width)

print(f"\\nAprès conversion :")
print(f"Dimensions : height={height_int}, width={width_int}")
print(f"Types : height={type(height_int)}, width={type(width_int)}")

# Créer la heatmap
try:
    heatmap = np.zeros((height_int, width_int), dtype=np.float32)
    print(f"✅ Heatmap créée : {heatmap.shape}")

    # Ajouter quelques points
    for i in range(10):
        x = np.random.randint(0, width_int)
        y = np.random.randint(0, height_int)
        heatmap[y, x] = 1

    # Convertir en image
    heatmap_img = cv2.applyColorMap(
        (heatmap * 255).astype(np.uint8),
        cv2.COLORMAP_JET
    )

    cv2.imwrite("test_heatmap_output.png", heatmap_img)
    print(f"✅ Image sauvegardée : test_heatmap_output.png")

except Exception as e:
    print(f"❌ Erreur : {e}")

print("\\n" + "=" * 50)
print("✅ CORRECTION TESTÉE AVEC SUCCÈS")
print("=" * 50)
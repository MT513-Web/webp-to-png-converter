import os
from PIL import Image

# Apne folder ka path yahan paste karein (misal: r"C:\Users\name\Desktop\images")
# Agar "." rehne dein to yeh usi folder mein chalega jahan yeh file rakhi hai
folder_path = "."

# Agar purani .webp files delete karni hon to isay True kar dein
delete_original = False

count = 0

for root, dirs, files in os.walk(folder_path):
  for file in files:
    if file.lower().endswith(".webp"):
      webp_path = os.path.join(root, file)
      png_path = os.path.join(root, os.path.splitext(file)[0] + ".png")

      with Image.open(webp_path) as img:
        img.save(png_path, "PNG")

      if delete_original:
        os.remove(webp_path)

      count += 1
      print(f"Converted: {file}")

print(f"\nDone! Total {count} images converted to PNG.")

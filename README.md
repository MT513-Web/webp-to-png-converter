# Bulk Image Converter

A simple, lightweight tool to convert folders of images (including nested subfolders) between **WEBP**, **PNG**, and **JPG** while keeping your original folder structure intact.

Available as both a **live web app** and a **local Python script**.

---

## Live Web App (No Setup Needed)

**[Open Bulk Image Converter](https://webp-to-png-converter-7jb3326cbjfat2zuhwrtnt.streamlit.app)**

### Features
- Upload a `.zip` folder (up to **50 MB**) with nested subfolders
- Convert `.webp`, `.png`, `.jpg`, `.jpeg`, `.bmp`, and `.tiff` images to **WEBP**, **PNG**, or **JPG**
- Preserves your exact folder structure in the downloaded `.zip`
- Option to keep non-image files (e.g., `.svg`, `.txt`, `.pdf`) as-is
- Handles transparent images safely when converting to `.jpg`

---

## Run Locally

### Option 1: Streamlit Web App
```bash
git clone https://github.com/MT513-Web/webp-to-png-converter.git
cd webp-to-png-converter
pip install -r requirements.txt
streamlit run app.py
```

### Option 2: CLI Script (`convert.py`)
For converting `.webp` files to `.png` directly on your computer without zipping:

1. Install Pillow:
   ```bash
   pip install pillow
   ```
2. Place `convert.py` inside your image folder (or update `folder_path` inside the script).
3. Run:
   ```bash
   python convert.py
   ```
import base64
import io
import os
import zipfile
import streamlit as st
from PIL import Image

ICON_PATH = "icon.png" if os.path.exists("icon.png") else None
PAGE_ICON = None
ICON_B64 = None

if ICON_PATH:
    with Image.open(ICON_PATH) as raw_icon:
        raw_icon = raw_icon.convert("RGBA")
        bbox = raw_icon.getbbox()
        if bbox:
            raw_icon = raw_icon.crop(bbox)
        PAGE_ICON = raw_icon
        buf = io.BytesIO()
        raw_icon.save(buf, format="PNG")
        ICON_B64 = base64.b64encode(buf.getvalue()).decode()

st.set_page_config(
    page_title="Bulk Image Converter",
    page_icon=PAGE_ICON,
    layout="centered",
)

MAX_SIZE_MB = 50
IMAGE_EXTS = (".webp", ".png", ".jpg", ".jpeg", ".bmp", ".tiff")

if ICON_B64:
    st.markdown(
        f"""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
            <img src="data:image/png;base64,{ICON_B64}" width="64" height="64" style="object-fit: contain;" />
            <h1 style="margin: 0; padding: 0; font-size: 2.3rem; font-weight: 700;">Bulk Image Converter</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.title("Bulk Image Converter")

st.write(
    "Upload a .zip folder of images (nested subfolders included) and convert "
    "them to WEBP, PNG, or JPG while keeping your folder structure intact."
)

target_format = st.selectbox("Output format", ["WEBP", "PNG", "JPG"], index=0)
keep_other_files = st.checkbox(
    "Keep non-image files (like .svg, .txt, .pdf) in the output zip",
    value=True,
)

ext_map = {"WEBP": ".webp", "PNG": ".png", "JPG": ".jpg"}
pillow_map = {"WEBP": "WEBP", "PNG": "PNG", "JPG": "JPEG"}

uploaded_file = st.file_uploader(
    f"Upload ZIP folder (max {MAX_SIZE_MB} MB)",
    type=["zip"],
)

if uploaded_file is not None:
    size_mb = uploaded_file.size / (1024 * 1024)

    if size_mb > MAX_SIZE_MB:
        st.error(f"File is {size_mb:.1f} MB. Please upload a zip under {MAX_SIZE_MB} MB.")
    else:
        st.info(f"Ready: {uploaded_file.name} ({size_mb:.2f} MB)")

        if st.button("Convert Folder", type="primary"):
            out_buffer = io.BytesIO()
            converted = 0
            skipped = 0
            failed = []

            out_ext = ext_map[target_format]
            pil_format = pillow_map[target_format]

            with st.spinner("Converting..."):
                try:
                    with zipfile.ZipFile(uploaded_file, "r") as zin, zipfile.ZipFile(
                        out_buffer, "w", zipfile.ZIP_DEFLATED
                    ) as zout:
                        for item in zin.infolist():
                            if item.is_dir() or item.filename.startswith("__MACOSX/"):
                                continue

                            ext = os.path.splitext(item.filename)[1].lower()

                            if ext in IMAGE_EXTS:
                                try:
                                    raw = zin.read(item.filename)
                                    with Image.open(io.BytesIO(raw)) as img:
                                        if pil_format == "JPEG" and img.mode in ("RGBA", "LA", "P"):
                                            bg = Image.new("RGB", img.size, (255, 255, 255))
                                            if img.mode == "P":
                                                img = img.convert("RGBA")
                                            bg.paste(img, mask=img.split()[-1])
                                            img = bg
                                        elif pil_format == "JPEG":
                                            img = img.convert("RGB")

                                        img_buf = io.BytesIO()
                                        img.save(img_buf, format=pil_format)

                                        new_name = os.path.splitext(item.filename)[0] + out_ext
                                        zout.writestr(new_name, img_buf.getvalue())
                                        converted += 1
                                except Exception:
                                    failed.append(item.filename)
                            else:
                                if keep_other_files:
                                    zout.writestr(item.filename, zin.read(item.filename))
                                skipped += 1

                    out_buffer.seek(0)

                    if converted > 0:
                        st.success(f"Done. Converted {converted} images to {target_format}.")
                        if skipped > 0:
                            label = "kept as-is" if keep_other_files else "skipped"
                            st.caption(f"{skipped} non-image file(s) {label}.")
                        if failed:
                            st.warning(f"Could not convert: {', '.join(failed)}")

                        base = os.path.splitext(uploaded_file.name)[0]
                        st.download_button(
                            label=f"Download {base}_{target_format.lower()}.zip",
                            data=out_buffer,
                            file_name=f"{base}_{target_format.lower()}.zip",
                            mime="application/zip",
                        )
                    else:
                        st.warning("No supported images found in that zip.")

                except zipfile.BadZipFile:
                    st.error("Invalid zip file. Please upload a proper .zip archive.")
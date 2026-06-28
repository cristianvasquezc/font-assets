#!/usr/bin/env python3
"""
Script para generar ZIPs de fuentes y el archivo fonts.json para releases
"""
import os
import json
import re
import zipfile
from pathlib import Path
from typing import Dict, List, Optional

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "release_assets"
OUTPUT_DIR.mkdir(exist_ok=True)

WEIGHT_MAP = {
    "ExtraBlack": 900,
    "Black": 900,
    "ExtraBold": 800,
    "SemiBold": 600,
    "Bold": 700,
    "Medium": 500,
    "Regular": 400,
    "Light": 300,
    "ExtraLight": 200,
    "Thin": 100,
}


def extract_weight(filename: str) -> Optional[int]:
    stem = Path(filename).stem
    for weight_name, weight_value in WEIGHT_MAP.items():
        if weight_name in stem:
            return weight_value
    return None


def is_italic(filename: str) -> bool:
    return "Italic" in Path(filename).stem


def has_weight_name(filename: str) -> bool:
    stem = Path(filename).stem
    for weight_name in WEIGHT_MAP:
        if weight_name in stem:
            return True
    return False


def detect_style(filename: str) -> tuple:
    return extract_weight(filename) or 400, is_italic(filename)


def format_font_name(folder_name: str) -> str:
    name = folder_name.replace("-", " ")
    name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', name)
    return name.strip()


def scan_fonts() -> List[Dict]:
    fonts = []

    for category_dir in ["sans", "serif"]:
        category_path = BASE_DIR / category_dir
        if not category_path.exists():
            continue

        for folder in sorted(category_path.iterdir()):
            if not folder.is_dir() or folder.name.startswith('.'):
                continue

            font_files = list(folder.glob("*.ttf"))
            if not font_files:
                continue

            family_name = format_font_name(folder.name)
            safe_name = family_name.replace(" ", "")
            is_variable = not any(has_weight_name(f.name) for f in font_files)

            if is_variable:
                style_files = {}
                for f in font_files:
                    _, italic = detect_style(f.name)
                    style_files["italic" if italic else "normal"] = f.name

                font_info = {
                    "id": family_name.lower().replace(" ", "_"),
                    "name": family_name,
                    "family": family_name,
                    "category": category_dir,
                    "type": "variable",
                    "files": style_files,
                    "weightRange": {"min": 100, "max": 900},
                    "file": f"{safe_name}.zip",
                    "size": sum(f.stat().st_size for f in font_files),
                    "dir": folder.name,
                }
            else:
                weights = {}
                for f in font_files:
                    weight, italic = detect_style(f.name)
                    style = "italic" if italic else "normal"
                    ws = str(weight)
                    if ws not in weights:
                        weights[ws] = {}
                    weights[ws][style] = f.name

                font_info = {
                    "id": family_name.lower().replace(" ", "_"),
                    "name": family_name,
                    "family": family_name,
                    "category": category_dir,
                    "type": "static",
                    "weights": dict(sorted(weights.items())),
                    "file": f"{safe_name}.zip",
                    "size": sum(f.stat().st_size for f in font_files),
                    "dir": folder.name,
                }

            fonts.append(font_info)

    return fonts


def create_font_zip(font_info: Dict) -> str:
    zip_path = OUTPUT_DIR / font_info["file"]
    category_dir = font_info["category"]
    folder_path = BASE_DIR / category_dir / font_info["dir"]

    if not folder_path.exists():
        print(f"  Carpeta no encontrada: {category_dir}/{font_info['dir']}")
        return ""

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for font_file in folder_path.glob("*.ttf"):
            zipf.write(font_file, font_file.name)

    desc = "variable" if font_info["type"] == "variable" else f"{len(font_info['weights'])} pesos"
    print(f"  Creado: {font_info['file']} ({desc})")
    return str(zip_path)


def generate_fonts_json(fonts: List[Dict], version: str = "1.0.0") -> str:
    fonts_data = {"version": version, "fonts": fonts}

    json_path = OUTPUT_DIR / "fonts.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(fonts_data, f, indent=2, ensure_ascii=False)

    print(f"  Creado: fonts.json ({len(fonts)} fuentes, versión {version})")
    return str(json_path)


def main():
    import sys

    version = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('FONT_VERSION', '1.0.0')

    print("Escaneando fuentes...")
    fonts = scan_fonts()

    if not fonts:
        print("No se encontraron fuentes")
        return

    print(f"\nEncontradas {len(fonts)} fuentes:")
    last_cat = None
    for f in fonts:
        if f["category"] != last_cat:
            print(f"  [{f['category']}]")
            last_cat = f["category"]
        if f["type"] == "variable":
            italic = " + italic" if "italic" in f["files"] else ""
            print(f"    - {f['name']}: variable{italic}")
        else:
            print(f"    - {f['name']}: {len(f['weights'])} pesos")

    print("\nCreando ZIPs...")
    for f in fonts:
        create_font_zip(f)

    print("\nGenerando fonts.json...")
    generate_fonts_json(fonts, version)

    print(f"\nRelease assets generados en: {OUTPUT_DIR}")
    print(f"\nResumen:")
    print(f"  - Version: {version}")
    print(f"  - Fuentes: {len(fonts)}")
    var_count = sum(1 for f in fonts if f["type"] == "variable")
    print(f"  - Variable fonts: {var_count}")
    total_zips = len(list(OUTPUT_DIR.glob('*.zip'))) if OUTPUT_DIR.exists() else 0
    print(f"  - ZIPs: {total_zips}")
    print(f"  - JSON: fonts.json")


if __name__ == "__main__":
    main()

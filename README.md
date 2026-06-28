# Fonts Catalog

Repositorio centralizado de fuentes tipográficas en formato TTF, diseñado para servir como fuente de descarga dinámica para aplicaciones. Las fuentes se empaquetan individualmente en ZIP y se distribuyen mediante GitHub Releases, permitiendo que las aplicaciones consuman solo las fuentes que necesitan bajo demanda.

## Estructura

```
fonts/
├── build_release.py
├── sans/                     # Fuentes sans-serif
│   ├── NombreFuente/         # Una carpeta por fuente
│   │   ├── Fuente-Regular.ttf
│   │   ├── Fuente-Bold.ttf
│   │   └── Fuente-Italic.ttf
│   └── ...
├── serif/                    # Fuentes serif
│   └── ...
└── .github/workflows/
    └── release.yml
```

## Agregar una fuente nueva

1. Crear carpeta dentro de `sans/` o `serif/` con el nombre de la fuente
2. Copiar los archivos `.ttf` dentro

**Reglas de deteccion automatica:**

- Si ningun archivo tiene un peso en el nombre (Bold, Regular, etc.) → se trata como **variable font**. Soporta rango 100-900.
- Si al menos un archivo tiene peso → se trata como **static**. Cada archivo se clasifica por peso y si contiene `Italic`.
- Los archivos sin peso explicito (ej: `Fuente-Italic.ttf`) se asignan a peso 400.

**Nomenclatura recomendada:**

| Archivo | Peso | Estilo |
|---|---|---|
| `Roboto.ttf` | variable | normal |
| `Roboto-Italic.ttf` | variable | italic |
| `Roboto-Regular.ttf` | 400 | normal |
| `Roboto-Italic.ttf` | 400 | italic |
| `Roboto-Bold.ttf` | 700 | normal |
| `Roboto-BoldItalic.ttf` | 700 | italic |

## Publicar un release

```bash
git add .
git commit -m "feat: agregar NombreFuente"
git push origin main

git tag v1.0.0
git push origin v1.0.0
```

El workflow genera los ZIPs + `fonts.json` y crea el release automaticamente.

## Integracion

**Obtener catalogo:**

```
https://github.com/cristianvasquezc/font-assets/releases/latest/download/fonts.json
```

**Descargar una fuente:**

```
https://github.com/cristianvasquezc/font-assets/releases/latest/download/Fuente.zip
```

## Formato del JSON

### Variable font

```json
{
  "id": "roboto",
  "name": "Roboto",
  "family": "Roboto",
  "category": "sans",
  "type": "variable",
  "files": {
    "normal": "Roboto.ttf"
  },
  "weightRange": { "min": 100, "max": 900 },
  "file": "Roboto.zip",
  "size": 487768
}
```

Con italic:

```json
{
  "files": {
    "normal": "NunitoSans.ttf",
    "italic": "NunitoSans-Italic.ttf"
  }
}
```

### Static font

```json
{
  "id": "poppins",
  "name": "Poppins",
  "family": "Poppins",
  "category": "sans",
  "type": "static",
  "weights": {
    "500": {
      "normal": "Poppins-Medium.ttf",
      "italic": "Poppins-MediumItalic.ttf"
    },
    "900": {
      "normal": "Poppins-Black.ttf",
      "italic": "Poppins-BlackItalic.ttf"
    }
  },
  "file": "Poppins.zip",
  "size": 1320000
}
```

### Campos

| Campo | Tipo | Descripcion |
|---|---|---|
| `id` | string | Identificador unico |
| `name` | string | Nombre para mostrar |
| `family` | string | Familia tipografica |
| `category` | string | `sans` o `serif` |
| `type` | string | `variable` o `static` |
| `files` | object | Solo variable: `{ normal, italic? }` |
| `weightRange` | object | Solo variable: `{ min, max }` |
| `weights` | object | Solo static: `{ "peso": { normal, italic? } }` |
| `file` | string | Nombre del ZIP |
| `size` | number | Tamano total en bytes |

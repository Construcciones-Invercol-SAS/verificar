# Verificación de carnés · Construcciones Invercol S.A.S.

Página pública que confirma si un carné de Construcciones Invercol S.A.S. (NIT 901.972.917-7) es auténtico y está vigente.
El QR de cada carné abre:

```
https://construcciones-invercol-sas.github.io/verificar/<codigo>/
```

La página muestra solo nombre, cargo, proyecto, estado y fechas. Nunca foto, cédula, RH, dirección ni teléfono.

## Estructura
- `_fuente/carnets.json`: registro de carnés (no se publica como página).
- `_fuente/generar.py`: regenera las páginas. Colores de marca en `COLORES`, al inicio del archivo.
- `<codigo>/index.html`, `index.html`, `404.html`, `logo.png`: páginas generadas (no editar a mano).

## Agregar un carné
1. `python3 _fuente/generar.py --nuevo-codigo` → código aleatorio (nunca usar la cédula).
2. Agregar el bloque en `_fuente/carnets.json`.
3. `python3 _fuente/generar.py` y subir los cambios.
4. Generar el QR con la URL de arriba e imprimirlo en el carné.

## Anular un carné (pérdida, retiro)
Cambiar `"estado": "vigente"` por `"estado": "revocado"`, regenerar y subir. El QR mostrará "Carné revocado".

## GitHub Pages
Settings → Pages → Build and deployment → Source: **Deploy from a branch**, rama `main`, carpeta `/ (root)`.

# Layout SIAC — Bliss Residencial

Página pública para generar el layout de seguimiento SIAC a partir del folio.
Se publica gratis con GitHub Pages; cualquiera la abre con el link, sin cuenta.

## Instalación (una sola vez)

### 1. Crear la página en GitHub
1. Entra a github.com → botón **New repository**.
2. Nombre: `layout-siac`. Marca **Public**. Crear.
3. En el repositorio nuevo: **Add file → Upload files** y arrastra todos los archivos
   de esta carpeta (index.html, cp.json, logo.png, diario.json, subir_diario.py,
   "Subir diario.command", LEEME.md). **Commit changes**.
4. **Settings → Pages** → Source: *Deploy from a branch* → Branch: `main` / `(root)` → Save.
5. En 1–2 minutos queda en: `https://TU-USUARIO.github.io/layout-siac/`
   Ese es el link que se comparte con todos.

### 2. Preparar la computadora del admin (Mac)
En la Terminal:

```zsh
# GitHub CLI: descarga el instalador .pkg de https://cli.github.com si no lo tienes
gh auth login                      # elige GitHub.com → HTTPS → iniciar sesión en el navegador
cd ~/Documents
gh repo clone TU-USUARIO/layout-siac
cd layout-siac
pip3 install openpyxl
mkdir -p ~/Desktop/paginaLayouts
```

## Uso diario

1. Guarda el Excel del día en `Escritorio/paginaLayouts` (en tu Mac: `~/Desktop/paginaLayouts`)
   con el nombre `diario_DD_MM.xlsx` → por ejemplo `diario_04_12.xlsx`.
2. Doble clic en **Subir diario.command**
   (la primera vez: clic derecho → Abrir → Abrir, por la seguridad de macOS).
   O en la Terminal: `cd ~/Documents/layout-siac && python3 subir_diario.py`
3. En 1–2 minutos la página dice **"Información actualizada al diario del 4 de diciembre"**.

El script siempre toma el diario con la fecha más reciente de la carpeta `paginaLayouts` del Escritorio.
Los Excel nunca se suben a GitHub: solo `diario.json` con Folio, Fecha, Tienda,
Promotor y Estrategia (sin teléfonos ni datos de clientes).

## Problemas comunes
- **"Falta openpyxl"** → `pip3 install openpyxl`
- **"No se pudo subir a GitHub"** → vuelve a correr `gh auth login`.
- **El nombre no se reconoce** → debe ser exactamente `diario_DD_MM.xlsx`.

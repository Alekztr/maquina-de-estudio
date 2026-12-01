---
description: Modo Fiesta Productiva. Felicita brevemente por priorizar el estudio e inyecta el selector de 4 temas (Neon 80's, Disco Fever, Cyber Arcade, Modern Glass) en una página de estudio existente o nueva.
argument-hint: "[ruta a un .html o vacío para usar output/ y templates/]"
allowed-tools: Read, Edit, Write, Glob, Grep, Bash, AskUserQuestion
---

# /husshuss · Modo Fiesta Productiva

1. **Abre con una felicitación de una o dos líneas, sin emojis.** Ejemplo: "Elegiste estudiar en vez de salir. Esa decisión suma: hoy la fiesta es el foco." No te extiendas más.

2. **Ubica la página objetivo.**
   - Si `$ARGUMENTS` trae una ruta, úsala.
   - Si no, busca con `Glob` los `.html` de `output/` y de `templates/0*.html`. Si hay más de uno, pregunta con `AskUserQuestion` cuál quiere el usuario.
   - Si no existe ninguna página, ofrece generar una con `/estudio` y detente.

3. **Revisa si ya tiene el modo.** Busca con `Grep` el atributo `data-skin=` y el texto `/husshuss`.
   - Si ya lo tiene, informa qué temas incluye y termina.
   - Si no lo tiene, inyéctalo. **No reescribas la página.** Copia los bloques de `templates/01-simulador-evaluacion-pro.html`, que es la implementación de referencia:
     - **CSS:** el bloque `/husshuss · Modo Fiesta Productiva (4 temas)`, desde `:root[data-skin=neon]` hasta las reglas `.fx`.
     - **Nodo y botón:** el nodo `<div class="fx" aria-hidden="true"></div>` y el botón `.ib.party` de la barra superior, con el texto `/husshuss`.
     - **JS:** `SKINS`, `skinSvg`, `setSkin`, `openParty` y el detector de teclado que abre el selector al escribir `/husshuss` fuera de los campos de texto.
     - **Script temprano en `<head>`:** lee `localStorage['alekz-skin']` y aplica `data-skin` antes de pintar.

4. **Adapta los tokens, no la estructura.** Las pieles redefinen solo los tokens semánticos: `--bg`, `--surface-1`, `--surface-2`, `--ink`, `--muted`, `--line`, `--line-2`, `--accent`, `--accent-ink`, `--ok`, `--bad`, `--warn`, `--pattern` y `--r`.
   - Si la página usa otros nombres, crea alias en `:root` antes de inyectar. Por ejemplo: `--pen: var(--accent)`.
   - Marca con la clase `.sf` las superficies principales para que *Modern Glass* les aplique `backdrop-filter`.

5. **Reglas que no se negocian** (ver `DESIGN_SYSTEM.md`):
   - Cero emojis en textos, botones y toasts.
   - Iconos y previews en SVG inline geométrico (`stroke="currentColor"`, `stroke-width` 1.75).
   - Contraste WCAG AA mínimo de 4.5:1 para texto en las 4 pieles.
   - `font-variant-numeric: tabular-nums` en cifras.
   - Respeto de `prefers-reduced-motion` y del botón global **Calma** (`html.calm`).
   - Persistencia en `localStorage` con las claves `alekz-skin`, `alekz-theme`, `alekz-still` y `alekz-calm`.

6. **Verifica.**
   - Ejecuta `node` con un `new Function()` sobre cada `<script>` para descartar errores de sintaxis.
   - Abre la página en el navegador y prueba los 4 temas más el tema Base.
   - Confirma que el selector se cierra con `Esc` y con clic fuera.
   - Reporta al usuario qué archivo cambió y cómo activar el modo: botón `/husshuss` en la barra o escribir `/husshuss` en el teclado.

## Los 4 temas

| Tema | Tinta / superficie | Acentos | Textura |
| :--- | :--- | :--- | :--- |
| `Neon 80's` | `#0D0221` / `#150834` | magenta `#FF2FB0`, cian `#22E4FF` | retícula synthwave en perspectiva |
| `Disco Fever` | `#120D05` / `#1B140A` | ámbar `#F5B301`, esmeralda `#22C98E` | puntos + reflejos prismáticos cónicos |
| `Cyber Arcade` | `#040A07` / `#08130D` | fósforo `#39FF88`, azul `#4D8DFF` | scanlines, bordes biselados, títulos mono |
| `Modern Glass` | `#0A0F1E` + manchas atmosféricas | `#8AB4FF` | superficies translúcidas con blur y borde especular |

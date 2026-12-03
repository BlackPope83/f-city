# Fischer City

Videogioco 3D (three.js) in stile GTA Vice City ambientato nella sede fischer Italia di Padova.

```
python3 tools/build.py      # crea dist/index.html (gioco in un file unico)
```
Gioca online: https://blackpope83.github.io/f-city/ (pubblicato da GitHub Actions a ogni push su `main`).

Apri `dist/index.html#debug` nel browser per provarlo in locale. Classifica e multiplayer funzionano ovunque: su claude.ai con le
capability dell'artifact, altrove con Supabase (tabella in `supabase/scores.sql`).
Istruzioni complete per lo sviluppo (anche per Claude Code) in `CLAUDE.md`.

---
name: design-system
description: Token-Architektur, Komponentenspezifikationen und Folien­erstellung. Dreischichtige Tokens (Primitive→Semantik→Komponente), CSS-Variablen, Abstands- und Typografie-Skalen, Komponentenspezifikationen, strategische Folienerstellung. Für Design-Tokens, systematisches Design und markenkonforme Präsentationen.
argument-hint: "[Komponente oder Token]"
license: MIT
metadata:
  author: claudekit
  version: "1.0.0"
---

# Designsystem

Token-Architektur, Komponentenspezifikationen, systematisches Design, Folienerstellung.

## Wann verwenden

- Anlegen von Design-Tokens
- Definition von Komponentenzuständen
- CSS-Variablensysteme
- Abstands- und Typografie-Skalen
- Übergabe vom Design an den Code
- Tailwind-Theme-Konfiguration
- **Erstellung von Folien und Präsentationen**

## Token-Architektur

Lesen: `references/token-architecture.md`

### Dreischichtiger Aufbau

```
Primitive (Rohwerte)
       ↓
Semantik (Zweck-Aliase)
       ↓
Komponente (komponentenspezifisch)
```

**Beispiel:**
```css
/* Primitive */
--color-blue-600: #2563EB;

/* Semantik */
--color-primary: var(--color-blue-600);

/* Komponente */
--button-bg: var(--color-primary);
```

## Skriptpfade

Die Skriptpfade in diesem Skill und seinen `references/` beziehen sich auf das Verzeichnis, in dem diese SKILL.md liegt, nicht auf das Projekt: `scripts/<datei>` ist der eigene `scripts/`-Ordner dieses Skills, und `../<skill>/scripts/<datei>` ist ein daneben installierter Schwester-Subskill. Bilde den vollständigen Pfad von diesem Verzeichnis aus (Claude Code meldet es beim Laden als Basisverzeichnis des Skills) und halte das Arbeitsverzeichnis auf der Projektwurzel — die Skripte lesen und schreiben Projektdateien wie `docs/brand-guidelines.md`, `assets/design-tokens.json` oder `src/` relativ dazu.

## Schnellstart

**Tokens erzeugen:**
```bash
node scripts/generate-tokens.cjs --config tokens.json -o tokens.css
```

**Verwendung prüfen:**
```bash
node scripts/validate-tokens.cjs --dir src/
```

## Referenzen

| Thema | Datei |
|-------|-------|
| Token-Architektur | `references/token-architecture.md` |
| Primitive Tokens | `references/primitive-tokens.md` |
| Semantische Tokens | `references/semantic-tokens.md` |
| Komponenten-Tokens | `references/component-tokens.md` |
| Komponentenspezifikationen | `references/component-specs.md` |
| Zustände & Varianten | `references/states-and-variants.md` |
| Tailwind-Integration | `references/tailwind-integration.md` |

## Muster einer Komponentenspezifikation

| Eigenschaft | Standard | Hover | Aktiv | Deaktiviert |
|-------------|----------|-------|--------|-------------|
| Hintergrund | primary | primary-dark | primary-darker | muted |
| Text | white | white | white | muted-fg |
| Rahmen | none | none | none | muted-border |
| Schatten | sm | md | none | none |

## Skripte

| Skript | Zweck |
|--------|-------|
| `generate-tokens.cjs` | CSS aus einer JSON-Token-Konfiguration erzeugen |
| `validate-tokens.cjs` | Auf fest kodierte Werte im Code prüfen |
| `search-slides.py` | BM25-Suche + kontextbezogene Empfehlungen |
| `slide-token-validator.py` | Folien-HTML auf Token-Konformität prüfen |
| `fetch-background.py` | Bilder von Pexels/Unsplash holen |

## Vorlagen

| Vorlage | Zweck |
|---------|-------|
| `design-tokens-starter.json` | Start-JSON mit dreischichtigem Aufbau |

## Integration

**Mit Marke:** Primitive aus Markenfarben und Typografie ableiten
**Mit ui-styling:** Komponenten-Tokens → Tailwind-Konfiguration

**Skill-Abhängigkeiten:** brand, ui-styling
**Primäre Agenten:** ui-ux-designer, frontend-developer

## Foliensystem

Markenkonforme Präsentationen mit Design-Tokens, Chart.js und einem kontextbezogenen Entscheidungssystem.

### Quelle der Wahrheit

| Datei | Zweck |
|-------|-------|
| `docs/brand-guidelines.md` | Markenidentität, Tonalität, Farben |
| `assets/design-tokens.json` | Token-Definitionen (Primitive→Semantik→Komponente) |
| `assets/design-tokens.css` | CSS-Variablen (in Folien importieren) |
| `assets/css/slide-animations.css` | CSS-Animationsbibliothek |

### Foliensuche (BM25)

```bash
# Einfache Suche (Bereich wird automatisch erkannt)
python scripts/search-slides.py "investor pitch"

# Bereichsspezifische Suche
python scripts/search-slides.py "problem agitation" -d copy
python scripts/search-slides.py "revenue growth" -d chart

# Kontextbezogene Suche (Premium-System)
python scripts/search-slides.py "problem slide" --context --position 2 --total 9
python scripts/search-slides.py "cta" --context --position 9 --prev-emotion frustration
```

### Entscheidungssystem-CSVs

| Datei | Zweck |
|-------|-------|
| `data/slide-strategies.csv` | 15 Deck-Strukturen + Emotionsbögen + Sparkline-Takte |
| `data/slide-layouts.csv` | 25 Layouts + Komponentenvarianten + Animationen |
| `data/slide-layout-logic.csv` | Ziel → Layout + `break_pattern`-Flag |
| `data/slide-typography.csv` | Inhaltstyp → Typografie-Skala |
| `data/slide-color-logic.csv` | Emotion → Farbbehandlung |
| `data/slide-backgrounds.csv` | Folientyp → Bildkategorie (Pexels/Unsplash) |
| `data/slide-copy.csv` | 25 Werbetexte-Formeln (PAS, AIDA, FAB) |
| `data/slide-charts.csv` | 25 Diagrammtypen mit Chart.js-Konfiguration |

### Kontextbezogener Entscheidungsablauf

```
1. Ziel/Kontext auswerten
        ↓
2. slide-strategies.csv durchsuchen → Strategie + Emotionsbögen erhalten
        ↓
3. Für jede Folie:
   a. slide-layout-logic.csv abfragen → Layout + break_pattern
   b. slide-typography.csv abfragen → Typografie-Skala
   c. slide-color-logic.csv abfragen → Farbbehandlung
   d. slide-backgrounds.csv abfragen → Bild, falls benötigt
   e. Animationsklasse aus slide-animations.css anwenden
        ↓
4. HTML mit Design-Tokens erzeugen
        ↓
5. Mit slide-token-validator.py prüfen
```

### Musterbrechung (Duarte-Sparkline)

Premium-Decks wechseln einander ab zwischen Emotionen, um die Aufmerksamkeit zu halten:
```
„Was ist“ (Frustration) ↔ „Was sein könnte“ (Hoffnung)
```

Das System berechnet Musterbrüche bei 1/3 und 2/3 der Strecke.

### Anforderungen an Folien

**ALLE Folien MÜSSEN:**
1. `assets/design-tokens.css` importieren — einzige Quelle der Wahrheit
2. CSS-Variablen verwenden: `var(--color-primary)`, `var(--slide-bg)` usw.
3. Chart.js für Diagramme verwenden (KEINE reinen CSS-Balken)
4. Navigation enthalten (Pfeiltasten, Klick, Fortschrittsbalken)
5. Inhalt zentriert ausrichten
6. Auf Überzeugung/Konversion ausgerichtet sein

### Chart.js-Integration

```html
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>

<canvas id="revenueChart"></canvas>
<script>
new Chart(document.getElementById('revenueChart'), {
    type: 'line',
    data: {
        labels: ['Sep', 'Oct', 'Nov', 'Dec'],
        datasets: [{
            data: [5, 12, 28, 45],
            borderColor: '#FF6B6B',  // Marken-Koralle verwenden
            backgroundColor: 'rgba(255, 107, 107, 0.1)',
            fill: true,
            tension: 0.4
        }]
    }
});
</script>
```

### Token-Konformität

```css
/* RICHTIG — verwendet ein Token */
background: var(--slide-bg);
color: var(--color-primary);
font-family: var(--typography-font-heading);

/* FALSCH — fest kodiert */
background: #0D0D0D;
color: #FF6B6B;
font-family: 'Space Grotesk';
```

### Referenzimplementierung

Lauffähiges Beispiel mit allen Funktionen:
```
assets/designs/slides/claudekit-pitch-251223.html
```

### Befehl

```bash
/slides:create "10-slide investor pitch for ClaudeKit Marketing"
```

## Bewährte Praktiken

1. Niemals rohe Hex-Werte in Komponenten verwenden — immer Tokens referenzieren
2. Die semantische Schicht ermöglicht Themenwechsel (hell/dunkel)
3. Komponenten-Tokens ermöglichen Anpassung je Komponente
4. HSL-Format für die Steuerung der Deckkraft verwenden
5. Den Zweck jedes Tokens dokumentieren
6. **Folien müssen design-tokens.css importieren und ausschließlich `var()` verwenden**
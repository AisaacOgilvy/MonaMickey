# MonaMickey

Type a painting vibe, pick a real masterpiece from The Met, and remix it into **Fortnite** or **Disney** with AI. It strings together two APIs: the Met Museum API (to find the painting) and Google Gemini (to repaint it).

## Setup

### Step 1: Install the requirements
```bash
pip install -r requirements.txt
```

### Step 2: Add your Google service account key
Put your Google Cloud service account file at `keys/service.json`. This folder is gitignored, so the key is never pushed.

## How to Run
Open the folder in VS Code and run:
```bash
python monamickey.py
```

Then follow the prompts:
1. Type a **vibe** (e.g. `nature`, `the sea`, `mountains`, `Van Gogh`).
2. Pick one of the paintings that open in your browser.
3. Pick a **theme**: Fortnite or Disney.
4. Pick an **intensity level** (1-3).

It saves `before.jpg` and `after.png` and opens a before/after page in your browser.

## Themes and Levels

**Fortnite**
1. Easter Egg - one small hidden Fortnite item
2. Battle Royale Vibes - a few clear Fortnite elements
3. VICTORY ROYALE - full Fortnite chaos

**Disney**
1. Hidden Mickey - one subtle Disney touch painted into the scene
2. With Faith, Trust and Pixie Dust - a few Disney characters
3. WHEN YOU WISH UPON A STAR - full Disney reimagining

## APIs Used
- [The Met Museum API](https://metmuseum.github.io/) - searches for paintings and their images
- [Google Gemini (Vertex AI)](https://cloud.google.com/vertex-ai/generative-ai/docs) - generates the remixed image

## Notes
Only public-domain paintings have images, so broad vibes like `nature` or `the sea`, and artists like `Van Gogh` and `Rembrandt`, work best. Modern artists such as Picasso and Monet are still under copyright and return no images.

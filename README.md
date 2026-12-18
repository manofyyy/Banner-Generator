# Banner Generator

A full-stack Python Flask web application for generating customized PNG banners with configurable dimensions, style presets, gradients, textures, and visual effects. Built as an alternative to manual design tools for quickly creating college event banners, website headers, social media posts, and promotional graphics.

## Features

- **Custom Dimensions:** Generate banners to any target width and height (e.g., `1200 × 400`).
- **Predefined Style Presets (`StylePresets`):**
  - **Modern:** Blue/purple gradient with subtle shadow effects.
  - **Vintage:** Warm color overlay, paper texture, and border styling.
  - **Minimalist:** Light gradient with a clean, simple border.
  - **Bold:** Dark gradient accented with a glow effect.
- **Image Processing Engine (`BannerTransformer`):** Procedural gradients, noise/grain/paper textures, color overlays, borders, glow, and shadow effects powered by Pillow and NumPy.
- **Instant Web Preview & REST API:** Submit configurations from the browser UI via `POST /generate-banner` and preview the generated PNG directly in the page.

## Tech Stack

- **Backend:** Python, Flask
- **Image Processing:** Pillow (PIL), NumPy
- **Frontend:** HTML, CSS, JavaScript
- **Deployment:** Gunicorn / Render *(optional)*

## Project Structure

```text
Banner-Generator/
├── app.py                  # Flask server and API routes
├── transformers.py         # Core image generation (BannerTransformer & StylePresets)
├── helpers.py              # Utility/helper functions
├── templates/
│   └── index.html          # Main frontend UI
├── static/
│   └── banners/            # Output directory for generated PNGs
├── requirements.txt        # Python dependencies
└── .gitignore              # Excluded files (venv, caches, etc.)

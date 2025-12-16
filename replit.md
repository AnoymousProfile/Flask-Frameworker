# AI Art Generator

## Overview
A web-based AI art generator that transforms text prompts into stunning artwork using OpenAI's DALL-E 3 API. Users can customize art styles, moods, and image sizes to create unique images.

## Project Structure
```
├── app.py                 # Flask backend with API routes
├── templates/
│   └── index.html         # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css      # Application styles
│   ├── js/
│   │   └── app.js         # Frontend JavaScript
│   ├── images/            # Static images
│   └── generated/         # Generated images (temporary)
├── pyproject.toml         # Python dependencies
└── replit.md              # This file
```

## Features
- Text-to-image generation with DALL-E 3
- Multiple art styles (photorealistic, digital art, oil painting, watercolor, anime, 3D render, etc.)
- Mood modifiers (vibrant, calm, dramatic, dreamy, etc.)
- Multiple image sizes (square, landscape, portrait)
- Example prompts gallery for inspiration
- Image history within session
- Download generated images

## Tech Stack
- **Backend**: Python 3.11, Flask
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **AI**: OpenAI DALL-E 3 API
- **Image Processing**: Pillow

## Environment Variables
- `OPENAI_API_KEY`: Required for DALL-E image generation
- `SESSION_SECRET`: Flask session secret key

## Running the App
The app runs on port 5000 using Flask's development server or Gunicorn for production.

## Recent Changes
- December 16, 2025: Initial project setup with Flask backend and modern UI

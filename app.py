import os
import base64
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from openai import OpenAI

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

openai_api_key = os.environ.get("OPENAI_API_KEY")
client = OpenAI(api_key=openai_api_key) if openai_api_key else None

generated_images_dir = "static/generated"
os.makedirs(generated_images_dir, exist_ok=True)

ART_STYLES = {
    "photorealistic": "photorealistic, highly detailed, professional photography",
    "digital_art": "digital art, vibrant colors, clean lines, modern illustration",
    "oil_painting": "oil painting style, brush strokes visible, classical art",
    "watercolor": "watercolor painting, soft edges, flowing colors, artistic",
    "anime": "anime style, Japanese animation, vibrant, stylized",
    "3d_render": "3D render, CGI, realistic lighting, high quality render",
    "pencil_sketch": "pencil sketch, hand-drawn, detailed linework, artistic",
    "pop_art": "pop art style, bold colors, comic book aesthetic",
    "minimalist": "minimalist art, simple shapes, clean design, modern",
    "fantasy": "fantasy art, magical, ethereal, imaginative"
}

MOODS = {
    "vibrant": "vibrant, colorful, energetic",
    "calm": "calm, peaceful, serene",
    "dramatic": "dramatic lighting, high contrast, intense",
    "dreamy": "dreamy, soft focus, ethereal",
    "dark": "dark mood, moody, mysterious",
    "bright": "bright, sunny, cheerful",
    "nostalgic": "nostalgic, vintage feel, warm tones",
    "futuristic": "futuristic, sci-fi, modern technology"
}

EXAMPLE_PROMPTS = [
    {"title": "Mountain Sunset", "prompt": "A majestic mountain range at sunset with golden clouds and a reflective lake in the foreground", "style": "photorealistic"},
    {"title": "Cyberpunk City", "prompt": "A futuristic cyberpunk city at night with neon lights, flying cars, and towering skyscrapers", "style": "digital_art"},
    {"title": "Enchanted Forest", "prompt": "A magical enchanted forest with glowing mushrooms, fairy lights, and ancient trees", "style": "fantasy"},
    {"title": "Ocean Waves", "prompt": "Powerful ocean waves crashing against rocky cliffs during a storm with dramatic clouds", "style": "oil_painting"},
    {"title": "Space Nebula", "prompt": "A colorful space nebula with swirling gases, distant stars, and a planet in the foreground", "style": "3d_render"},
    {"title": "Japanese Garden", "prompt": "A peaceful Japanese zen garden with cherry blossoms, a wooden bridge, and koi fish pond", "style": "watercolor"},
    {"title": "Robot Portrait", "prompt": "A friendly humanoid robot with expressive eyes in a futuristic laboratory setting", "style": "digital_art"},
    {"title": "Cozy Cafe", "prompt": "A cozy coffee shop interior with warm lighting, books, plants, and rain on the windows", "style": "photorealistic"}
]


@app.route("/")
def index():
    return render_template("index.html", 
                         art_styles=ART_STYLES, 
                         moods=MOODS, 
                         example_prompts=EXAMPLE_PROMPTS)


@app.route("/generate", methods=["POST"])
def generate_image():
    if not client:
        return jsonify({"error": "OpenAI API key is not configured. Please add your OPENAI_API_KEY in the Secrets tab."}), 400
    
    try:
        data = request.json
        if not data:
            return jsonify({"error": "Invalid request data"}), 400
        prompt = data.get("prompt", "").strip()
        style = data.get("style", "photorealistic")
        mood = data.get("mood", "vibrant")
        size = data.get("size", "1024x1024")
        
        if not prompt:
            return jsonify({"error": "Please enter a prompt"}), 400
        
        style_modifier = ART_STYLES.get(style, ART_STYLES["photorealistic"])
        mood_modifier = MOODS.get(mood, MOODS["vibrant"])
        
        full_prompt = f"{prompt}, {style_modifier}, {mood_modifier}"
        
        response = client.images.generate(
            model="dall-e-3",
            prompt=full_prompt,
            size=size,
            quality="standard",
            n=1
        )
        
        image_data = response.data[0]
        image_url = image_data.url if image_data else ""
        revised_prompt = image_data.revised_prompt if image_data else ""
        
        image_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        return jsonify({
            "success": True,
            "image_url": image_url,
            "revised_prompt": revised_prompt,
            "image_id": f"{timestamp}_{image_id}",
            "original_prompt": prompt,
            "style": style,
            "mood": mood
        })
        
    except Exception as e:
        error_message = str(e)
        if "content_policy_violation" in error_message.lower():
            return jsonify({"error": "Your prompt was flagged by content moderation. Please try a different description."}), 400
        elif "billing" in error_message.lower() or "quota" in error_message.lower():
            return jsonify({"error": "API quota exceeded. Please check your OpenAI billing settings."}), 400
        else:
            return jsonify({"error": f"Failed to generate image: {error_message}"}), 500


@app.route("/examples")
def get_examples():
    return jsonify(EXAMPLE_PROMPTS)


@app.route("/static/generated/<path:filename>")
def serve_generated(filename):
    return send_from_directory(generated_images_dir, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

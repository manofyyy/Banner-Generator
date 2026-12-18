
from flask import Flask, request, jsonify, render_template, url_for
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import os
import uuid
from transformers import BannerTransformer, StylePresets

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'banners')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

STYLE_PRESETS = {
    'modern': StylePresets.modern,
    'vintage': StylePresets.vintage,
    'minimalist': StylePresets.minimalist,
    'bold': StylePresets.bold,
}

FONT_CANDIDATES = (
    'arial.ttf',
    r'C:\Windows\Fonts\arial.ttf',
    r'C:\Windows\Fonts\segoeui.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
)


@app.route('/')
def home():
    return render_template('index.html')


def generate_unique_filename(base_filename):
    name, ext = os.path.splitext(base_filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    unique_id = uuid.uuid4().hex[:6]
    return f"{name}_{timestamp}_{unique_id}{ext}"


def save_banner(image, filename, upload_folder):
    os.makedirs(upload_folder, exist_ok=True)
    filepath = os.path.join(upload_folder, filename)
    image.save(filepath)
    return filepath


def create_banner_response(filepath, width, height):
    filename = os.path.basename(filepath)
    banner_url = url_for('static', filename=f'banners/{filename}')

    return jsonify({
        'success': True,
        'banner_url': banner_url,
        'path': banner_url,
        'dimensions': {
            'width': width,
            'height': height
        }
    })


def _load_font(font_size):
    for candidate in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(candidate, font_size)
        except OSError:
            continue
    return ImageFont.load_default()


def _measure_text(draw, text, font):
    try:
        return draw.textbbox((0, 0), text, font=font)
    except ValueError:
        text_width, text_height = draw.textsize(text, font=font)
        return (0, 0, text_width, text_height)


def validate_banner_request(request_data):
    if not isinstance(request_data, dict):
        raise ValueError("Invalid JSON request")

    required_fields = ['width', 'height', 'style']

    for field in required_fields:
        if field not in request_data:
            raise ValueError(f"Missing required field: {field}")

    width = int(request_data['width'])
    height = int(request_data['height'])

    if width <= 0 or height <= 0:
        raise ValueError("Width and height must be positive")

    if width > 4000 or height > 4000:
        raise ValueError("Maximum dimensions exceeded")

    style = request_data.get('style', 'modern')
    if not isinstance(style, str):
        raise ValueError("Style must be a string")

    return width, height, style


@app.route('/generate-banner', methods=['POST'])
def generate_banner():
    try:
        if request.is_json:
            request_data = request.get_json(silent=True)
        elif request.form:
            request_data = request.form.to_dict()
            request_data.setdefault('style', 'modern')
        else:
            request_data = None

        width, height, style = validate_banner_request(request_data)

        image = Image.new(
            'RGBA',
            (width, height),
            (255, 255, 255, 0)
        )

        transformer = BannerTransformer(image)

        preset_factory = STYLE_PRESETS.get(style, StylePresets.modern)
        style_preset = preset_factory()

        if 'gradient' in style_preset:
            transformer.apply_gradient(**style_preset['gradient'])

        if 'texture' in style_preset:
            transformer.apply_texture(**style_preset['texture'])

        if 'overlay' in style_preset:
            transformer.apply_overlay(**style_preset['overlay'])

        if 'effects' in style_preset:
            transformer.apply_effects(style_preset['effects'])

        image = transformer.get_image()

        raw_text = request_data.get('text', '')
        if raw_text is None:
            raw_text = ''
        if not isinstance(raw_text, str):
            raise ValueError("Text must be a string")
        text = raw_text.strip()

        if text:
            draw = ImageDraw.Draw(image)

            color = request_data.get('textColor', '#ffffff')
            if not isinstance(color, str) or not color.strip():
                raise ValueError("Invalid textColor")

            font_size = int(request_data.get('fontSize', 48))
            if font_size <= 0 or font_size > 500:
                raise ValueError("Font size must be between 1 and 500")

            font = _load_font(font_size)

            bbox = _measure_text(draw, text, font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            x = (width - text_width) // 2 - bbox[0]
            y = (height - text_height) // 2 - bbox[1]

            draw.text(
                (x, y),
                text,
                fill=color,
                font=font
            )

        filename = generate_unique_filename('banner.png')

        filepath = save_banner(
            image,
            filename,
            app.config['UPLOAD_FOLDER']
        )

        return create_banner_response(filepath, width, height)

    except (ValueError, TypeError) as error:
        return jsonify({'error': str(error)}), 400

    except Exception as error:
        app.logger.exception("Banner generation error")
        return jsonify({'error': str(error)}), 500


if __name__ == '__main__':
    app.run(debug=True)

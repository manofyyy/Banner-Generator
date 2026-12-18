from flask import Flask, request, jsonify
from PIL import Image, ImageDraw, ImageFont
import os

app = Flask(__name__)


def _load_font(font_size):
    for candidate in ('arial.ttf', r'C:\Windows\Fonts\arial.ttf'):
        try:
            return ImageFont.truetype(candidate, font_size)
        except OSError:
            continue
    return ImageFont.load_default()


@app.route('/generate-banner', methods=['POST'])
def generate_banner():
    try:
        text = request.form.get('text', 'Default Text')
        width = int(request.form.get('width', 1200))
        height = int(request.form.get('height', 1300))
        font_size = int(request.form.get('fontSize', 56))
        text_color = request.form.get('textColor', '#FF0000')

        if width <= 0 or height <= 0 or font_size <= 0:
            return jsonify({'success': False, 'error': 'Dimensions and fontSize must be positive'}), 400

        image = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(image)
        font = _load_font(font_size)

        try:
            text_bbox = draw.textbbox((0, 0), text, font=font)
        except ValueError:
            tw, th = draw.textsize(text, font=font)
            text_bbox = (0, 0, tw, th)

        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        x = (width - text_width) // 2 - text_bbox[0]
        y = (height - text_height) // 2 - text_bbox[1]

        draw.text((x, y), text, fill=text_color, font=font)

        static_dir = os.path.join(app.root_path, 'static')
        os.makedirs(static_dir, exist_ok=True)
        output_path = os.path.join(static_dir, 'generated_banner.png')
        image.save(output_path)

        return jsonify({'success': True, 'path': '/static/generated_banner.png'})

    except (ValueError, TypeError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    os.makedirs(os.path.join(app.root_path, 'static'), exist_ok=True)
    app.run(debug=True)

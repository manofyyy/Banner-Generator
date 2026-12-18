from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
from typing import Tuple, Dict, Any


def _parse_hex_color(color: str) -> Tuple[int, int, int]:
    """Parse a #RGB or #RRGGBB hex color string into an (R, G, B) tuple."""
    if not isinstance(color, str) or not color.startswith('#'):
        raise ValueError(f"Invalid hex color: {color!r}")
    hex_part = color[1:]
    if len(hex_part) == 3:
        hex_part = ''.join(ch * 2 for ch in hex_part)
    if len(hex_part) != 6:
        raise ValueError(f"Invalid hex color: {color!r}")
    try:
        return (
            int(hex_part[0:2], 16),
            int(hex_part[2:4], 16),
            int(hex_part[4:6], 16),
        )
    except ValueError as exc:
        raise ValueError(f"Invalid hex color: {color!r}") from exc


class BannerTransformer:
    """
    A class to handle various image transformations for banner generation
    """

    def __init__(self, image: Image.Image):
        """
        Initialize the transformer with an image

        Args:
            image (PIL.Image): The input image to transform
        """
        self.image = image.convert('RGBA')
        self.width, self.height = self.image.size

    def apply_gradient(self,
                      start_color: str,
                      end_color: str,
                      direction: str = 'horizontal') -> None:
        """
        Apply a gradient background to the image

        Args:
            start_color (str): Starting color in hex format (#RRGGBB)
            end_color (str): Ending color in hex format (#RRGGBB)
            direction (str): 'horizontal' or 'vertical'
        """
        start_rgb = np.array(_parse_hex_color(start_color), dtype=np.float32)
        end_rgb = np.array(_parse_hex_color(end_color), dtype=np.float32)

        if direction == 'horizontal':
            gradient = np.linspace(0.0, 1.0, self.width, dtype=np.float32)
            gradient = np.tile(gradient, (self.height, 1))
        else:
            gradient = np.linspace(0.0, 1.0, self.height, dtype=np.float32)
            gradient = np.tile(gradient, (self.width, 1)).T

        rgb = (
            start_rgb * (1.0 - gradient[..., None])
            + end_rgb * gradient[..., None]
        ).clip(0, 255).astype(np.uint8)
        alpha = np.full((self.height, self.width, 1), 255, dtype=np.uint8)
        rgba = np.concatenate([rgb, alpha], axis=2)

        gradient_image = Image.fromarray(rgba, 'RGBA')
        self.image = Image.alpha_composite(gradient_image, self.image)

    def apply_texture(self,
                     texture_type: str = 'noise',
                     opacity: float = 0.2) -> None:
        """
        Apply a texture overlay to the image

        Args:
            texture_type (str): Type of texture ('noise', 'grain', 'paper')
            opacity (float): Opacity of the texture (0-1)
        """
        if texture_type == 'noise':
            noise = np.random.randint(0, 256, (self.height, self.width), dtype=np.uint8)
            texture = Image.fromarray(noise, 'L')
        elif texture_type == 'grain':
            noise = np.random.normal(127, 20, (self.height, self.width))
            noise = np.clip(noise, 0, 255).astype(np.uint8)
            texture = Image.fromarray(noise, 'L')
        elif texture_type == 'paper':
            texture = self._create_paper_texture()
        else:
            raise ValueError(f"Unsupported texture type: {texture_type!r}")

        clamped_opacity = max(0.0, min(1.0, float(opacity)))
        texture = texture.convert('RGBA')
        texture.putalpha(int(255 * clamped_opacity))

        self.image = Image.alpha_composite(self.image, texture)

    def apply_overlay(self,
                     color: str,
                     opacity: float = 0.3) -> None:
        """
        Apply a color overlay to the image

        Args:
            color (str): Color in hex format (#RRGGBB)
            opacity (float): Opacity of the overlay (0-1)
        """
        overlay = Image.new('RGBA', (self.width, self.height))
        draw = ImageDraw.Draw(overlay)

        r, g, b = _parse_hex_color(color)
        clamped_opacity = max(0.0, min(1.0, float(opacity)))

        draw.rectangle(
            [(0, 0), (self.width, self.height)],
            fill=(r, g, b, int(255 * clamped_opacity)),
        )

        self.image = Image.alpha_composite(self.image, overlay)

    def apply_effects(self, effects: Dict[str, Any]) -> None:
        """
        Apply multiple effects based on configuration

        Args:
            effects (dict): Dictionary of effects and their parameters
        """
        for effect, params in effects.items():
            if effect == 'blur':
                self.apply_blur(params.get('radius', 2))
            elif effect == 'shadow':
                self.apply_drop_shadow(
                    params.get('offset', (5, 5)),
                    params.get('shadow_color', '#000000'),
                    params.get('blur_radius', 3)
                )
            elif effect == 'border':
                self.apply_border(
                    params.get('width', 2),
                    params.get('color', '#000000')
                )
            elif effect == 'glow':
                self.apply_glow(
                    params.get('spread', 20),
                    params.get('intensity', 0.5)
                )

    def apply_blur(self, radius: int = 2) -> None:
        """
        Apply gaussian blur to the image

        Args:
            radius (int): Blur radius
        """
        self.image = self.image.filter(ImageFilter.GaussianBlur(radius))

    def apply_drop_shadow(self,
                         offset: Tuple[int, int] = (5, 5),
                         shadow_color: str = '#000000',
                         blur_radius: int = 3) -> None:
        """
        Apply drop shadow to the image

        Args:
            offset (tuple): Shadow offset (x, y)
            shadow_color (str): Shadow color in hex format
            blur_radius (int): Shadow blur radius
        """
        shadow = Image.new('RGBA', self.image.size, (0, 0, 0, 0))
        shadow.paste(self.image, offset)
        shadow = shadow.filter(ImageFilter.GaussianBlur(blur_radius))

        r, g, b = _parse_hex_color(shadow_color)
        alpha_band = shadow.split()[3]
        colored_shadow = Image.new('RGBA', self.image.size, (r, g, b, 255))
        colored_shadow.putalpha(alpha_band)

        final_image = Image.new('RGBA', self.image.size, (0, 0, 0, 0))
        final_image = Image.alpha_composite(final_image, colored_shadow)
        final_image = Image.alpha_composite(final_image, self.image)

        self.image = final_image

    def apply_border(self,
                    width: int = 2,
                    color: str = '#000000') -> None:
        """
        Apply border to the image

        Args:
            width (int): Border width
            color (str): Border color in hex format
        """
        if width <= 0:
            return

        draw = ImageDraw.Draw(self.image)
        r, g, b = _parse_hex_color(color)

        draw.rectangle(
            [(0, 0), (self.width - 1, self.height - 1)],
            outline=(r, g, b, 255),
            width=width,
        )

    def apply_glow(self,
                  spread: int = 20,
                  intensity: float = 0.5) -> None:
        """
        Apply outer glow effect

        Args:
            spread (int): Glow spread distance
            intensity (float): Glow intensity (0-1)
        """
        glow = self.image.filter(ImageFilter.GaussianBlur(spread))
        enhancer = ImageEnhance.Brightness(glow)
        glow = enhancer.enhance(max(0.0, float(intensity)))

        self.image = Image.alpha_composite(glow, self.image)

    def _create_paper_texture(self) -> Image.Image:
        """
        Create a paper-like texture

        Returns:
            PIL.Image: Paper texture image
        """
        noise = np.random.randint(200, 256, (self.height, self.width), dtype=np.uint8)
        texture = Image.fromarray(noise, 'L')
        return texture.filter(ImageFilter.GaussianBlur(1))

    def get_image(self) -> Image.Image:
        """
        Get the transformed image

        Returns:
            PIL.Image: The transformed image
        """
        return self.image


class StylePresets:
    """
    Predefined style presets for banners
    """

    @staticmethod
    def modern() -> Dict[str, Any]:
        return {
            'gradient': {
                'start_color': '#4361ee',
                'end_color': '#3f37c9',
                'direction': 'horizontal'
            },
            'effects': {
                'shadow': {
                    'offset': (5, 5),
                    'blur_radius': 3
                },
                'border': {
                    'width': 0
                }
            }
        }

    @staticmethod
    def vintage() -> Dict[str, Any]:
        return {
            'overlay': {
                'color': '#f4a261',
                'opacity': 0.3
            },
            'texture': {
                'texture_type': 'paper',
                'opacity': 0.2
            },
            'effects': {
                'border': {
                    'width': 5,
                    'color': '#e76f51'
                }
            }
        }
        
    @staticmethod
    def minimalist() -> Dict[str, Any]:
        return {
            'gradient': {
                'start_color': '#ffffff',
                'end_color': '#f8f9fa',
                'direction': 'vertical'
            },
            'effects': {
                'border': {
                    'width': 2,
                    'color': '#2b2d42'
                }
            }
        }
        
    @staticmethod
    def bold() -> Dict[str, Any]:
        return {
            'gradient': {
                'start_color': '#2b2d42',
                'end_color': '#8d99ae',
                'direction': 'horizontal'
            },
            'effects': {
                'glow': {
                    'spread': 20,
                    'intensity': 0.6
                }
            }
        }

# Example usage:
"""
from PIL import Image
from transformers import BannerTransformer, StylePresets

# Create base image
image = Image.new('RGBA', (800, 400), (255, 255, 255, 0))

# Initialize transformer
transformer = BannerTransformer(image)

# Apply style preset
style = StylePresets.modern()

# Apply transformations
if 'gradient' in style:
    transformer.apply_gradient(**style['gradient'])
if 'texture' in style:
    transformer.apply_texture(**style['texture'])
if 'overlay' in style:
    transformer.apply_overlay(**style['overlay'])
if 'effects' in style:
    transformer.apply_effects(style['effects'])

# Get final image
final_image = transformer.get_image()
final_image.save('banner.png')
"""
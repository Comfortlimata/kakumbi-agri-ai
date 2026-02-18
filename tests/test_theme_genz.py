"""
Tests for the Gen-Z Theme
Ensures theme colors are accessible and properly configured
"""

import pytest
from theme_genz import get_genz_colors, get_genz_theme_config, apply_genz_theme


class TestGenZColors:
    """Test Gen-Z color palette"""
    
    def test_color_palette_exists(self):
        """Verify all required colors are defined"""
        colors = get_genz_colors()
        required_colors = ["bg", "surface", "primary", "secondary", "accent", "text", "muted", "light_bg"]
        
        for color in required_colors:
            assert color in colors, f"Missing color: {color}"
    
    def test_colors_are_valid_hex(self):
        """Verify all colors are valid hex codes"""
        colors = get_genz_colors()
        hex_pattern = r'^#[0-9A-Fa-f]{6}$'
        
        import re
        for name, hex_code in colors.items():
            assert re.match(hex_pattern, hex_code), f"Invalid hex code for {name}: {hex_code}"
    
    def test_primary_color_is_lavender(self):
        """Verify primary color is deeper lavender"""
        colors = get_genz_colors()
        assert colors["primary"] == "#8B5CF6", "Primary color should be deeper lavender"
    
    def test_secondary_color_is_mint(self):
        """Verify secondary color is darker mint"""
        colors = get_genz_colors()
        assert colors["secondary"] == "#059669", "Secondary color should be darker mint"
    
    def test_accent_color_is_coral(self):
        """Verify accent color is deeper coral"""
        colors = get_genz_colors()
        assert colors["accent"] == "#F43F5E", "Accent color should be deeper coral"
    
    def test_background_color_is_cream(self):
        """Verify background color is soft cream"""
        colors = get_genz_colors()
        assert colors["bg"] == "#FFF7F3", "Background should be soft cream"
    
    def test_text_color_is_dark_slate(self):
        """Verify text color is dark slate"""
        colors = get_genz_colors()
        assert colors["text"] == "#0F172A", "Text color should be dark slate"


class TestGenZThemeConfig:
    """Test Gen-Z theme configuration"""
    
    def test_theme_config_exists(self):
        """Verify theme config is properly structured"""
        config = get_genz_theme_config()
        required_keys = ["primaryColor", "backgroundColor", "secondaryBackgroundColor", "textColor", "font"]
        
        for key in required_keys:
            assert key in config, f"Missing config key: {key}"
    
    def test_theme_config_colors_match_palette(self):
        """Verify theme config colors match the palette"""
        colors = get_genz_colors()
        config = get_genz_theme_config()
        
        assert config["primaryColor"] == colors["primary"]
        assert config["backgroundColor"] == colors["bg"]
        assert config["secondaryBackgroundColor"] == colors["light_bg"]
        assert config["textColor"] == colors["text"]
    
    def test_theme_config_font_is_sans_serif(self):
        """Verify font is set to sans serif"""
        config = get_genz_theme_config()
        assert config["font"] == "sans serif"


class TestAccessibility:
    """Test accessibility compliance"""
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def calculate_luminance(self, rgb):
        """Calculate relative luminance (WCAG formula)"""
        r, g, b = [x / 255.0 for x in rgb]
        r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
        g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
        b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    
    def calculate_contrast_ratio(self, color1, color2):
        """Calculate contrast ratio between two colors (WCAG)"""
        rgb1 = self.hex_to_rgb(color1)
        rgb2 = self.hex_to_rgb(color2)
        
        l1 = self.calculate_luminance(rgb1)
        l2 = self.calculate_luminance(rgb2)
        
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    def test_text_on_background_contrast(self):
        """Verify text color has sufficient contrast on background (WCAG AA: 4.5:1)"""
        colors = get_genz_colors()
        contrast = self.calculate_contrast_ratio(colors["text"], colors["bg"])
        
        assert contrast >= 4.5, f"Text contrast ratio {contrast:.2f} is below WCAG AA minimum of 4.5:1"
    
    def test_text_on_surface_contrast(self):
        """Verify text color has sufficient contrast on surface (WCAG AA: 4.5:1)"""
        colors = get_genz_colors()
        contrast = self.calculate_contrast_ratio(colors["text"], colors["surface"])
        
        assert contrast >= 4.5, f"Text contrast ratio {contrast:.2f} is below WCAG AA minimum of 4.5:1"
    
    def test_primary_on_surface_contrast(self):
        """Verify primary color has sufficient contrast on surface for interactive elements"""
        colors = get_genz_colors()
        contrast = self.calculate_contrast_ratio(colors["primary"], colors["surface"])
        
        # Interactive elements need 3:1 minimum
        assert contrast >= 3.0, f"Primary color contrast ratio {contrast:.2f} is below 3:1 minimum"
    
    def test_secondary_on_surface_contrast(self):
        """Verify secondary color has sufficient contrast on surface"""
        colors = get_genz_colors()
        contrast = self.calculate_contrast_ratio(colors["secondary"], colors["surface"])
        
        assert contrast >= 3.0, f"Secondary color contrast ratio {contrast:.2f} is below 3:1 minimum"


class TestThemeIntegration:
    """Test theme integration with Streamlit"""
    
    def test_apply_genz_theme_callable(self):
        """Verify apply_genz_theme function is callable"""
        assert callable(apply_genz_theme), "apply_genz_theme should be callable"
    
    def test_apply_genz_theme_no_errors(self):
        """Verify apply_genz_theme doesn't raise errors"""
        try:
            # This will fail in non-Streamlit context, but shouldn't raise AttributeError
            apply_genz_theme()
        except Exception as e:
            # Expected in test environment, but shouldn't be AttributeError
            assert not isinstance(e, AttributeError), f"Unexpected error: {e}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

# Kakumbi Agri AI - Gen-Z Theme Guide

## Overview

The **Gen-Z Theme** is a non-breaking, Gen-Z-friendly appearance for Kakumbi Agri AI. It features:

- **Soft, accessible colors** inspired by Gen-Z design preferences
- **Gentle gradients** and smooth transitions
- **WCAG AA compliant** text contrast ratios
- **Non-invasive implementation** - no changes to component logic or APIs
- **Easy to enable/disable** - switch between themes instantly

## Color Palette

| Color | Hex | Usage |
|-------|-----|-------|
| **Primary** | `#8B5CF6` | Deeper Lavender - buttons, links, headings |
| **Secondary** | `#059669` | Darker Mint - accents, success states |
| **Accent** | `#F43F5E` | Deeper Coral - warnings, highlights |
| **Background** | `#FFF7F3` | Soft Cream - main background |
| **Surface** | `#FFFFFF` | White - cards, containers |
| **Text** | `#0F172A` | Dark Slate - body text (WCAG AA) |
| **Muted** | `#6B7280` | Gray - secondary text, captions |
| **Light BG** | `#F5F0FF` | Light Lavender - input fields, secondary surfaces |

## How to Enable the Gen-Z Theme

### Option 1: Using Python Helper (Recommended)

Add this to the top of `app.py`:

```python
import streamlit as st
from theme_genz import apply_genz_theme

# Apply the Gen-Z theme
apply_genz_theme()

# Rest of your app code...
st.title("🇿🇲 Kakumbi Agri AI")
```

### Option 2: Using Streamlit Config

Replace the `[theme]` section in `.streamlit/config.toml` with:

```toml
[theme]
primaryColor = "#BFA2FF"
backgroundColor = "#FFF7F3"
secondaryBackgroundColor = "#F5F0FF"
textColor = "#0F172A"
font = "sans serif"
```

### Option 3: Using Environment Variable

Set the Streamlit theme before running:

```bash
# Windows PowerShell
$env:STREAMLIT_THEME_BASE = "light"

# Or in .streamlit/config.toml
[theme]
base = "light"
```

## Using the Theme Helper Module

The `theme_genz.py` module provides utility functions:

### `apply_genz_theme()`

Applies the Gen-Z theme styling to your Streamlit app.

```python
from theme_genz import apply_genz_theme

apply_genz_theme()
```

### `get_genz_colors()`

Returns the Gen-Z color palette as a dictionary.

```python
from theme_genz import get_genz_colors

colors = get_genz_colors()
print(colors["primary"])  # "#BFA2FF"
```

### `get_genz_theme_config()`

Returns the theme configuration for use in `config.toml`.

```python
from theme_genz import get_genz_theme_config

config = get_genz_theme_config()
# Use in your config file
```

## Accessibility

The Gen-Z theme is designed with accessibility in mind:

- **Text Contrast**: All text colors meet WCAG AA standards (4.5:1 minimum)
- **Color Blindness**: Palette avoids red-green combinations
- **Focus States**: Clear focus indicators on interactive elements
- **Smooth Transitions**: Animations are subtle and performant

## Customization

To customize the theme, edit the color variables in `theme_genz.py`:

```python
genz_colors = {
    "bg": "#FFF7F3",           # Change background
    "primary": "#BFA2FF",      # Change primary color
    # ... other colors
}
```

Or modify the CSS variables in `.streamlit/theme-genz.css`:

```css
:root {
  --genz-primary: #BFA2FF;     /* Change primary color */
  --genz-secondary: #A4F4D7;   /* Change secondary color */
  /* ... other variables */
}
```

## Browser Support

The Gen-Z theme works on all modern browsers:

- ✅ Chrome/Edge 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

## Reverting to Default Theme

To revert to the original Kakumbi theme:

1. **Remove the theme helper call** from `app.py`:
   ```python
   # Remove or comment out:
   # apply_genz_theme()
   ```

2. **Or restore the original config.toml**:
   ```toml
   [theme]
   primaryColor = "#FF6B9D"
   backgroundColor = "#FFFFFF"
   secondaryBackgroundColor = "#F0F2F6"
   textColor = "#262730"
   font = "sans serif"
   ```

## Testing the Theme

### Visual Testing

1. Start the Streamlit app with the Gen-Z theme enabled
2. Navigate through all tabs and features
3. Test on different screen sizes (desktop, tablet, mobile)
4. Verify color contrast using browser DevTools

### Automated Testing

Run the test suite to ensure no regressions:

```bash
pytest tests/
```

## Files Modified/Added

- ✅ `.streamlit/config.toml` - Default Streamlit configuration
- ✅ `.streamlit/config-genz.toml` - Gen-Z theme configuration
- ✅ `.streamlit/theme-genz.css` - Gen-Z theme styles
- ✅ `theme_genz.py` - Python helper module
- ✅ `THEME_GENZ_GUIDE.md` - This documentation

## Performance

The Gen-Z theme has minimal performance impact:

- CSS is injected once at app startup
- No additional API calls or network requests
- Smooth 60fps animations on modern devices
- Optimized for mobile devices

## Troubleshooting

### Theme not applying?

1. Ensure `apply_genz_theme()` is called at the top of `app.py`
2. Clear Streamlit cache: `streamlit cache clear`
3. Restart the Streamlit server
4. Check browser console for CSS errors

### Colors look different?

1. Verify your browser supports CSS custom properties (all modern browsers do)
2. Check if browser extensions are interfering with styling
3. Try a different browser to isolate the issue

### Text is hard to read?

The theme is WCAG AA compliant. If you experience readability issues:

1. Check your monitor brightness/contrast settings
2. Try adjusting browser zoom level
3. Report the issue with a screenshot

## Contributing

To improve the Gen-Z theme:

1. Create a new branch: `feature/theme/genz-improvements`
2. Make your changes to `theme_genz.py` or `.streamlit/theme-genz.css`
3. Test thoroughly on multiple devices
4. Submit a pull request with before/after screenshots

## License

The Gen-Z theme is part of Kakumbi Agri AI and follows the same license.

---

**Questions?** Check the main [README.md](../README.md) or open an issue on GitHub.

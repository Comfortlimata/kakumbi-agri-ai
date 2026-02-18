# Kakumbi Agri AI - Gen-Z PREMIUM Theme Guide

## Overview

The **Gen-Z PREMIUM Theme** is a non-breaking, premium dark appearance for Kakumbi Agri AI. It features:

- **Dark premium background** with subtle gradient overlays
- **Colorful heading bands** - Gold (H1), Purple (H2), Teal (H3)
- **Glass-morphism cards** with backdrop blur effects
- **Premium gold accents** throughout the interface
- **Smooth animations** and hover effects
- **WCAG AA compliant** text contrast on dark backgrounds
- **Non-invasive implementation** - no changes to component logic or APIs
- **Easy to enable/disable** - switch between themes instantly

## Color Palette

| Color | Hex | Usage |
|-------|-----|-------|
| **Gold** | `#F59E0B` | Primary accent - buttons, H1 headings, links |
| **Purple** | `#7C3AED` | Secondary accent - H2 headings, selected tabs |
| **Teal** | `#0D9488` | Tertiary accent - H3 headings, success states |
| **Pink** | `#EC4899` | Highlight accent - H4, warnings |
| **Background** | `#0F0F23` | Deep dark - main background |
| **Surface** | `#1A1A2E` | Dark surface - cards, sidebar |
| **Text** | `#F8FAFC` | Light slate - body text |
| **Muted** | `#94A3B8` | Gray - secondary text |

## How to Enable the Gen-Z PREMIUM Theme

### Option 1: Using Python Helper (Recommended)

Add this to the top of `app.py`:

```python
import streamlit as st
from theme_genz import apply_genz_premium_theme

# Apply the Gen-Z PREMIUM theme
apply_genz_premium_theme()

# Rest of your app code...
st.title("🇿🇲 Kakumbi Agri AI")
```

### Option 2: Using Streamlit Config

Replace the `[theme]` section in `.streamlit/config.toml` with:

```toml
[theme]
primaryColor = "#F59E0B"
backgroundColor = "#0F0F23"
secondaryBackgroundColor = "#1A1A2E"
textColor = "#F8FAFC"
font = "sans serif"
```

Or copy from `.streamlit/config-genz-premium.toml`.

### Option 3: Add CSS Class Manually

Add the class `theme--genz-premium` to your body element or main container:

```html
<body class="theme--genz-premium">
```

In Streamlit, the helper function does this automatically.

## Using the Theme Helper Module

The `theme_genz.py` module now provides premium theme utilities:

### `apply_genz_premium_theme()`

Applies the Gen-Z PREMIUM theme styling to your Streamlit app.

```python
from theme_genz import apply_genz_premium_theme

apply_genz_premium_theme()
```

### `get_genz_premium_colors()`

Returns the Gen-Z PREMIUM color palette as a dictionary.

```python
from theme_genz import get_genz_premium_colors

colors = get_genz_premium_colors()
print(colors["gold"])   # "#F59E0B"
print(colors["purple"]) # "#7C3AED"
```

### `get_genz_premium_theme_config()`

Returns the theme configuration for use in `config.toml`.

```python
from theme_genz import get_genz_premium_theme_config

config = get_genz_premium_theme_config()
# Returns: {"primaryColor": "#F59E0B", "backgroundColor": "#0F0F23", ...}
```

## Visual Features

### 1. Colorful Heading Bands

| Element | Style | Description |
|---------|-------|-------------|
| **H1** | Gold gradient band | Full-width, centered, with ✨ decorators |
| **H2** | Purple gradient band | Left-aligned, gold left border |
| **H3** | Teal gradient band | Left-aligned, pink left border |
| **H4** | Pink underline | Pink text with bottom border |

### 2. Premium Glass Cards

All containers have:
- Glass-morphism effect (backdrop blur)
- Subtle gradient background
- Gold accent on hover
- Lift animation on interaction
- Rotating accent colors (nth-child)

### 3. Visual Repositioning

CSS-only repositioning includes:
- Sidebar elements reordered with flex order
- Premium badge added to branding
- Tab layout with wrap and equal spacing
- Alternating content alignment

### 4. Premium Button Styling

- Gold gradient background
- Dark text for contrast
- Uppercase lettering
- Scale and lift animations
- Glow effect on hover/focus

## Theme Switching

You can easily switch between themes:

```python
# For standard Gen-Z theme (light)
from theme_genz import apply_genz_theme
apply_genz_theme()

# For premium Gen-Z theme (dark)
from theme_genz import apply_genz_premium_theme
apply_genz_premium_theme()
```

## Files Included

| File | Description |
|------|-------------|
| `.streamlit/theme-genz-premium.css` | Full CSS styles for premium theme |
| `.streamlit/config-genz-premium.toml` | Streamlit config for premium colors |
| `theme_genz.py` | Python helper with `apply_genz_premium_theme()` |
| `THEME_GENZ_PREMIUM_GUIDE.md` | This documentation |

## Rollback Instructions

To disable the premium theme and return to default:

1. **If using Python helper:** Remove or comment out `apply_genz_premium_theme()`
2. **If using config.toml:** Restore original theme values or copy from `config.toml.backup`
3. The default theme will automatically apply

## Browser Compatibility

- ✅ Chrome 88+ (full support)
- ✅ Firefox 78+ (full support)
- ✅ Safari 14+ (full support)
- ✅ Edge 88+ (full support)
- ⚠️ Older browsers: Glass effects may not display, falls back gracefully

## Accessibility Notes

- Text contrast meets WCAG AA standards (4.5:1 ratio)
- Focus states are clearly visible with glow effects
- Reduced motion: Animations respect `prefers-reduced-motion`
- Color is not the only indicator (icons and text accompany colors)

## Screenshots

### Default Theme
The original light theme with soft colors.

### Gen-Z Theme
Light pastel theme with lavender accents.

### Gen-Z PREMIUM Theme ✨
Dark premium theme with gold accents, glass cards, and colorful heading bands.

---

## Quick Comparison

| Feature | Default | Gen-Z | Gen-Z PREMIUM |
|---------|---------|-------|---------------|
| Background | White | Soft Cream | Deep Dark |
| Primary Color | Pink | Lavender | Gold |
| Cards | Plain | Soft borders | Glass effect |
| Headings | Plain text | Colored text | Gradient bands |
| Buttons | Standard | Gradient | Gold + glow |
| Dark Mode | No | No | Yes ✨ |

---

**Last Updated:** February 18, 2026
**Version:** 1.0.0
**Author:** Kakumbi Agri AI Team


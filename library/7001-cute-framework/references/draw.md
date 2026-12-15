# Drawing - Shapes, Sprites, and Text

## Push/Pop Pattern

CF uses a **state stack** for drawing properties. Always pop what you push!

```cpp
cf_draw_push_color(cf_color_red());
// Everything drawn here is red
cf_draw_circle2(cf_v2(0, 0), 50.0f, 1.0f);
cf_draw_pop_color();
// Back to previous color
```

## Drawing Shapes

### Circle

```cpp
// Using CF_Circle struct
void cf_draw_circle(CF_Circle circle, float thickness);
void cf_draw_circle_fill(CF_Circle circle);

// Using position and radius directly
void cf_draw_circle2(CF_V2 p, float r, float thickness);
void cf_draw_circle_fill2(CF_V2 p, float r);
```

### Box/Rectangle

```cpp
// Using CF_Aabb
void cf_draw_box(CF_Aabb bb, float thickness, float chubbiness);
void cf_draw_box_fill(CF_Aabb bb, float chubbiness);

// Using 4 corner points
void cf_draw_box2(CF_V2 p0, CF_V2 p1, CF_V2 p2, CF_V2 p3, float thickness, float chubbiness);
void cf_draw_box_fill2(CF_V2 p0, CF_V2 p1, CF_V2 p2, CF_V2 p3, float chubbiness);

// Rounded corners
void cf_draw_box_rounded_fill(CF_Aabb bb, float radius);
```

Note: `chubbiness` inflates the shape, similar to corner-rounding.

### Line

```cpp
void cf_draw_line(CF_V2 p0, CF_V2 p1, float thickness);
void cf_draw_arrow(CF_V2 a, CF_V2 b, float thickness, float arrow_width);
```

### Triangle

```cpp
void cf_draw_tri(CF_V2 p0, CF_V2 p1, CF_V2 p2, float thickness, float chubbiness);
void cf_draw_tri_fill(CF_V2 p0, CF_V2 p1, CF_V2 p2, float chubbiness);
```

### Quad

```cpp
// Using CF_Aabb
void cf_draw_quad_fill(CF_Aabb bb, float chubbiness);

// Using 4 corner points
void cf_draw_quad_fill2(CF_V2 p0, CF_V2 p1, CF_V2 p2, CF_V2 p3, float chubbiness);
```

## Colors

### Predefined Colors

```cpp
cf_color_red()
cf_color_green()
cf_color_blue()
cf_color_white()
cf_color_black()
cf_color_yellow()
cf_color_orange()
cf_color_purple()
cf_color_grey()
```

### Custom Colors

```cpp
CF_Color color = cf_make_color_rgb(255, 128, 0);      // Orange (0-255 per channel)
CF_Color color = cf_make_color_rgba(255, 0, 0, 128);  // Semi-transparent red
CF_Color color = cf_make_color_hex(0xFF8000);         // RGB hex (alpha = 1.0)
```

## Draw State Stack

### Color

```cpp
void cf_draw_push_color(CF_Color c);
CF_Color cf_draw_pop_color(void);
CF_Color cf_draw_peek_color(void);
```

### Antialiasing

```cpp
void cf_draw_push_antialias(bool antialias);
bool cf_draw_pop_antialias(void);
```

### Layer (Z-Order)

```cpp
void cf_draw_push_layer(int layer);  // Higher = drawn later (on top)
int cf_draw_pop_layer(void);
```

## Text Rendering

### Basic Text

```cpp
void cf_draw_text(const char* text, CF_V2 position, int num_chars_to_draw);
// num_chars_to_draw: -1 to draw all, or limit for typewriter effect
```

### Text Sizing

```cpp
float cf_text_width(const char* text, int num_chars_to_draw);
float cf_text_height(const char* text, int num_chars_to_draw);
CF_V2 cf_text_size(const char* text, int num_chars_to_draw);
```

### Font Loading

```cpp
cf_make_font("myfont.ttf", "MyFont");
cf_push_font("MyFont");
cf_draw_text("Hello!", cf_v2(0, 0), -1);
cf_pop_font();
```

### Font Size

```cpp
cf_push_font_size(24.0f);
cf_draw_text("Big text", cf_v2(0, 0), -1);
cf_pop_font_size();
```

## Transform Stack

Save and restore coordinate system state:

```cpp
cf_draw_push();              // Save transform
cf_draw_translate(100, 50);  // Move origin
cf_draw_rotate(angle);       // Rotate
cf_draw_scale(2.0f, 2.0f);   // Scale
// ... draw things ...
cf_draw_pop();               // Restore transform
```

## Sprites

```cpp
CF_Sprite sprite = cf_make_sprite("player.ase");
cf_sprite_update(&sprite);   // Update animation
cf_draw_sprite(&sprite);     // Draw sprite
```

## Layers and Sorting

Draw order is controlled by layers:

```cpp
cf_draw_push_layer(0);   // Background
cf_draw_box_fill(bg_box, 0);
cf_draw_pop_layer();

cf_draw_push_layer(1);   // Foreground
cf_draw_circle_fill2(cf_v2(0, 0), 50);
cf_draw_pop_layer();
```

## Common Patterns

### Drawing a Health Bar

```cpp
void draw_health_bar(CF_V2 pos, float current, float max) {
    float pct = current / max;
    CF_Aabb bg = cf_make_aabb_pos_w_h(pos, 100, 10);
    CF_Aabb fg = cf_make_aabb_pos_w_h(pos, 100 * pct, 10);

    cf_draw_push_color(cf_color_grey());
    cf_draw_box_fill(bg, 2);
    cf_draw_pop_color();

    cf_draw_push_color(cf_color_red());
    cf_draw_box_fill(fg, 2);
    cf_draw_pop_color();
}
```

### Drawing with Offset

```cpp
void draw_centered_at(CF_V2 center) {
    cf_draw_push();
    cf_draw_translate(center.x, center.y);
    cf_draw_circle_fill2(cf_v2(0, 0), 20);  // Draws at center
    cf_draw_pop();
}
```

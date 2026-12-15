# Core - App Lifecycle and Game Loop

## Application Lifecycle

### Creating the Application

```cpp
CF_Result cf_make_app(
    const char* window_title,
    CF_DisplayID display_id,  // 0 for primary display
    int x, int y,             // Window position
    int w, int h,             // Window size in pixels
    CF_AppOptionFlags options,
    const char* argv0         // Pass argv[0]
);
```

**Common Options:**
- `CF_APP_OPTIONS_WINDOW_POS_CENTERED_BIT` - Center window on screen
- `CF_APP_OPTIONS_RESIZABLE_BIT` - Allow window resizing
- `CF_APP_OPTIONS_FULLSCREEN_BIT` - Start fullscreen

### Destroying the Application

```cpp
void cf_destroy_app(void);
```

## Game Loop

### Standard Loop Pattern

```cpp
while (cf_app_is_running()) {
    cf_app_update(NULL);           // Begin frame, process input

    // Game logic here
    update_game();
    draw_game();

    cf_app_draw_onto_screen(true); // End frame, present to screen
}
```

### Frame Callback Pattern

```cpp
void my_update(void* udata) {
    // Game logic here
}

// In main:
while (cf_app_is_running()) {
    cf_app_update(my_update);
    cf_app_draw_onto_screen(true);
}
```

## Time Management

### Delta Time

CF provides global variables for time:

```cpp
CF_DELTA_TIME            // Seconds since last frame (float)
CF_DELTA_TIME_FIXED      // Fixed timestep value (default 1/60)
CF_DELTA_TIME_INTERPOLANT // Interpolant for rendering between fixed updates
```

### Using Delta Time

```cpp
// Frame-independent movement
player_pos.x += velocity.x * CF_DELTA_TIME;
player_pos.y += velocity.y * CF_DELTA_TIME;
```

### Fixed Timestep

```cpp
cf_set_fixed_timestep(60);  // Set to 60 Hz
```

## Coordinate System

- **Origin**: Center of screen at (0, 0)
- **Y-axis**: Positive is UP (world space)
- **Units**: World units (not pixels)

Note: Mouse input uses screen space (0,0 at top-left, Y down).

### Screen Dimensions

```cpp
int w = cf_app_get_width();    // Window width in pixels
int h = cf_app_get_height();   // Window height in pixels
int canvas_w = cf_app_get_canvas_width();   // Canvas width
int canvas_h = cf_app_get_canvas_height();  // Canvas height
```

### Coordinate Conversion

```cpp
// Convert screen coords (mouse) to world coords
CF_V2 world_pos = cf_screen_to_world(cf_v2(cf_mouse_x(), cf_mouse_y()));

// Convert world coords to screen coords
CF_V2 screen_pos = cf_world_to_screen(world_position);
```

### Camera / Transform

Use push/pop with translate/rotate/scale to transform the coordinate system:

```cpp
cf_draw_push();              // Save current transform
cf_draw_translate(100, 50);  // Move coordinate system
cf_draw_rotate(CF_PI / 4);   // Rotate 45 degrees
// ... draw things ...
cf_draw_pop();               // Restore previous transform
```

## App State

```cpp
bool cf_app_is_running(void);      // Returns false when user closes window
void cf_app_signal_shutdown(void); // Request app shutdown
```

## Key Functions Reference

| Function | Description |
|----------|-------------|
| `cf_make_app` | Initialize application |
| `cf_destroy_app` | Clean up and exit |
| `cf_app_update` | Begin frame, process events |
| `cf_app_draw_onto_screen` | Present rendered frame |
| `cf_app_is_running` | Check if app should continue |
| `CF_DELTA_TIME` | Frame delta time (global) |
| `CF_DELTA_TIME_FIXED` | Fixed timestep (global) |

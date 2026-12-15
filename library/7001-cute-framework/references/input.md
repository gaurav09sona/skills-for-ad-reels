# Input - Keyboard, Mouse, and Joypad

## Keyboard Input

### Key State Functions

```cpp
bool cf_key_down(CF_KeyButton key);         // Key is held down
bool cf_key_just_pressed(CF_KeyButton key); // Key pressed this frame
bool cf_key_just_released(CF_KeyButton key);// Key released this frame
bool cf_key_repeating(CF_KeyButton key);    // Key repeating (held)
```

### Common Key Codes

```cpp
CF_KEY_A through CF_KEY_Z        // Letters
CF_KEY_0 through CF_KEY_9        // Numbers
CF_KEY_SPACE                     // Spacebar
CF_KEY_RETURN                    // Enter/Return
CF_KEY_ESCAPE                    // Escape
CF_KEY_LEFT, CF_KEY_RIGHT        // Arrow keys
CF_KEY_UP, CF_KEY_DOWN
CF_KEY_LSHIFT, CF_KEY_RSHIFT     // Shift keys
CF_KEY_LCTRL, CF_KEY_RCTRL       // Control keys
CF_KEY_TAB                       // Tab
CF_KEY_BACKSPACE                 // Backspace
```

### Example: Player Movement

```cpp
void update_player(float* x, float* y, float speed) {
    float dt = CF_DELTA_TIME;

    if (cf_key_down(CF_KEY_LEFT) || cf_key_down(CF_KEY_A)) {
        *x -= speed * dt;
    }
    if (cf_key_down(CF_KEY_RIGHT) || cf_key_down(CF_KEY_D)) {
        *x += speed * dt;
    }
    if (cf_key_down(CF_KEY_UP) || cf_key_down(CF_KEY_W)) {
        *y += speed * dt;
    }
    if (cf_key_down(CF_KEY_DOWN) || cf_key_down(CF_KEY_S)) {
        *y -= speed * dt;
    }
}
```

## Mouse Input

### Position

Mouse position is in **screen space** (0,0 at top-left, Y increases downward).

```cpp
float cf_mouse_x(void);  // X coordinate in pixels
float cf_mouse_y(void);  // Y coordinate in pixels

// Convert to world space for game logic
CF_V2 world_pos = cf_screen_to_world(cf_v2(cf_mouse_x(), cf_mouse_y()));
```

### Button State

```cpp
bool cf_mouse_down(CF_MouseButton btn);
bool cf_mouse_just_pressed(CF_MouseButton btn);
bool cf_mouse_just_released(CF_MouseButton btn);
bool cf_mouse_double_clicked(CF_MouseButton btn);
```

### Mouse Buttons

```cpp
CF_MOUSE_BUTTON_LEFT
CF_MOUSE_BUTTON_RIGHT
CF_MOUSE_BUTTON_MIDDLE
```

### Scroll Wheel

```cpp
float cf_mouse_wheel_motion(void);  // Scroll delta this frame
```

### Example: Click Detection

```cpp
void handle_click() {
    if (cf_mouse_just_pressed(CF_MOUSE_BUTTON_LEFT)) {
        // Convert screen coords to world coords
        CF_V2 click_pos = cf_screen_to_world(cf_v2(cf_mouse_x(), cf_mouse_y()));

        // Check if clicked on target (manual distance check for circles)
        float dist = cf_len(cf_sub(click_pos, target_pos));
        if (dist <= target_radius) {
            // Hit!
        }
    }
}
```

## Joypad Input

### Connection

```cpp
int cf_joypad_count(void);                    // Number of connected joypads
bool cf_joypad_is_connected(int player_index); // Check specific joypad (0-3)
```

### Buttons

```cpp
bool cf_joypad_button_down(int player_index, CF_JoypadButton btn);
bool cf_joypad_button_just_pressed(int player_index, CF_JoypadButton btn);
bool cf_joypad_button_just_released(int player_index, CF_JoypadButton btn);
```

### Joypad Buttons

```cpp
CF_JOYPAD_BUTTON_A              // A/Cross
CF_JOYPAD_BUTTON_B              // B/Circle
CF_JOYPAD_BUTTON_X              // X/Square
CF_JOYPAD_BUTTON_Y              // Y/Triangle
CF_JOYPAD_BUTTON_DPAD_UP        // D-Pad
CF_JOYPAD_BUTTON_DPAD_DOWN
CF_JOYPAD_BUTTON_DPAD_LEFT
CF_JOYPAD_BUTTON_DPAD_RIGHT
CF_JOYPAD_BUTTON_START
CF_JOYPAD_BUTTON_BACK
CF_JOYPAD_BUTTON_LEFTSTICK
CF_JOYPAD_BUTTON_RIGHTSTICK
CF_JOYPAD_BUTTON_LEFTSHOULDER
CF_JOYPAD_BUTTON_RIGHTSHOULDER
```

### Analog Sticks

```cpp
int16_t cf_joypad_axis(int player_index, CF_JoypadAxis axis);
// Returns -32768 to 32767
```

### Joypad Axes

```cpp
CF_JOYPAD_AXIS_LEFTX
CF_JOYPAD_AXIS_LEFTY
CF_JOYPAD_AXIS_RIGHTX
CF_JOYPAD_AXIS_RIGHTY
CF_JOYPAD_AXIS_TRIGGERLEFT
CF_JOYPAD_AXIS_TRIGGERRIGHT
```

### Example: Dual Input (Keyboard + Joypad)

```cpp
CF_V2 get_movement_input() {
    CF_V2 input = cf_v2(0, 0);

    // Keyboard
    if (cf_key_down(CF_KEY_LEFT))  input.x -= 1;
    if (cf_key_down(CF_KEY_RIGHT)) input.x += 1;
    if (cf_key_down(CF_KEY_UP))    input.y += 1;
    if (cf_key_down(CF_KEY_DOWN))  input.y -= 1;

    // Joypad (if connected)
    if (cf_joypad_is_connected(0)) {
        // Normalize from int16 range to -1.0 to 1.0
        float gx = cf_joypad_axis(0, CF_JOYPAD_AXIS_LEFTX) / 32767.0f;
        float gy = cf_joypad_axis(0, CF_JOYPAD_AXIS_LEFTY) / 32767.0f;

        // Apply deadzone
        if (fabsf(gx) > 0.2f) input.x = gx;
        if (fabsf(gy) > 0.2f) input.y = -gy;  // Y is inverted on joypad
    }

    // Normalize if needed
    float len = cf_len(input);
    if (len > 1.0f) {
        input = cf_mul(input, 1.0f / len);
    }

    return input;
}
```

## Text Input

For text fields and chat:

```cpp
bool cf_input_text_has_data(void);           // Check if text was entered
bool cf_input_text_get_buffer(CF_InputTextBuffer* buffer);  // Get typed text
void cf_input_text_clear(void);              // Clear input buffer

// IME (Input Method Editor) support
void cf_input_enable_ime(void);
void cf_input_disable_ime(void);
bool cf_input_is_ime_enabled(void);
```

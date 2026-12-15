# Sprites - Aseprite and Animation

## Loading Sprites

### From Aseprite Files

```cpp
CF_Sprite cf_make_sprite(const char* path);  // .ase or .aseprite
```

CF natively loads Aseprite files, preserving:
- All frames and frame durations
- Tagged animations
- Layers (flattened on load)

### From Image

```cpp
CF_Sprite sprite = cf_make_easy_sprite_from_png(const char* path);
```

## Sprite Lifecycle

```cpp
// Create
CF_Sprite player = cf_make_sprite("player.ase");

// In game loop:
cf_sprite_update(&player);  // Advance animation
cf_draw_sprite(&player);    // Render at sprite position

// When done (optional - cleaned up automatically)
cf_sprite_unload(&player);
```

## Animation Control

### Playing Animations

```cpp
void cf_sprite_play(CF_Sprite* sprite, const char* animation);
```

Animation names match Aseprite tags. If no tags, use frame indices.

### Animation State

```cpp
bool cf_sprite_is_playing(CF_Sprite* sprite, const char* animation);
bool cf_sprite_animation_finished(CF_Sprite* sprite);
int cf_sprite_frame_count(CF_Sprite* sprite);
int cf_sprite_current_frame(CF_Sprite* sprite);
```

### Animation Speed

```cpp
void cf_sprite_set_play_speed_multiplier(CF_Sprite* sprite, float multiplier);
```

### Looping

```cpp
void cf_sprite_set_loop(CF_Sprite* sprite, bool loop);
```

## Sprite Transform

### Position

```cpp
sprite.transform.p.x = 100.0f;
sprite.transform.p.y = 50.0f;

// Or set directly
sprite.transform.p = V2(100, 50);
```

### Scale

```cpp
sprite.scale.x = 2.0f;  // Double width
sprite.scale.y = 2.0f;  // Double height
```

### Rotation

```cpp
sprite.transform.r = cf_sincos(CF_PI * 0.5f);  // 90 degrees
```

### Flip

```cpp
sprite.scale.x = -1.0f;  // Flip horizontally
sprite.scale.y = -1.0f;  // Flip vertically
```

## Common Patterns

### Player Character

```cpp
typedef struct Player {
    CF_Sprite sprite;
    CF_V2 velocity;
    bool facing_right;
} Player;

void player_init(Player* p) {
    p->sprite = cf_make_sprite("player.ase");
    cf_sprite_play(&p->sprite, "idle");
    p->velocity = V2(0, 0);
    p->facing_right = true;
}

void player_update(Player* p) {
    // Handle input
    p->velocity.x = 0;
    if (cf_key_down(CF_KEY_LEFT)) {
        p->velocity.x = -100;
        p->facing_right = false;
    }
    if (cf_key_down(CF_KEY_RIGHT)) {
        p->velocity.x = 100;
        p->facing_right = true;
    }

    // Update position
    float dt = CF_DELTA_TIME;
    p->sprite.transform.p.x += p->velocity.x * dt;

    // Update animation
    if (p->velocity.x != 0) {
        if (!cf_sprite_is_playing(&p->sprite, "run")) {
            cf_sprite_play(&p->sprite, "run");
        }
    } else {
        if (!cf_sprite_is_playing(&p->sprite, "idle")) {
            cf_sprite_play(&p->sprite, "idle");
        }
    }

    // Flip based on direction
    p->sprite.scale.x = p->facing_right ? 1.0f : -1.0f;

    cf_sprite_update(&p->sprite);
}

void player_draw(Player* p) {
    cf_draw_sprite(&p->sprite);
}
```

### Animation State Machine

```cpp
typedef enum {
    STATE_IDLE,
    STATE_RUNNING,
    STATE_JUMPING,
    STATE_ATTACKING
} AnimState;

AnimState current_state = STATE_IDLE;

void update_animation(CF_Sprite* sprite, AnimState new_state) {
    if (current_state == new_state) return;

    current_state = new_state;
    switch (new_state) {
        case STATE_IDLE:
            cf_sprite_play(sprite, "idle");
            cf_sprite_set_loop(sprite, true);
            break;
        case STATE_RUNNING:
            cf_sprite_play(sprite, "run");
            cf_sprite_set_loop(sprite, true);
            break;
        case STATE_JUMPING:
            cf_sprite_play(sprite, "jump");
            cf_sprite_set_loop(sprite, false);
            break;
        case STATE_ATTACKING:
            cf_sprite_play(sprite, "attack");
            cf_sprite_set_loop(sprite, false);
            break;
    }
}
```

### One-Shot Animation

```cpp
bool playing_attack = false;

void player_attack(Player* p) {
    if (!playing_attack) {
        cf_sprite_play(&p->sprite, "attack");
        cf_sprite_set_loop(&p->sprite, false);
        playing_attack = true;
    }
}

void player_update_attack(Player* p) {
    if (playing_attack && cf_sprite_animation_finished(&p->sprite)) {
        playing_attack = false;
        cf_sprite_play(&p->sprite, "idle");
    }
}
```

## Batched Drawing

For many sprites of the same type:

```cpp
// More efficient than individual cf_draw_sprite calls
void draw_enemies(Enemy enemies[], int count) {
    for (int i = 0; i < count; i++) {
        cf_draw_sprite(&enemies[i].sprite);
    }
}
```

## Sprite Layers

Control draw order using push/pop layer:

```cpp
cf_draw_push_layer(0);  // Background
cf_draw_sprite(&background_sprite);
cf_draw_pop_layer();

cf_draw_push_layer(1);  // Characters
cf_draw_sprite(&player.sprite);
cf_draw_pop_layer();

cf_draw_push_layer(2);  // UI
cf_draw_sprite(&ui_element);
cf_draw_pop_layer();
```

## Best Practices

1. **Use Aseprite tags** for animation names
2. **Call `cf_sprite_update` every frame** even when not animating
3. **Use scale.x = -1 for flipping** instead of separate flip state
4. **Keep animations looping by default** unless one-shot
5. **Check `cf_sprite_animation_finished`** for one-shot animations
6. **Set position via transform.p** not separate x/y variables

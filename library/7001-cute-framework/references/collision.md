# Collision - Shapes and Detection

## Collision Shapes

### Circle

```cpp
CF_Circle cf_make_circle(CF_V2 pos, float radius);
```

### AABB (Axis-Aligned Bounding Box)

Multiple ways to create:

```cpp
// From min/max corners (bottom-left and top-right)
CF_Aabb cf_make_aabb(CF_V2 min, CF_V2 max);

// From position and dimensions
CF_Aabb cf_make_aabb_pos_w_h(CF_V2 pos, float w, float h);

// From center and half-extents
CF_Aabb cf_make_aabb_center_half_extents(CF_V2 center, CF_V2 half_extents);

// From top-left corner
CF_Aabb cf_make_aabb_from_top_left(CF_V2 top_left, float w, float h);
```

### Capsule

```cpp
CF_Capsule cf_make_capsule(CF_V2 a, CF_V2 b, float radius);
```

### Polygon

```cpp
void cf_make_poly(CF_Poly* p);  // Initialize, then set verts/count
```

### Ray

```cpp
CF_Ray cf_make_ray(CF_V2 start, CF_V2 direction_normalized, float length);
```

## Collision Detection

### Shape vs Shape

Use `cf_X_to_Y` functions for boolean collision checks:

```cpp
bool cf_circle_to_circle(CF_Circle A, CF_Circle B);
bool cf_circle_to_aabb(CF_Circle A, CF_Aabb B);
bool cf_circle_to_capsule(CF_Circle A, CF_Capsule B);
bool cf_circle_to_poly(CF_Circle A, const CF_Poly* B, const CF_Transform* bx);

bool cf_aabb_to_aabb(CF_Aabb A, CF_Aabb B);
bool cf_aabb_to_capsule(CF_Aabb A, CF_Capsule B);
bool cf_aabb_to_poly(CF_Aabb A, const CF_Poly* B, const CF_Transform* bx);

bool cf_capsule_to_capsule(CF_Capsule A, CF_Capsule B);
bool cf_capsule_to_poly(CF_Capsule A, const CF_Poly* B, const CF_Transform* bx);

bool cf_poly_to_poly(const CF_Poly* A, const CF_Transform* ax,
                     const CF_Poly* B, const CF_Transform* bx);
```

### Point Containment

```cpp
// AABB point containment
bool cf_contains_point(CF_Aabb bb, CF_V2 p);

// For circles, check distance manually:
bool circle_contains_point(CF_Circle c, CF_V2 p) {
    return cf_len(cf_sub(p, c.p)) <= c.r;
}
```

### Ray Casting

```cpp
CF_Raycast cf_ray_to_circle(CF_Ray A, CF_Circle B);
CF_Raycast cf_ray_to_aabb(CF_Ray A, CF_Aabb B);
CF_Raycast cf_ray_to_capsule(CF_Ray A, CF_Capsule B);
CF_Raycast cf_ray_to_poly(CF_Ray A, const CF_Poly* B, const CF_Transform* bx_ptr);
```

### Raycast Result

```cpp
typedef struct CF_Raycast {
    int hit;      // 1 if hit, 0 if miss
    float t;      // Time of impact (0-1 along ray)
    CF_V2 n;      // Normal at impact point
} CF_Raycast;
```

## Collision Response

### Manifold Generation

For detailed collision info (penetration depth, contact points):

```cpp
CF_Manifold cf_circle_to_circle_manifold(CF_Circle A, CF_Circle B);
CF_Manifold cf_circle_to_aabb_manifold(CF_Circle A, CF_Aabb B);
CF_Manifold cf_aabb_to_aabb_manifold(CF_Aabb A, CF_Aabb B);
// ... etc for other shape pairs
```

### Manifold Structure

```cpp
typedef struct CF_Manifold {
    int count;              // Number of contact points (0-2)
    float depths[2];        // Penetration depths
    CF_V2 contact_points[2];
    CF_V2 n;                // Collision normal
} CF_Manifold;
```

### Separating Colliding Objects

```cpp
CF_Manifold m = cf_circle_to_aabb_manifold(player, wall);
if (m.count > 0) {
    // Push player out by penetration depth
    player.p.x += m.n.x * m.depths[0];
    player.p.y += m.n.y * m.depths[0];
}
```

## Common Patterns

### Player vs Walls

```cpp
void resolve_wall_collision(CF_Circle* player, CF_Aabb walls[], int wall_count) {
    for (int i = 0; i < wall_count; i++) {
        CF_Manifold m = cf_circle_to_aabb_manifold(*player, walls[i]);
        if (m.count > 0) {
            player->p.x += m.n.x * m.depths[0];
            player->p.y += m.n.y * m.depths[0];
        }
    }
}
```

### Bullet vs Enemies

```cpp
void check_bullet_hits(CF_Circle bullet, Enemy enemies[], int count) {
    for (int i = 0; i < count; i++) {
        if (cf_circle_to_circle(bullet, enemies[i].hitbox)) {
            enemies[i].take_damage(10);
            destroy_bullet();
            break;
        }
    }
}
```

### Mouse Click Detection

```cpp
void handle_click(CF_V2 click_pos, Button buttons[], int count) {
    for (int i = 0; i < count; i++) {
        if (cf_contains_point(buttons[i].bounds, click_pos)) {
            buttons[i].on_click();
            break;
        }
    }
}
```

## Broadphase Optimization

For many objects, check AABB overlap first:

```cpp
CF_Aabb get_circle_aabb(CF_Circle c) {
    CF_V2 min = cf_sub(c.p, cf_v2(c.r, c.r));
    CF_V2 max = cf_add(c.p, cf_v2(c.r, c.r));
    return cf_make_aabb(min, max);
}

bool might_collide(CF_Circle a, CF_Circle b) {
    // Quick AABB check before expensive circle check
    CF_Aabb a_bb = get_circle_aabb(a);
    CF_Aabb b_bb = get_circle_aabb(b);
    return cf_aabb_to_aabb(a_bb, b_bb);
}
```

## Shape Transformation

### Moving Shapes

```cpp
// Most shapes have their position as a member
player_circle.p.x += velocity.x * dt;
player_circle.p.y += velocity.y * dt;

// AABB has min/max, so move both
player_aabb.min = cf_add(player_aabb.min, velocity);
player_aabb.max = cf_add(player_aabb.max, velocity);
```

### AABB Utilities

```cpp
float cf_width(CF_Aabb bb);     // Get width
float cf_height(CF_Aabb bb);    // Get height
CF_V2 cf_center(CF_Aabb bb);    // Get center point
bool cf_overlaps(CF_Aabb a, CF_Aabb b);  // Check overlap
```

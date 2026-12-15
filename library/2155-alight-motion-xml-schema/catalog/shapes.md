# Shape Catalog
> Auto-generated from `assets/shapes/*.xml` in the decompiled APK.

**20** built-in shapes.

## All shapes

| Short | Full ID | Name | Params | Handles | Script |
|-------|---------|------|--------|---------|--------|
| `.arc` | `com.alightcreative.shapes.arc` | shape_arc | 4 | 3 | ✓ |
| `.arrow` | `com.alightcreative.shapes.arrow` | shape_arrow | 5 | 5 | ✓ |
| `.roundrect` | `com.alightcreative.shapes.callout.roundrect` | shape_callout | 4 | 11 | ✓ |
| `.circle` | `com.alightcreative.shapes.circle` | shape_circle | 1 | 8 | ✓ |
| `.line` | `com.alightcreative.shapes.line` | shape_line | 2 | 2 | ✓ |
| `.moon` | `com.alightcreative.shapes.moon` | shape_moon | 2 | 2 | ✓ |
| `.multifoil` | `com.alightcreative.shapes.multifoil` | shape_multifoil | 4 | 3 | ✓ |
| `.penta` | `com.alightcreative.shapes.penta` | shape_penta | 6 | 5 | ✓ |
| `.pie` | `com.alightcreative.shapes.pie` | shape_pie | 3 | 3 | ✓ |
| `.plus` | `com.alightcreative.shapes.plus` | shape_plus | 2 | 9 | ✓ |
| `.poly` | `com.alightcreative.shapes.poly` | shape_poly | 3 | 2 | ✓ |
| `.quad` | `com.alightcreative.shapes.quad` | shape_quad | 5 | 4 | ✓ |
| `.rect` | `com.alightcreative.shapes.rect` | shape_rect | 1 | 8 | ✓ |
| `.roundrect` | `com.alightcreative.shapes.roundrect` | shape_roundrect | 2 | 9 | ✓ |
| `.stamp` | `com.alightcreative.shapes.stamp` | shape_stamp | 4 | 9 | ✓ |
| `.star` | `com.alightcreative.shapes.star` | shape_star | 4 | 3 | ✓ |
| `.teardrop` | `com.alightcreative.shapes.teardrop` | shape_teardrop | 4 | 2 | ✓ |
| `.testshape` | `com.alightcreative.shapes.testshape` |  | 2 | 3 | ✓ |
| `.triangle` | `com.alightcreative.shapes.triangle` | shape_triangle | 4 | 3 | ✓ |
| `.wideline` | `com.alightcreative.shapes.wideline` | shape_wideline | 3 | 3 | ✓ |

## Per-shape details

### `.arc` — shape_arc

- **Full ID**: `com.alightcreative.shapes.arc`
- **File**: `arc.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `spinner` | `startAngle` | effect_param_start | `0` | -3600 | 3600 |
| `spinner` | `endAngle` | effect_param_end | `90` | -3600 | 3600 |
| `spinner` | `radius` | effect_param_radius | `100` | 0 | 2000 |
| `switch` | `closed` | effect_param_closed | `false` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `radius` | `radius` | grip |  |  |
| `s` | `startAngle` | `angle` | grip |  |  |
| `e` | `endAngle` | `angle` | grip |  |  |

### `.arrow` — shape_arrow

- **Full ID**: `com.alightcreative.shapes.arrow`
- **File**: `arrow.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `start` | effect_param_start | `0,0` |  |  |
| `point` | `end` | effect_param_end | `250,-250` |  |  |
| `spinner` | `lineWidth` | effect_param_tail_width | `40` | 0 | 2000 |
| `spinner` | `headWidth` | effect_param_head_width | `120` | 0 | 2000 |
| `spinner` | `headLength` | effect_param_head_length | `130` | 0 | 2000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `s` | `start` | `xy` | dot |  |  |
| `e` | `end` | `xy` | hollow-dot |  |  |
| `lw` | `lineWidth` | `axis` | grip |  |  |
| `hw` | `headWidth` | `axis` | grip |  |  |
| `hl` | `headLength` | `axis` | grip |  |  |

### `.roundrect` — shape_callout

- **Full ID**: `com.alightcreative.shapes.callout.roundrect`
- **File**: `calloutrr.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `100,100` | 1,1 |  |
| `point` | `tail` | effect_param_tail | `-50,150` |  |  |
| `spinner` | `cornerRadius` | effect_param_radius | `25` | 0 | 2000 |
| `spinner` | `tailWidth` | effect_param_tail_width | `40` | 0 | 2000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `cornerRadius` | `x` | grip |  |  |
| `e` | `size` | `x` |  |  |  |
| `w` | `size` | `x` |  | x |  |
| `n` | `size` | `y` |  | y |  |
| `s` | `size` | `y` |  |  |  |
| `se` | `size` | `xy` |  |  | true |
| `ne` | `size` | `xy` |  | y | true |
| `sw` | `size` | `xy` |  | x | true |
| `nw` | `size` | `xy` |  | xy | true |
| `t` | `tail` | `xy` | dot |  |  |
| `tw` | `tailWidth` | `axis` | grip |  |  |

### `.circle` — shape_circle

- **Full ID**: `com.alightcreative.shapes.circle`
- **File**: `circle.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `100,100` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `e` | `size` | `x` |  |  |  |
| `w` | `size` | `x` |  | x |  |
| `n` | `size` | `y` |  | y |  |
| `s` | `size` | `y` |  |  |  |
| `se` | `size` | `xy` |  |  | true |
| `ne` | `size` | `xy` |  | y | true |
| `sw` | `size` | `xy` |  | x | true |
| `nw` | `size` | `xy` |  | xy | true |

### `.line` — shape_line

- **Full ID**: `com.alightcreative.shapes.line`
- **File**: `line.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `p1` | effect_param_point_1 | `-100,100` |  |  |
| `point` | `p2` | effect_param_point_2 | `100,-100` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `p1` | `p1` | `xy` | dot |  |  |
| `p2` | `p2` | `xy` | hollow-dot |  |  |

### `.moon` — shape_moon

- **Full ID**: `com.alightcreative.shapes.moon`
- **File**: `moon.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `spinner` | `radius` | effect_param_radius | `100` | 0 | 2000 |
| `spinner` | `offset` | effect_param_offset | `250` | 0 | 1000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `radius` | `radius` | grip |  |  |
| `o` | `offset` | `x` | grip |  |  |

### `.multifoil` — shape_multifoil

- **Full ID**: `com.alightcreative.shapes.multifoil`
- **File**: `multifoil.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `slider` | `pointCount` | effect_param_num_points | `5` | 3 | 32 |
| `spinner` | `outerRadius` | effect_param_radius_out | `100` | 0 | 2000 |
| `spinner` | `innerRadius` | effect_param_radius_in | `50` | 0 | 2000 |
| `spinner` | `offsetAngle` | effect_param_angle | `0` | -3600 | 3600 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `in` | `innerRadius` | `radius` | grip |  |  |
| `out` | `outerRadius` | `radius` | grip |  |  |
| `a` | `offsetAngle` | `angle` | grip |  |  |

### `.penta` — shape_penta

- **Full ID**: `com.alightcreative.shapes.penta`
- **File**: `penta.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `p1` | effect_param_point_1 | `-100,-100` |  |  |
| `point` | `p2` | effect_param_point_2 | `0,-100` |  |  |
| `point` | `p3` | effect_param_point_3 | `0,0` |  |  |
| `point` | `p4` | effect_param_point_4 | `100,100` |  |  |
| `point` | `p5` | effect_param_point_5 | `-100,100` |  |  |
| `switch` | `closed` | effect_param_closed | `true` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `p1` | `p1` | `xy` | hollow-dot |  |  |
| `p2` | `p2` | `xy` | hollow-dot |  |  |
| `p3` | `p3` | `xy` | hollow-dot |  |  |
| `p4` | `p4` | `xy` | hollow-dot |  |  |
| `p5` | `p5` | `xy` | hollow-dot |  |  |

### `.pie` — shape_pie

- **Full ID**: `com.alightcreative.shapes.pie`
- **File**: `pie.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `spinner` | `startAngle` | effect_param_start | `45` | -3600 | 3600 |
| `spinner` | `endAngle` | effect_param_end | `90` | -3600 | 3600 |
| `spinner` | `radius` | effect_param_radius | `100` | 0 | 2000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `radius` | `radius` | grip |  |  |
| `s` | `startAngle` | `angle` | grip |  |  |
| `e` | `endAngle` | `angle` | grip |  |  |

### `.plus` — shape_plus

- **Full ID**: `com.alightcreative.shapes.plus`
- **File**: `plus.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `100,100` |  |  |
| `spinner` | `stemSize` | effect_param_width | `50` | 0 | 2000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `e` | `size` | `x` |  |  |  |
| `w` | `size` | `x` |  | x |  |
| `n` | `size` | `y` |  | y |  |
| `s` | `size` | `y` |  |  |  |
| `se` | `size` | `xy` |  |  | true |
| `ne` | `size` | `xy` |  | y | true |
| `sw` | `size` | `xy` |  | x | true |
| `nw` | `size` | `xy` |  | xy | true |
| `ss` | `stemSize` | `x` | grip |  |  |

### `.poly` — shape_poly

- **Full ID**: `com.alightcreative.shapes.poly`
- **File**: `poly.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `slider` | `sideCount` | effect_param_num_sides | `6` | 3 | 32 |
| `spinner` | `radius` | effect_param_radius | `100` | 0 | 2000 |
| `spinner` | `offsetAngle` | effect_param_angle | `0` | -3600 | 3600 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `radius` | `radius` | grip |  |  |
| `a` | `offsetAngle` | `angle` | grip |  |  |

### `.quad` — shape_quad

- **Full ID**: `com.alightcreative.shapes.quad`
- **File**: `quad.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `p1` | effect_param_point_1 | `-100,-100` |  |  |
| `point` | `p2` | effect_param_point_2 | `50,-100` |  |  |
| `point` | `p3` | effect_param_point_3 | `100,100` |  |  |
| `point` | `p4` | effect_param_point_4 | `-100,100` |  |  |
| `switch` | `closed` | effect_param_closed | `true` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `p1` | `p1` | `xy` | hollow-dot |  |  |
| `p2` | `p2` | `xy` | hollow-dot |  |  |
| `p3` | `p3` | `xy` | hollow-dot |  |  |
| `p4` | `p4` | `xy` | hollow-dot |  |  |

### `.rect` — shape_rect

- **Full ID**: `com.alightcreative.shapes.rect`
- **File**: `rect.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `100,100` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `e` | `size` | `x` |  |  |  |
| `w` | `size` | `x` |  | x |  |
| `n` | `size` | `y` |  | y |  |
| `s` | `size` | `y` |  |  |  |
| `se` | `size` | `xy` |  |  | true |
| `ne` | `size` | `xy` |  | y | true |
| `sw` | `size` | `xy` |  | x | true |
| `nw` | `size` | `xy` |  | xy | true |

### `.roundrect` — shape_roundrect

- **Full ID**: `com.alightcreative.shapes.roundrect`
- **File**: `roundrect.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `100,100` |  |  |
| `spinner` | `cornerRadius` | effect_param_radius | `25` | 0 | 2000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `cornerRadius` | `x` | grip |  |  |
| `e` | `size` | `x` |  |  |  |
| `w` | `size` | `x` |  | x |  |
| `n` | `size` | `y` |  | y |  |
| `s` | `size` | `y` |  |  |  |
| `se` | `size` | `xy` |  |  | true |
| `ne` | `size` | `xy` |  | y | true |
| `sw` | `size` | `xy` |  | x | true |
| `nw` | `size` | `xy` |  | xy | true |

### `.stamp` — shape_stamp

- **Full ID**: `com.alightcreative.shapes.stamp`
- **File**: `stamp.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `150,150` |  |  |
| `spinner` | `cornerRadius` | effect_param_radius | `5` | 0 | 2000 |
| `spinner` | `perforationSize` | effect_param_perfsize | `40` | 0 | 500 |
| `spinner` | `perforationSpacing` | effect_param_spacing | `20` | 0 | 500 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `r` | `cornerRadius` | `x` | grip |  |  |
| `e` | `size` | `x` |  |  |  |
| `w` | `size` | `x` |  | x |  |
| `n` | `size` | `y` |  | y |  |
| `s` | `size` | `y` |  |  |  |
| `se` | `size` | `xy` |  |  | true |
| `ne` | `size` | `xy` |  | y | true |
| `sw` | `size` | `xy` |  | x | true |
| `nw` | `size` | `xy` |  | xy | true |

### `.star` — shape_star

- **Full ID**: `com.alightcreative.shapes.star`
- **File**: `star.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `slider` | `pointCount` | effect_param_num_points | `5` | 3 | 32 |
| `spinner` | `outerRadius` | effect_param_radius_out | `100` | 0 | 2000 |
| `spinner` | `innerRadius` | effect_param_radius_in | `50` | 0 | 2000 |
| `spinner` | `offsetAngle` | effect_param_angle | `0` | -3600 | 3600 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `in` | `innerRadius` | `radius` | grip |  |  |
| `out` | `outerRadius` | `radius` | grip |  |  |
| `a` | `offsetAngle` | `angle` | grip |  |  |

### `.teardrop` — shape_teardrop

- **Full ID**: `com.alightcreative.shapes.teardrop`
- **File**: `teardrop.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `spinner` | `radius` | effect_param_radius | `100` | 0 | 2000 |
| `spinner` | `tail` | effect_param_tail | `200` | 0 | 5000 |
| `spinner` | `squeeze` | effect_param_squeeze | `2.5` | 1 | 10 |
| `spinner` | `tailWidth` | effect_param_width | `0` | 0 | 100 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `radius` | `radius` | `x` | grip |  |  |
| `tail` | `tail` | `y` | grip | y |  |

### `.testshape` — 

- **Full ID**: `com.alightcreative.shapes.testshape`
- **File**: `testshape.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `size` | effect_param_size | `100,100` |  |  |
| `switch` | `test` | TEST | `false` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `sizeHandle` | `size` | `xy` |  |  |  |
| `e` | `size` | `x` |  |  |  |
| `s` | `size` | `y` |  |  |  |

### `.triangle` — shape_triangle

- **Full ID**: `com.alightcreative.shapes.triangle`
- **File**: `triangle.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `p1` | effect_param_point_1 | `-100,100` |  |  |
| `point` | `p2` | effect_param_point_2 | `0,-100` |  |  |
| `point` | `p3` | effect_param_point_3 | `100,100` |  |  |
| `switch` | `closed` | effect_param_closed | `true` |  |  |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `p1` | `p1` | `xy` | hollow-dot |  |  |
| `p2` | `p2` | `xy` | hollow-dot |  |  |
| `p3` | `p3` | `xy` | hollow-dot |  |  |

### `.wideline` — shape_wideline

- **Full ID**: `com.alightcreative.shapes.wideline`
- **File**: `wideline.xml`
- **Has script**: yes (getHandles, getPath)

#### Parameters

| Type | ID | Label | Default | Min | Max |
|------|----|-------|---------|-----|-----|
| `point` | `start` | effect_param_start | `0,0` |  |  |
| `point` | `end` | effect_param_end | `250,-250` |  |  |
| `spinner` | `lineWidth` | effect_param_width | `40` | 0 | 2000 |

#### Handles

| ID | Param | Type | Icon | Invert | Lock ratio |
|----|-------|------|------|--------|------------|
| `s` | `start` | `xy` | dot |  |  |
| `e` | `end` | `xy` | hollow-dot |  |  |
| `lw` | `lineWidth` | `axis` | grip |  |  |


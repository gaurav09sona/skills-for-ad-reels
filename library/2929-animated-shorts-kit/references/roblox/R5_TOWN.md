# The Roblox town (what's ready) — code/src/engine/kits/suburb/
A Roblox town is not "a few identical houses": brick and siding, white window frames, gabled roofs, shutters, porches, mailboxes,
fire hydrants, white picket fences, gutters, house numbers, flower pots, attic windows. All of that is in here.

| Component | File | Options / notes |
|---|---|---|
| `<Suburb />` the street | suburb.tsx | 400 m street, 54 houses, 2 intersections (`CROSS_X`), water tower, church, power poles with wires, trees, lamps. `night`, `lampsOff`, `shops`. Lots: `houseLot(i)`, sidewalk/road: `SUBURB` |
| `<Shops />` | shops.tsx (or `<Suburb shops />`) | 2 shop fronts on the street: SUNNY MART grocery + SWEET BEAN bakery-café — **outside only** |
| `<House h={{p, night, lamps, tv, open}} />` the full house | house.tsx, houseMats.ts | kid's bedroom 5×8 m + open plan kitchen / dining / living 8×8 m: plank floors, kitchen tiles, wallpaper, baseboards, a real kitchen (sink, oven, hob, hood, fridge with drawings), sofa with cushions, rugs, curtains, hundreds of small objects. Light: `rbxhouse` |
| `<Bedroom r={{kind: 'kids' \| 'parents' \| 'kitchen', p}} />` small rooms | bedroom.tsx | quick single rooms (used in the final film). `Lying`, `Blanket`, `Duvet`, `Notes` (music notes in the air). Light: `rbxdayin` / `rbxkitchen` |
| `<IceCreamTruck t={{p, ry, doors, lights, driver}} />` | icecream.tsx | headlights are eyes, "WATCH FOR CHILDREN" on the back, plate FRZ 666, freezer doors (`doors`), frozen kids inside |
| `<RCar p ry col />`, `<SkyDome night />` | suburb.tsx | parked cars, sky |
| street / room props | streetprops.tsx, roomprops.tsx | hydrants, mailboxes, bins, signs, lamps, furniture, clutter |
| window views | `code/public/house/view_a.jpg`, `view_b.jpg` | a photo of our own street behind the glass |

Examples: `02_roblox_midnight` (night street + truck + small rooms), `04_roblox_day_house` (day street + full house + shops),
`03_roblox_10s` (two characters on the street, 10 s).

## What is NOT here (you build it, the same way — R7)
A school, a hospital, the inside of a shop, a forest, a beach, a castle… A video that gets millions of views will need some of these.
If we built all of it and handed it to everyone, every video would happen in the same town and look like a copy. **This is a base.**
Build in the same style: real materials (wood, brick, fabric, not one flat colour), small details, soft Roblox light.
Add each new kit to `engine/kits/` so every next video can use it.

# How it should look: the visual guide

Vince's guide (December 22, 2026) for the gym and every picture of him: the app, the stills and the
videos. It refines what is there. It is **not** a redesign: keep the gym's layout, equipment,
architecture, textures and character, and choose small, deliberate improvements over dramatic ones.

**The goal:** high-quality, realistic scientific visualization. The gym is a real, well-kept training
place, closer to an architect's rendering than to a video game. He always gets the most attention;
the room is detailed, and second to him.

In short: high detail with little visual noise, real materials, natural light under control, held-back
color, and everything the same from one scene to the next.

## 1. Materials and textures
- Keep the brick, wood, concrete, metal and the rest. The traditional brick is a favorite: never
  remove it or simplify it.
- Real surface detail, with less exaggerated bumps, contrast, artificial pattern and sharpness.
- Physically based materials: a believable color, roughness and shine for each.
- Materials differ from each other the way real ones do. No repeating tiles you can spot.

## 2. Shine
- Less gloss, above all on metal. Controlled reflections: not everything glossy, not everything dead flat.
- Metal, glass, wood, rubber and concrete each answer the light in their own way.

## 3. Light and color
- Balanced, natural light. Less orange, red and yellow, without losing the gym's warmth.
- Soft shadows, with corners and contact points a little darker, as they really are.
- No blown-out surfaces, no harsh highlights, no shadows that swallow everything.
- The same light from every angle and in every scene.

## 4. Rendering
- Bounced light, soft contact shadows and true material response.
- Exposure that keeps detail in the brightest and the darkest parts.
- No heavy contrast, false saturation or strong color grading.
- The same quality in every exercise and room.

## 5. Camera
- Frame him on purpose; he is the main thing in every picture.
- Natural perspective and distance, and the same proportions from every angle.
- A little depth between him and the room is fine; heavy blur is not.
- Equipment never blocks him or the muscles that matter.

## How the gym does this
- The light is baked into pictures (`export.py`), bounced light and soft shadows included. A baked
  picture freezes whatever it shows, so **no reflection is ever baked**.
- Shine is drawn live and moves with the viewer (`METAL` in `app/figure/gym3d.js`), a different
  amount for each material.
- Still to do from this guide: go through each lift's camera so nothing in the gym stands in front of
  him (from some sides of the deadlift, the plate stack and a post do).

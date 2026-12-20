# Drawing and reviewing pixel art

**English** · [简体中文](art.zh-CN.md)

## Choose reference art

Open the user’s references, approved art of the same kind, and the intended ground or background. Choose examples closest to the target camera angle, use, and display scale. Measure the visible subject in pixels. Identify the contact point, overlaps, and brightest area. Preserve real size differences. Compare props and characters side by side before settling on proportions. Keep reusable project art separate from external references used for observation.

## Build the image in stages

1. **Silhouette.** Block in a solid shape. Check negative space, notches, grips, soles, and entrances. Confirm the object reads at 1× before adding detail.
2. **Planes and perspective.** Establish the centerline, top, and facing planes from the project camera. Check parallel edges and corners on boxes and the near and far rims of round openings. For characters, establish head-to-body ratio, balance, and limb direction. Overhead props and front-facing buildings may follow different conventions.
3. **Flat colors.** Choose a material base for each surface. Establish a clear subject, supporting materials, and focal point. Share materials across neighboring props. Adjust the size of the main color shapes to clarify form.
4. **Light and shade.** Separate lit and shaded planes. Use short occlusion marks at overlaps. Check whether a shadow layer or runtime AO darkens the same area twice. In grayscale, inspect the silhouette, depth, and recesses. When the engine draws outlines, retain internal structure lines and leave the outer contour to the engine.
5. **Material cues.** Keep broad stone faces and chip the corners. Place short metal highlights beside dark grooves. Follow the grain of wood, mark folds and page stacks on paper, and break up reflections on glaze. Merge distracting specks into neighboring clusters. Keep small details with a purpose, such as eye highlights or rivets.
6. **Separate parts.** Use layers for structure and occlusion. Export parts separately when they require independent movement, reuse, materials, states, or draw order. For a brazier, place the flame between the back and front rims so the front rim covers its base. Animate just the moving parts and reuse the static body. Record relative anchors, pixel offsets, and draw order for the delivered components.

## Animation

Keep the approved facing direction and proportions. Draw contact, anticipation, release, and recovery poses first. Assign hold times and in-betweens next. Lock contact points and watch for sliding feet or drifting attachments. Inspect adjacent frames, extremes, the loop seam, and playback at the intended speed. Check hit timing and telegraph coverage against gameplay. If you inspected only a frame sheet, say that playback timing remains unverified.

## Review and iterate

| What you see | What to check first |
|---|---|
| The object reads only when enlarged | Silhouette, proportions, and negative space |
| Flat colors read well but details look muddy | Reduce evenly spaced lines and specks. Merge planes with similar values. |
| Layers look good in isolation but the focal point disappears | Hide layers from the top down until the obscured feature returns. |
| Assets look inconsistent together | Pixel density, perspective, light direction, contour weight, and highlight area |
| Tiles form a visible grid or bright seams | Repeat at native size. Inspect repeating borders, inside and outside corners, and values across seams. |
| Animation flickers | Align anchors. Check contour jumps, mirrored poses, and highlight positions. |

Compare before and after on the same background with the same camera and neighboring assets. Judge readability at 1×. Enlarge to inspect stair steps, clusters, and seams. Fix the first stage where the issue appears before adding effects. Review the image visually after numeric checks pass.

# Regional landmark validation

Use this method for every part in the anatomy pass. Use the approved drawing for character proportions, a labeled anatomical view for the underlying structure and the [topology map](edge-loops.md) for edge routing. Keep the original silhouette and whole-body measurements as independent checks.

## Make the comparison

1. Identify visible homologous landmarks on the drawing and on matched orthographic views of the baseline and candidate. Match pose and view first. Use a reliable anchor for translation and an independent span for scale. Choose these before measuring the feature being changed. If the span itself changed, use a stable neighboring span and cross-check at full-body scale.
2. Scale each crop uniformly to the same span and align the anchors. Keep aspect ratio. Do not stretch either axis or align the feature under test away. Show reference, before and after in that order with common guides and marked scale endpoints. Repeat in another relevant view for depth. Never compare lengths across mismatched views.
3. For each distance record measured length divided by that panel's scale span. Report the reference and model ratios and their difference. Relative difference is 100 × (model ratio / reference ratio − 1) percent when the reference is nonzero. For contact, angles and offsets, report signed differences in suitable units. Keep raw landmarks, source dimensions and camera settings.
4. Compare the locations, order and direction of anatomical structures with the labeled anatomy reference. Check shape between sampled points. Inspect both sides at rest and during relevant movement. Distinguish a proportion error from pose, lens, lighting, clothing or occlusion. Estimate uncertainty from line thickness and pixel resolution. Record justified stylization and unresolved discrepancies. No universal numerical threshold certifies every body part.
5. Repeat after corrections and on the final saved body. Check neighbors and the whole figure. If a landmark is hidden, identify a visible alternative or document the missing measurement. Never infer an exact joint center from a clothed silhouette.

**Face example.** In a front view, scale to equal neck width at the same straight section above the collar, then align pupil midpoints. Mark the reference chin line. Compare eye-to-chin height, temple width excluding ears and lower cheek width at the same fraction of eye-to-chin height, each divided by neck width. These ratios diagnose face size relative to neck size. Separately normalize by eye-to-chin height to inspect shape. Keep those two tests distinct.

## Regional starting points

Choose visible alternatives when pose or framing requires them. Use widths perpendicular to the local limb axis. Measure paired cross-sections at the same fractional station. Follow the anatomy guide's order.

| Part | Align at | Scale by | Compare |
|---|---|---|---|
| Mouth | Facial midline at nose base | Pupil spacing | Corner span, lip line height, lower lip projection in profile |
| Jaw line | Pupil midpoint | Neck width | Eye-to-chin height, cheek and temple widths, angle below ear |
| Cheeks | Pupil midpoint | Pupil spacing | Cheekbone breadth, lower cheek taper, projection |
| Eye socket | Nasal root | Temple width | Inner and outer corners, aperture height, upper rim depth |
| Spherical eye | Lid corners' midpoint | Lid opening width | Iris exposure, sclera margins, profile projection |
| Eyebrow | Pupil center | Eye opening width | Brow clearance, arch peak and tail position |
| Ear | Eye line at temple | Eye-to-chin height | Rim and lobe heights, tilt, rearward offset |
| Nose | Nasal root | Eye-to-chin height | Bridge break, tip projection and base width |
| Armpit | Shoulder tip | Shoulder breadth | Fold depth, chest insertion and clearance on lift |
| Shoulder | Suprasternal notch | Head width | Shoulder span, clavicle slope, deltoid cap |
| Chest area | Suprasternal notch | Shoulder breadth | Rib cage breadth, side depth and lower rib level |
| Upper arm | Shoulder tip | Shoulder breadth | Elbow distance, mid-arm width and taper |
| Elbow | Elbow crease | Mid-arm width | Joint breadth, elbow point and inside fold |
| Lower arm | Elbow point | Upper arm length | Wrist distance, bulge location and taper |
| Lower arm to wrists | Hand cuff center | Palm width | Wrist width and depth, forearm tangent, cuff alignment |
| Abdomen | Lower rib midpoint | Rib cage width | Abdominal projection, taper and pelvic transition |
| Upper back | Base of neck | Shoulder breadth | Scapular spacing, trapezius slope and projection |
| Lower back | Top of sacrum | Pelvic width | Lumbar depth and transition into flanks |
| Waist | Pelvic crest midpoint | Pelvic width | Minimum width, level and profile depth |
| Crotch | Pelvis center at hip level | Hip breadth | Bridge height, inner thigh spacing and leg openings |
| Thigh contours | Hip landmark | Hip breadth | Inner and outer sweep at matched stations |
| Glutes | Sacral midpoint | Pelvic width | Rear projection, crease height and lateral fullness |
| Upper leg | Outer hip landmark | Hip breadth | Knee distance, femur direction and thigh widths |
| Knee | Patella center | Mid-thigh width | Joint width, patella projection and rear crease |
| Lower leg | Knee center | Upper leg length | Ankle distance, calf peak position and shin taper |
| Ankle | Heel contact | Foot length | Ankle width, relative heights of both ankle bones, Achilles taper |
| Foot | Heel contact and floor | Lower leg length | Foot length, ball contact, arch rise, toe lift and toe-box width |

Also check the neck from ear base to clavicle against head width and the fingers against palm width and the intact hand template. For profile-only views select a visible span in that same view. Reserve exact anatomical distances for visible points or verified 3D landmarks.

## Produce the evidence

For distances, run `python scripts/compare_landmarks.py INPUT.json OUTPUT.png` from the skill directory with Pillow 10.1 or newer. Use tightly cropped, upright, matched views. Mark pixel coordinates from the top left. Image paths are relative to the JSON. Supply the reference first, then the baseline and candidate. Use a separate file for each view. Keep labels short. This illustrative input uses two panels to show the format. Add the candidate as a third panel and substitute the actual measured points.

```json
{
  "scale_name": "Neck width",
  "panels": [
    {"label":"Reference", "image":"reference.png", "anchor":[268,234],
     "span":[[185,420],[350,420]],
     "measures":{"Eye to chin":[[268,234],[268,440]], "Temples":[[110,182],[426,182]]}},
    {"label":"Before", "image":"before.png", "anchor":[500,273],
     "span":[[268,718],[733,718]],
     "measures":{"Eye to chin":[[500,273],[500,767]], "Temples":[[85,150],[916,150]]}}
  ]
}
```

The tool draws the scale span in teal and the anchor height as a dashed guide. It writes the plate and a sibling `.ratios.json` report. Verify the marks manually. It measures straight segments and cannot identify anatomy, choose correct landmarks or decide acceptance. Record angles, signed offsets, motion and occlusions separately. An equivalent measured plate is acceptable.

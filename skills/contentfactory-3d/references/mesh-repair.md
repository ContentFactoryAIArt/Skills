# Repair a mesh component

Pin the original asset, file and SHA-256. For a GLB, inspect its mesh nodes with `blender_model_inspect`. For an FBX requiring decomposition, inspect the staged model and its face assignments as described below. Keep the reference view in which the defect is clearest and a second view that shows depth. Check whether the error comes from the camera angle, a static mesh, or a deformed pose before changing geometry.

For a scanned FBX character, capture the imported pose basis of each bone before posing. Some rigs store eye translations and corrective joint rotations there. Restore those transforms between shots and apply the new rotations on top. If a portrait shows empty eye sockets, compare the evaluated eye meshes and eye bones with their positions in the original import from the same camera.

## Assemble a complex subject from parts

1. Keep an overall reference for proportions. Identify natural joins such as a socket, seam or rigid joint. Keep continuous deforming surfaces together where splitting would introduce an exposed seam. For each unique part, record its reference or owned mesh, scale relative to the main form, attachment landmarks, material and whether it must bend. Assign each surface to the base or to a separate part so that assembly does not overlay a second copy on geometry already present.
2. Choose an intact matching part as the master when it meets the brief at delivery scale. If both counterparts lack the required detail, build one replacement master from consistent views that show its silhouette and mating edge. Derive both sides from it. An identical repeat uses another instance of the same mesh and material. For a handed pair reflect the shared geometry in the subject's local symmetry plane, then fit each copy to its own attachment. Place one-sided mechanisms only where the reference shows them. Preserve side-specific markings, fittings, wear and pose.
3. Separate static parts can reuse a pinned GLB in the scene's `models` under distinct `objectId` values and placements. For textured static geometry with an existing target node, use the [affine repair route](#apply-a-local-correction). For a saved rig, [copy an existing region, fit a donor or transfer weights](#fit-and-bind-a-replacement). A rigid donor that follows one joint uses [bone attachment](#attach-a-rigid-part-to-a-saved-rig).
4. Compare both parts **on the assembled subject** in a common pose under the same neutral light. Check apparent length against attachment landmarks, width, profile, seam height, base color, roughness and surface-detail scale. Use a whole-subject view and matched close-ups from a second angle that reveals depth. If the pair reads as two designs, revise the master or the pair's placement or materials before accepting either side. Then restore the intended pose and check the moving seams.

## Choose the smallest useful change

- **Placement or proportion.** Translate, rotate or scale the existing component when its geometry is intact. An affine transform can correct a uniformly skewed component. Missing faces or fused features need a different repair.
- **An intact matching object or part exists.** Reuse a full object for a repeated assembly, or copy a single component when the rest of the object already matches. An identical repeat needs a copy. An opposite-handed counterpart may need reflection in the object's own symmetry plane. Compare attachments, fasteners, lettering, wear and other side-specific features before choosing the donor.
- **A component is embedded in a larger mesh.** Inspect the base polygons in the editable scene. For a known region, remove its selected faces using the workflow below. For inferred component boundaries, review a staged segmentation.
- **The surface itself is missing or fused.** Use a matching donor, author the missing geometry with available mesh tools, or reconstruct the part from reviewed views. Relabeling faces changes their component membership. Recovering a separated feature still requires geometry that matches the references.

## Remove selected faces from an editable scene

Discover `blender_mesh_inspect_faces`, `blender_mesh_delete_faces` and `media_processing_job_wait`. Resolve the source asset and file in the selected project and pin its SHA-256. If the model is still a GLB, export the scene as BLEND once with `blender_scene_export` and use that saved file throughout the edit.

1. Submit `blender_mesh_inspect_faces` with `sourceBlend` and wait for its JSON artifact. Omit `objectName` to list mesh counts and armatures with bone names and transforms. With an exact mesh name, set `region: {}` for a compact whole-mesh summary, or set `region.selection` to one of `faceIds`, `selectionFile`, or `bounds`. Bounds enclose polygon centroids in base object-local coordinates. Read the counts, bounds, topology digest and short boundary preview in `report.json`. Request `region.includeTopology: true` for a separate `topology.json` with the complete selected IDs, indexed vertices, polygon loops and boundary edges. Omitting `region` on a named mesh returns the legacy full-object inspection with its world transform.
2. Choose the polygons against the named object's inspection. Send a short selection as `inlineFaces.faceIds`. For a large selection, let a script download the inspection artifact and write `{"faceIds":[...]}`. Stream that file through the [project upload workflow](../../contentfactory-assets/SKILL.md) and pass its owned asset/file pin and SHA-256 as `selectionFile`. Pass the selected count as `expectedFaceCount`.
3. Submit `blender_mesh_delete_faces` with the same project, source pin and object name, plus the selection, output name and an idempotency key. Wait for the worker receipt. Check the before, deleted and after counts and retain the new BLEND output. Inspect that revision again before selecting more faces. Removing polygons creates an open boundary wherever the removed region touched retained faces.

## Fit and bind a replacement

Describe each operation on the selected MCP connection. Supply `projectId`, `outputName`, `idempotencyKey` and a `sourceBlend` pin containing `source.assetId`, `source.fileId` and `sha256`. Wait for the job, match `blenderPart.artifacts[]` by `filename`, and use its published `file` pin and digest. A topology digest identifies the mesh data within the scene. The file pin identifies the complete BLEND revision. For region tools, identify the mesh by its exact Blender name. For rig controls, use the inventory to match the imported joint's `sourceName` to the Blender bone's `name`. Express bounds, mirror planes and landmarks with `x`, `y` and `z` fields in the selected coordinate system.

- **Copy or mirror existing weighted geometry.** Use `blender_mesh_copy_region` with `region.objectName`, `region.selection.faceIds` or `region.selection.selectionFile`, and a new `objectName`. A direct copy omits `mirror`. Reflection supplies a plane with `space` (`OBJECT` or `WORLD`), `point` and `normal`. Map side-specific groups with `boneMap` entries containing `from` and `to`. The job publishes `edited.blend` and `report.json`. The report's `faceSources`, `vertexSources`, `edgeSources` and `cornerSources` map each new index to its source. Check the copied material, UV direction, normals and motion. Pin and inspect the copy before deleting a damaged region.
- **Fit measured landmarks.** Use `blender_mesh_fit_landmarks` with at least three non-collinear `landmarks` pairs, corresponding `source` and `target` positions, the saved `frame` and explicit `sourceFrame` and `targetFrame`. A frame can be `world: true`, an `objectName`, or a `bone` with `armatureName` and `boneName`. Choose `BLENDER_FIT_MODEL_RIGID` for rotation and translation. Choose `BLENDER_FIT_MODEL_UNIFORM_SCALE` when the part may be resized. For one-bone attachment, choose a target bone frame and `BLENDER_FIT_OUTPUT_BONE_LOCAL`, then pass the resulting row-major `boneLocalMatrix` to the attachment job. For static node repair, use `BLENDER_FIT_OUTPUT_GLTF_NODE_LOCAL` and its column-major `matrix`. Inspect `pointResiduals`, `rmsResidual`, `maximumResidual` and `uniformScale`. Choose better-spaced landmarks when the fit is degenerate.
- **Bind a flexible donor.** Use `blender_mesh_transfer_weights` while the intact weighted surface is still available. Select its faces in `region`, identify the saved `armatureName`, and supply the unbound `donorObjectName`. For a separate static GLB, provide a pinned `donorGlb` and, when needed, its row-major Blender `donorToWorld` placement. Choose a positive `maxDistance` in bind-pose world units and supply `boneMap` for side changes. Inspect `matchedVertexCount`, `unmatchedVertexCount` and the reasons in `unmatchedVertices`. Reopen `edited.blend`, check the bend on the original action, and address unmatched vertices in a deforming area before adopting the result.

## Apply a local correction

### Select a patch in Blender world space

Use `model_mesh_repair` on a pinned static GLB. If the object was placed in a larger Blender scene, export the scene as GLB and inspect its node IDs so that selection includes the instance placement. Set `targetNodeId` and submit `"spatial":{"preview":true}` to inspect the target. Wait and download the GLB. On the target node's mesh, `extras.contentFactorySpatialSelection` gives the original source digest, node ID and one entry per primitive with `worldMin`, `worldMax` and `worldPositionsAccessor`. All coordinates are Blender world units with Z up.

For a box, set `spatial.box.center` and `dimensions` (full side lengths). Optional `rotationDegrees` uses Blender XYZ Euler angles. `falloff` is the width of the smooth transition inside the box faces. For example, a box covering the upper third of an axis-aligned plinth spans its measured X and Y extents, and runs from two thirds of its height to the top. Leave a margin around the side faces when the falloff should affect only the lower transition.

For a curved region, use the [weight helper](../scripts/spatial_weights.py) inside the agent workspace. Import `select` from that script and pass any function of `(x, y, z)`. This example uses a smooth radial brush. Set `center` and a positive `radius` from the measured bounds.

```python
from math import dist
from spatial_weights import select

def brush(x, y, z):
    t = max(0.0, 1.0 - dist((x, y, z), center) / radius)
    return t * t * (3.0 - 2.0 * t)

weights = select("inspection.glb", original_sha256, node_id, brush)
spatial = {"weights": weights, "preview": True}
```

Submit the selector with `preview: true` and its own idempotency key. Inspect the highlighted mesh from the intended camera. Amber denotes full influence, slate denotes zero and the transition shows the falloff. Check `selectedVertices` before applying. Send the same box or weights against the **original source pin and node**, with a fresh key. Choose the operation that produces the intended shape.

- `affine.values` takes 16 column-major values in Blender world space. Around pivot `c`, use the linear transform `A` and translation `c − A·c`.
- `axial` takes `mode` (`TWIST` or `BEND`), `origin`, `axis` and `degreesPerUnit`. For a bend also give a perpendicular `bendDirection`.
- `normalOffset` takes a signed world-unit distance. Positive values inflate the patch and negative values pinch it.

Keep the inspection GLB, highlighted GLB and applied GLB as distinct project outputs. Compare the original and edited shape at matching framing and lighting. Changes to the source or instance require a fresh selection.

### Transform or replace a whole node

Discover and describe `model_mesh_repair`. Use a self-contained static GLB before rigging. Retain the rigged source separately if it already has animation. Pin the static GLB in `sourceMesh` and use the inspected mesh `targetNodeId`. Omit `donorNodeId` to transform the target's own mesh. For a replacement, supply the inspected donor mesh node from the same GLB. This replaces geometry at an existing target. For parts delivered in separate GLBs, place them in an editable scene or use a verified export that preserves donor and target as distinct mesh nodes.

For a standalone, single-mesh master, keep its original GLB pin for the first side. Target its own node, omit `donorNodeId`, and apply the local reflection. The new output pin is the opposite-handed part. Place the two pins independently and check the mating landmarks to avoid reflecting the placement twice.

Align the donor and target in a common coordinate system and unit. Use the attachment center as a pivot and additional non-collinear landmarks to check orientation and scale. Set the local symmetry plane from the object or its parent. An offset or rotated model can have a different symmetry plane from the scene origin. For articulated parts, align the joint axes and check the direction of bend.

Pass the resulting donor-local to target-local affine transform as `matrix`, a flat array of 16 finite numbers in glTF column-major order. Translation occupies indices 12–14. If the desired operation is expressed in world coordinates, compose `inverse(targetWorld) × worldCorrection × donorWorld`, using the target as the donor for an in-place correction. Include the pivot offset when rotating or reflecting. Keep the linear transform invertible. Submit with `projectId`, `outputName` and an idempotency key for these exact inputs. Wait for the result and inspect its own node IDs before editing it again.

## Attach a rigid part to a saved rig

Discover `blender_mesh_attach_to_bone`. Pin the saved `sourceBlend` (the cut revision for a replacement) and a separate static `donorGlb` in the same project. From the scene inventory, resolve the source joint label to the actual `armatureName` and Blender `boneName`. Give the donor root a unique `objectName`. Use this route for a part that follows one joint. Use weight transfer for a donor that must flex across several joints.

Compute `boneLocalMatrix` from measured landmarks in Blender coordinates. It maps the imported donor root into the bone-head frame, as 16 row-major numbers with translation at indices 3, 7 and 11. For a known desired root pose, compute `inverse(armatureWorld × bonePose) × desiredRootWorld` at the same frame. Submit the matrix with the pins, output name and idempotency key, then wait on that job. Check both input pins, bone, matrix and donor face count in the receipt. Reopen the output and compare the root pose against `armatureWorld × bonePose × boneLocalMatrix`. Inspect the seam throughout the saved motion, including its worst exposed or intersecting pose.

## Review a staged component job

Discover and describe `model_mesh_process` and `media_processing_job_wait`. Treat segmentation and component generation as distinct paid requests. Retain the source pin and both ContentFactory job IDs.

1. Pin the original FBX in `sourceMesh`. Select `processing.componentSegment` and wait for the ContentFactory job. A provider request ID identifies an API call. A provider task ID identifies admitted work. If submission is uncertain, recover the original ContentFactory job before repeating a paid call. Proceed when the completed job publishes both `segmented_fbx` and `segmentation_map`. Inspect the staged mesh and face map together. Use the component names, colors and face counts in `componentResult.components` to locate the target and its neighbors. Face IDs belong to this exact FBX and map. An export or retopology can renumber them.
2. Pin the published `segmented_fbx` in the second job's `sourceMesh`. In `processing.componentGenerate` supply the ContentFactory `segmentationJobId` and `selectedComponent` from its map. For a boundary correction use inline `faceMoves`, or a pinned `faceMovesFile` in the [bulk JSON format](../../contentfactory-assets/SKILL.md#transfer-polygon-selections-and-component-moves). Move each affected face once within the same source mesh and include the selected component as the source or destination. The backend validates the assignments against the stored map before generating.
3. Wait for generation on its own job ID. Inspect each `component_glb` artifact. Match the outputs to the staged mesh by reported component name when available, then verify the shape and attachment. File order or a guessed name can select the wrong part. Generation can affect neighboring parts. Keep the original assembly available and adopt only inspected replacements.

## Verify the result

Use `blender_scene_compare_parts` on the assembled BLEND with `left` and `right` mesh objects or disjoint regions of one object, the same saved `frame`, and `views` such as `front` and `oblique`. Open `comparison.png`. Each row contains a whole-subject context view, then the two equally scaled close-ups under the saved lighting. `report.json` identifies each row's direction, orthographic scales and framing. Change the angle if scene surfaces obscure a mating edge. Check the pair's shape, size, finish and seam profile before an expensive motion render.

Use `blender_mesh_check_seam` on the returned assembled revision. Set `boundary` to the region whose edge must meet `mating`, and `allowedContact` to the permitted faces of that mating mesh. Use `boundaryEdgeIds` from its scoped topology to isolate a single rim when several indexed boundaries exist. Set the world-unit `tolerance` to the acceptable separation and request `frameStart`, `frameEnd`, and `frameStep: 1` for every integer pose. Read the checked frames, measured maximum gap and its upper bound, connected open regions, indeterminate edges and unintended surface contacts. Distances are unsigned, so an intentionally overlapping cuff can have positive surface separation. Inspect the worst and affected frames visually in the expected pose. An appearance mismatch still requires a correction when the geometry passes.

Report coverage using the actual `checkedFrames`. Between sampled poses, motion and collisions can differ. Base face and boundary IDs require provable correspondence through evaluated modifiers. If a modifier changes topology, use an owned revision with that topology applied and inspect its base IDs again.

Render the original and candidate at the same camera positions, focal length, pose and lighting. Use the full object at delivery scale, a close view perpendicular to the defect, and an oblique or reverse view that shows depth. Inspect the silhouette, gaps, attachment and neighboring surfaces. For a mirrored part, check winding, outward normals, texture orientation, material assignments and asymmetric markings. Inspect the exported file after reopening it.

For articulated parts, trace the distinct features from their bases to their tips and compare their count, handedness, proportions and gaps with the reference from two angles. For a deforming replacement, verify skin binding and weights after rigging, then examine a bent pose as well as the rest pose. Play the affected interval if animation was requested. For stills, open each delivered image at full resolution and verify its pixel dimensions.

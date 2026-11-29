# Repair a mesh component

Pin the original asset, file and SHA-256. For a GLB, inspect its mesh nodes with `blender_model_inspect`. For an FBX requiring decomposition, inspect the staged model and its face assignments as described below. Keep the reference view in which the defect is clearest and a second view that shows depth. Check whether the error comes from the camera angle, a static mesh, or a deformed pose before changing geometry.

## Choose the smallest useful change

- **Placement or proportion.** Translate, rotate or scale the existing component when its geometry is intact. An affine transform can correct a uniformly skewed component. Missing faces or fused features need a different repair.
- **An intact matching object or part exists.** Reuse a full object for a repeated assembly, or copy a single component when the rest of the object already matches. An identical repeat needs a copy. An opposite-handed counterpart may need reflection in the object's own symmetry plane. Compare attachments, fasteners, lettering, wear and other side-specific features before choosing the donor.
- **A component is embedded in a larger mesh.** Inspect the base polygons in the editable scene. For a known region, remove its selected faces using the workflow below. For inferred component boundaries, review a staged segmentation.
- **The surface itself is missing or fused.** Use a matching donor, author the missing geometry with available mesh tools, or reconstruct the part from reviewed views. Relabeling faces changes their component membership. Recovering a separated feature still requires geometry that matches the references.

## Remove selected faces from an editable scene

Discover `blender_mesh_inspect_faces`, `blender_mesh_delete_faces` and `media_processing_job_wait`. Resolve the source asset and file in the selected project and pin its SHA-256. If the model is still a GLB, export the scene as BLEND once with `blender_scene_export` and use that saved file throughout the edit.

1. Submit `blender_mesh_inspect_faces` with `sourceBlend` and wait for its JSON artifact. Omit `objectName` to list mesh objects and face counts. Repeat with the exact returned name to get local vertex coordinates, the world transform and polygon connectivity. Each index in `faces` identifies one polygon in the base mesh of this file revision.
2. Choose the polygons against the named object's inspection. Send a short selection as `inlineFaces.faceIds`. For a large selection, let a script download the inspection artifact and write `{"faceIds":[...]}`. Stream that file through the [project upload workflow](../../contentfactory-assets/SKILL.md) and pass its owned asset/file pin and SHA-256 as `selectionFile`. Pass the selected count as `expectedFaceCount`.
3. Submit `blender_mesh_delete_faces` with the same project, source pin and object name, plus the selection, output name and an idempotency key. Wait for the worker receipt. Check the before, deleted and after counts and retain the new BLEND output. Inspect that revision again before selecting more faces. Removing polygons creates an open boundary wherever the removed region touched retained faces.

## Apply a local correction

Discover and describe `model_mesh_repair`. Use a self-contained static GLB before rigging. Retain the rigged source separately if it already has animation. Pin the static GLB in `sourceMesh` and use the inspected mesh `targetNodeId`. Omit `donorNodeId` to transform the target's own mesh. For a replacement, supply the inspected donor mesh node from the same GLB. This replaces geometry at an existing target. To add a separate copy with no target, discover the scene's object placement or modeling capabilities. For parts delivered in separate GLBs, place them in an editable scene or use a verified export that preserves donor and target as distinct mesh nodes.

Align the donor and target in a common coordinate system and unit. Use the attachment center as a pivot and additional non-collinear landmarks to check orientation and scale. Set the local symmetry plane from the object or its parent. An offset or rotated model can have a different symmetry plane from the scene origin. For articulated parts, align the joint axes and check the direction of bend.

Pass the resulting donor-local to target-local affine transform as `matrix`, a flat array of 16 finite numbers in glTF column-major order. Translation occupies indices 12–14. If the desired operation is expressed in world coordinates, compose `inverse(targetWorld) × worldCorrection × donorWorld`, using the target as the donor for an in-place correction. Include the pivot offset when rotating or reflecting. Keep the linear transform invertible. Submit with `projectId`, `outputName` and an idempotency key for these exact inputs. Wait for the result and inspect its own node IDs before editing it again.

## Review a staged component job

Discover and describe `model_mesh_process` and `media_processing_job_wait`. Treat segmentation and component generation as distinct paid requests. Retain the source pin and both ContentFactory job IDs.

1. Pin the original FBX in `sourceMesh`. Select `processing.componentSegment` and wait for the job. Find the `segmented_fbx` and `segmentation_map` artifacts by role. Inspect the staged mesh and face map together. Use the component names, colors and face counts in `componentResult.components` to locate the target and its neighbors. Face IDs belong to this exact FBX and map. An export or retopology can renumber them.
2. Pin the published `segmented_fbx` in the second job's `sourceMesh`. In `processing.componentGenerate` supply the ContentFactory `segmentationJobId` and `selectedComponent` from its map. For a boundary correction, identify the affected faces on the staged mesh. Submit optional typed `faceMoves`, each with `fromComponent`, `toComponent` and `faceIds`. Both names must exist in the map. Move each affected face once. The backend applies the edits to the full stored part map and serializes it for the provider. Preserve assignments outside the intended boundary.
3. Wait for generation on its own job ID. Inspect each `component_glb` artifact. Match the outputs to the staged mesh by reported component name when available, then verify the shape and attachment. File order or a guessed name can select the wrong part. Generation can affect neighboring parts. Keep the original assembly available and adopt only inspected replacements.

## Verify the result

Render the original and candidate at the same camera positions, focal length, pose and lighting. Use the full object at delivery scale, a close view perpendicular to the defect, and an oblique or reverse view that shows depth. Inspect the silhouette, gaps, attachment and neighboring surfaces. For a mirrored part, check winding, outward normals, texture orientation, material assignments and asymmetric markings. Inspect the exported file after reopening it.

For a hand in a spread pose, trace the thumb and four fingers from base to tip. Confirm that the thumb emerges on the correct side, the finger lengths and webbing match the reference, and the gaps remain visible from a second angle. For a deforming replacement, verify skin binding and weights after rigging, then examine a bent pose as well as the rest pose. Play the affected interval if animation was requested. For stills, open each delivered image at full resolution and verify its pixel dimensions.

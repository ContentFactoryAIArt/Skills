---
name: contentfactory-photo-scene
description: Reconstruct selected objects or a whole scene from a photograph. Segment the original, generate detailed consistent 2D views, and use the reviewed views together for Hunyuan 3D 3.6. Also supports offline geometry and camera-relative placement.
---

# Reconstruct objects from a photograph

Keep the original, masks, generated views and meshes in the user's ContentFactory project. Discover tools with `operations_list` and `operations_describe`. Use each live contract revision and bind media by project, asset ID, immutable file ID and SHA-256. For several objects, prepare a separate view set for each object.

## 1. Cut the subject out of the original

Open the highest-resolution original available. Identify the requested subjects, their attachments and their visible boundaries. For an entire scene, inventory identifiable environment surfaces too. Record the source camera angle and which surfaces are occluded.

Use the strongest available segmentation model suited to the subject and thin details. Discover its actual model controls. The heavy-worker `photo_objects_segment` route provides MobileSAM masks. Run it on `selection.photo`, wait with `media_processing_job_wait`, and inspect the overlay. For a missed or merged instance, provide a tight rectangle in original raster pixels. Keep the reviewed object ID and `inventorySha256`. Consider a provider-specific segmenter only when a configured ContentFactory operation exposes it and the source is authorized for that provider.

Export the masked subject at native resolution with `photo_object_crop`, using the same selection, inventory digest and object ID. Inspect the alpha edge against the original at full size. For an astronaut, check the glove outlines, gaps around the hands, chest unit, backpack corners, straps and boots. If an attachment was cut off or background leaked into the silhouette, correct the mask before image generation. Keep this cutout as the identity reference for every view.

## 2. Generate detailed 2D views before creating the mesh

Use the [generation skill](../contentfactory-generate/SKILL.md). Discover premium image-edit models with `generation_models_list`. Inspect `generation_models_describe` for reference slots, supported output sizes and pricing. Choose the strongest compatible reference-conditioned editor for fidelity and high-resolution output within the authorized budget. Supply the **segmented cutout** through an actual image slot. Add original detail crops or genuine additional photographs when available. For detail crops, use `photo_document_save` with `layout.sourceCrop`, then `photo_document_render`.

Generate a high-resolution, full-subject **front view**, then the individual angles needed to describe its shape. For the astronaut, include a side view that separates the glove from the suit and a rear view that shows how the equipment attaches. A source profile remains labeled as a profile. Use a separate generation request per angle when needed. Preflight each exact request with `generation_preflight`, submit with `generation_create`, and recover the owned result with `content_operations_get`. Anchor each request to the original cutout. Also supply the accepted front view if the editor supports another reference.

Orbit the camera around the same stationary subject. Keep pose, proportions, handedness, equipment, lighting, framing and scale consistent. Deliver one subject and one camera angle per image, with the full silhouette visible. Inspect all views together and zoom into the critical parts. Check finger articulation and occlusion, the number and shape of equipment boxes, their attachment points and any identifying markings. Regenerate a defective angle before 3D submission. Keep the asset/file pin, digest and viewpoint for each accepted image. Mark details inferred from hidden surfaces. If a generated background interferes with the silhouette, segment that view and check its edges again.

## 3. Submit the reviewed set to Hunyuan 3D 3.6

Discover the current `photo_object_generate_mesh` contract. For `hy-3d-3.6`, submit **one multi-view job per object** using the generated front image and its reviewed additional views together. Tencent's API takes the front view in `image_url` and at least one additional image in `multi_view_images`. It accepts one image per label from `left`, `right`, `back`, `top`, `bottom`, `left_front` or `right_front`. Use the MCP's declared project-file bindings. The backend owns provider URL transfer. [Tencent API guide](https://indonesia.tencentcloud.com/jp/document/product/1300/86390)

If the operation is missing or its schema exposes only `mesh.image`, retain the prepared views and report that the MCP multi-view binding is unavailable. **Stop before the paid submission.** A contact sheet or one independently generated mesh per angle cannot provide this joint reconstruction.

When the multi-view binding is available and provider transfer and spend are authorized, use one idempotency key for the exact model and ordered input set. Wait on that job and retain the output pin, `photoScene.providerJobId` and `photoScene.objectMeshSha256`. Reconcile an uncertain submission before another paid request.

## 4. Inspect the mesh and place it in the scene

Open the GLB with `blender_model_inspect`. Render the front, the corresponding side or rear views and an intermediate angle. Compare silhouettes, materials and the critical parts against the original and reviewed images. Report any fused fingers, missing attachments or geometry that fails when the camera turns. Return to the affected 2D views if a new reconstruction is necessary.

For a multi-object scene, place the approved meshes using the original camera and visible support or occlusion relationships. For insertion into an existing scene, inspect both documents, append each owned GLB to the target scene's `models`, export an editable copy with `blender_scene_export` and reopen it. Deliver the asset/file pin, included objects, omissions and uncertain surfaces.

### Offline geometry and camera fitting

When the user chooses the offline route, `Hunyuan3D-2mini-Turbo` accepts a single conditioning image per mesh on the heavy worker. For camera fitting, call `photo_scene_reconstruct` with the original `scene.selection` and `scene.inventorySha256`. Pass `scene.objectIds` for a selection or omit it for the entire reviewed inventory. Use `PHOTO_SCENE_LAYOUT_GENERAL` for rooms, outdoor scenes, people or mixed supports. Use `PHOTO_SCENE_LAYOUT_TABLETOP` for a common horizontal support. Supply `scene.focalPixels` when calibrated and `scene.depthHints` only for supported optical-axis depths in a common scale.

On this offline route, compare separate candidates by setting one `scene.correctiveViews[]` entry per selected object. Keep the source selection, inventory, layout, focal length and depth anchors fixed. Compare the source-camera and orbit renders, isolated `silhouetteIou`, occlusion-aware `visibleSceneIou`, connected components, boundary edges, degenerate faces and observed color fraction.

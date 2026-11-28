---
name: contentfactory-photo-scene
description: Reconstruct selected objects or a whole scene from a photograph. Segment the original and reconstruct from consistent photographs found through Brave image search, supplied by the user, or generated for missing angles. Also supports offline geometry and camera-relative placement.
---

# Reconstruct objects from a photograph

Keep the original, masks, source photographs, generated views and meshes in the user's ContentFactory project. Discover tools with `operations_list` and `operations_describe`. Use each live contract revision and bind media by project, asset ID, immutable file ID and SHA-256. For several objects, prepare a separate view set for each object.

## 1. Cut the subject out of the original

Open the highest-resolution original available. Identify the requested subjects, their attachments and their visible boundaries. For an entire scene, inventory identifiable environment surfaces too. Record the source camera angle and which surfaces are occluded.

Use the strongest available segmentation model suited to the subject and thin details. Discover its actual model controls. The heavy-worker `photo_objects_segment` route provides MobileSAM masks. Run it on `selection.photo`, wait with `media_processing_job_wait`, and inspect the overlay. For a missed or merged instance, provide a tight rectangle in original raster pixels. Keep the reviewed object ID and `inventorySha256`. Consider a provider-specific segmenter only when a configured ContentFactory operation exposes it and the source is authorized for that provider.

Export the masked subject at native resolution with `photo_object_crop`, using the same selection, inventory digest and object ID. Inspect the alpha edge against the original at full size. Check that thin parts and visible attachments survive the cutout and that gaps between parts remain transparent. Correct clipped edges or retained background before image generation. Keep this cutout as the identity reference for every view.

## 2. Gather and review views of the same subject

Choose a full-subject front view and the angles needed to show depth or attachments. Use matching project photos when available. To find additional photographs, use Brave image search through the [research skill](../contentfactory-research/SKILL.md) and the ContentFactory MCP operation `research_search` with `RESEARCH_SEARCH_KIND_IMAGES`. Search by subject identity, version and missing angle. Inspect the original source photograph, check reuse rights, import the chosen image into the project and record its source URL. A thumbnail or search hit alone is insufficient for reconstruction.

If the photographs cover the required angles, proceed directly to mesh generation. For a missing or unusable angle, use the [generation skill](../contentfactory-generate/SKILL.md) to preflight a high-resolution reference-conditioned edit. Bind the original cutout and, when supported, a reviewed front view. Keep the pose fixed as the camera moves. For detail references, crop the original with `photo_document_save` using `layout.sourceCrop`, then `photo_document_render`.

Review photographed and generated views together. Check identity, pose, proportions, handedness, silhouette and attachment points. A related model or a different pose can inform visual research but cannot supply a geometric view of this object. Isolate interfering backgrounds and replace inconsistent views. For each accepted image retain its viewpoint, asset/file pin, SHA-256 and provenance. Identify details inferred by generation.

## 3. Submit the reviewed set to Hunyuan 3D 3.6

Discover the current `photo_object_generate_mesh` contract. For `hy-3d-3.6`, submit **one multi-view job per object** using the reviewed front image and its additional views together. Tencent's API takes the front view in `image_url` and at least one additional image in `multi_view_images`. It accepts one image per label from `left`, `right`, `back`, `top`, `bottom`, `left_front` or `right_front`. Supply the front pin in `mesh.image` and each additional pin and viewpoint in `mesh.additionalViews` as declared by the live MCP contract. ContentFactory backend hosts submit and poll Tencent REST jobs and stream the result into project storage. [Tencent API guide](https://indonesia.tencentcloud.com/jp/document/product/1300/86390)

If the operation is missing or its schema exposes only `mesh.image`, retain the prepared views and report that the MCP multi-view binding is unavailable. **Stop before the paid submission.** A contact sheet or one independently generated mesh per angle cannot provide this joint reconstruction.

When the multi-view binding is available and provider transfer and spend are authorized, use one idempotency key for the exact model and ordered input set. Wait on that job and retain the output pin, `photoScene.providerJobId` and `photoScene.objectMeshSha256`. Reconcile an uncertain submission before another paid request.

## 4. Inspect the mesh and place it in the scene

Open the GLB with `blender_model_inspect`. Render the front, the corresponding side or rear views and an intermediate angle. Compare silhouettes, materials and the critical parts against the original and reviewed images. Check that distinct parts remain separate and that attachments stay connected through the turn. Report discrepancies and return to the affected 2D views if a new reconstruction is necessary.

For a multi-object scene, place the approved meshes using the original camera and visible support or occlusion relationships. For insertion into an existing scene, inspect both documents, append each owned GLB to the target scene's `models`, export an editable copy with `blender_scene_export` and reopen it. Deliver the asset/file pin, included objects, omissions and uncertain surfaces.

### Offline geometry and camera fitting

When the user chooses the offline route, `Hunyuan3D-2mini-Turbo` accepts a single conditioning image per mesh on the heavy worker. For camera fitting, call `photo_scene_reconstruct` with the original `scene.selection` and `scene.inventorySha256`. Pass `scene.objectIds` for a selection or omit it for the entire reviewed inventory. Use `PHOTO_SCENE_LAYOUT_TABLETOP` when the selected objects share a horizontal support. Otherwise use `PHOTO_SCENE_LAYOUT_GENERAL`. Supply `scene.focalPixels` when calibrated and `scene.depthHints` only for supported optical-axis depths in a common scale.

On this offline route, compare separate candidates by setting one `scene.correctiveViews[]` entry per selected object. Keep the source selection, inventory, layout, focal length and depth anchors fixed. Compare the source-camera and orbit renders, isolated `silhouetteIou`, occlusion-aware `visibleSceneIou`, connected components, boundary edges, degenerate faces and observed color fraction.

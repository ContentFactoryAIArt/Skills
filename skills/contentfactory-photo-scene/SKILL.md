---
name: contentfactory-photo-scene
description: Reconstruct selected objects or a whole scene from a photograph. Segment the original and reconstruct from consistent photographs found through Brave image search, supplied by the user, or generated for missing angles. Also supports offline geometry and camera-relative placement.
---

# Reconstruct objects from a photograph

Keep the original, masks, source photographs, generated views and meshes in the user's ContentFactory project. Discover tools with `operations_list` and `operations_describe`. Use each live contract revision and bind media by project, asset ID, immutable file ID and SHA-256. For several objects, prepare a separate view set for each object.

When the brief names Meta, use SAM 3.1 for a 2D mask or cutout when `meta_sam_segment` is available. For a SAM 3D Objects or SAM 3D Body deliverable, verify that the requested model is present in the first-party Meta API catalog and exposed by a ContentFactory reconstruction tool. Report an unavailable model by name. Credit the actual reconstruction method whenever an approved mesh is used in a showcase.

For a complex object or character, first use the full-subject photo to establish proportions and [plan the parts and their symmetry](../contentfactory-3d/references/mesh-repair.md#assemble-a-complex-subject-from-parts). Preserve a full-subject reference for assembly. Gather detail crops and consistent angles for each unique master, including its connection to the main form. Reconstruct the master once and derive its repeated or mirrored counterparts in Blender. Give a visibly different counterpart its own references for the features that differ.

## 1. Cut the subject out of the original

Open the highest-resolution original available. Identify the requested subjects, their attachments and their visible boundaries. For an entire scene, inventory identifiable environment surfaces too. Record the source camera angle and which surfaces are occluded.

Use the strongest available segmentation model suited to the subject and thin details. Discover its actual model controls. The heavy-worker `photo_objects_segment` route provides MobileSAM masks. Run it on `selection.photo`, wait with `media_processing_job_wait`, and inspect the overlay. For a missed or merged instance, provide a tight rectangle in original raster pixels. Keep the reviewed object ID and `inventorySha256`. Consider a provider-specific segmenter only when a configured ContentFactory operation exposes it and the source is authorized for that provider.

Export the masked subject at native resolution with `photo_object_crop`, using the same selection, inventory digest and object ID. Inspect the alpha edge against the original at full size. Check that thin parts and visible attachments survive the cutout and that gaps between parts remain transparent. Correct clipped edges or retained background before image generation. Keep this cutout as the identity reference for every view.

## 2. Gather and review views of the same subject

Choose a full-subject front view and the angles needed to show depth or attachments. Use matching project photos when available. To find additional photographs, use Brave image search through the [research skill](../contentfactory-research/SKILL.md) and the ContentFactory MCP operation `research_search` with `RESEARCH_SEARCH_KIND_IMAGES`. Search by subject identity, version and missing angle. Inspect the original source photograph, check reuse rights, import the chosen image into the project and record its source URL. A thumbnail or search hit alone is insufficient for reconstruction.

If the photographs cover the required angles, proceed directly to mesh generation. For a missing or unusable angle, use the [generation skill](../contentfactory-generate/SKILL.md) to preflight a high-resolution reference-conditioned edit. Bind the original cutout and, when supported, a reviewed front view. Keep the pose fixed as the camera moves. For detail references, crop the original with `photo_document_save` using `layout.sourceCrop`, then `photo_document_render`.

Review photographed and generated views together. Check identity, pose, proportions, handedness, silhouette and attachment points. A related model or a different pose can inform visual research but cannot supply a geometric view of this object. Isolate interfering backgrounds and replace inconsistent views. For each accepted image retain its viewpoint, asset/file pin, SHA-256 and provenance. Identify details inferred by generation.

For thin, overlapping or articulated parts, include an angle that reveals the gaps and the attachment to the body. Count distinct features and check handedness against the reference at full size. For named viewpoints, show the entire reconstruction target in each image. A part-level job needs the complete master part and its mating edge in view. A whole-object job needs the complete object.

For assembly, hand the 3D workflow the full-subject reference pin, the chosen master and its side, accepted view pins with provenance, and corresponding landmarks on the part and mating surface. Identify side-specific geometry or markings separately. A useful landmark can be located consistently on both the photographic reference and the reconstructed mesh.

## 3. Generate the geometry

Discover `photo_object_generate_mesh` and use a model named in its live description. With `orbit` or `prism`, submit one job per object with a reviewed front image in `mesh.image`. Put matching side or rear photos in `mesh.additionalViews`. Both models accept left, right and back. Orbit also accepts top, bottom, left-front and right-front. Use the exact viewpoint values in the schema. A single image is sufficient when the brief and reference coverage support it.

If the brief requires multiple views, verify that the operation accepts `mesh.additionalViews`. If it does not, retain the prepared views and report that the MCP multi-view binding is unavailable. **Stop before the paid submission.** A contact sheet or one independently generated mesh per angle cannot provide this joint reconstruction.

When the model inputs are bound and provider transfer and spend are authorized, use one idempotency key for the exact model and ordered input set. Wait on that job and retain the output pin, `photoScene.providerJobId` and `photoScene.objectMeshSha256`. Reconcile an uncertain submission before another paid request.

### Refine the surface of an accepted mesh

Inspect the silhouette and visible attachments first. Revisit the reference views and geometry when a part is missing, fused or misshapen. Use a separate surface pass when the shape is right and the material, markings or fine surface detail need work, or when the user requests another finish. A mesh whose existing texture already meets the brief is ready for scene placement.

Discover `photo_object_texture` and choose an available surface model from its description. Supply the immutable original GLB as `sourceMesh` and a clear reference showing the intended appearance as `referenceImage`. Submit one job for the chosen finish and keep both the original and returned GLB pins. Render both under the same neutral light from front, side and rear. Check seams, orientation, material response and important markings before adopting the result. If the operation is unavailable, retain the inputs for later use.

## 4. Inspect the mesh and place it in the scene

For a dense mesh or a character that needs to perform, use the optional [retopology, rigging and animation steps](../contentfactory-3d/SKILL.md#prepare-a-model-for-character-motion) after reviewing the reconstructed shape.

Open the GLB with `blender_model_inspect`. Render the front, the corresponding side or rear views and an intermediate angle. Compare silhouettes, materials and the critical parts against the original and reviewed images. Check that distinct parts remain separate and that attachments stay connected through the turn. When a defect affects one object or region, use [component selection and repair](../contentfactory-3d/references/mesh-repair.md) to preserve accepted geometry. Return to the affected 2D views when the references cannot resolve the shape.

If the repair uses staged component segmentation, retain the ContentFactory job ID and any provider request or task ID separately. Start component generation only after the job publishes the segmented FBX and its matching face map. Recover a submission that returned only a provider request ID through the original job before considering another paid call.

For a multi-object scene, place the approved meshes using the original camera and visible support or occlusion relationships. For insertion into an existing scene, inspect both documents, append each owned GLB to the target scene's `models`, export an editable copy with `blender_scene_export` and reopen it. Deliver the asset/file pin, included objects, omissions and uncertain surfaces.

### Offline geometry and camera fitting

When the user chooses the offline route, `Hunyuan3D-2mini-Turbo` accepts a single conditioning image per mesh on the heavy worker. For camera fitting, call `photo_scene_reconstruct` with the original `scene.selection` and `scene.inventorySha256`. Pass `scene.objectIds` for a selection or omit it for the entire reviewed inventory. Use `PHOTO_SCENE_LAYOUT_TABLETOP` when the selected objects share a horizontal support. Otherwise use `PHOTO_SCENE_LAYOUT_GENERAL`. Supply `scene.focalPixels` when calibrated and `scene.depthHints` only for supported optical-axis depths in a common scale.

On this offline route, compare separate candidates by setting one `scene.correctiveViews[]` entry per selected object. Keep the source selection, inventory, layout, focal length and depth anchors fixed. Compare the source-camera and orbit renders, isolated `silhouetteIou`, occlusion-aware `visibleSceneIou`, connected components, boundary edges, degenerate faces and observed color fraction.

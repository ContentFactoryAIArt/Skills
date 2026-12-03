---
name: contentfactory-3d
description: Find and import public 3D models. Author, inspect, repair, simulate, animate, export or render ContentFactory Blender and supported 2D scenes. Assemble complex characters and objects from parts, reuse mirrored geometry and verify the assembled model.
---

# ContentFactory 3D and 2D animation

Follow the [shared workflow](../contentfactory/SKILL.md). For a film, recover the director's staged action and continuity. A standalone model or still render uses its own brief. For editable meshes reconstructed from a photograph, start with [Photo to 3D](../contentfactory-photo-scene/SKILL.md).

For a complex subject, plan the assembly before generating geometry. Identify the main form, unique parts, repeats and left/right pairs. Choose one master for each repeat or pair. Copy identical parts and mirror handed counterparts in the subject's local frame. Compare the assembled pair at the intended viewing distance before rigging. Follow [part assembly and pair review](references/mesh-repair.md#assemble-a-complex-subject-from-parts) for reference selection, intentional asymmetry and the supported Blender routes.

To twist, bend, inflate or reshape part of a static object, [select and highlight a world-space patch](references/mesh-repair.md#select-a-patch-in-blender-world-space) using a box or a scripted weight function.

For an existing rig, copy a known weighted region with its bone mapping, attach a rigid donor to one bone, or transfer weights from an intact surface to a donor that must bend. Capture the required geometry and weights before cutting. Use the [saved-scene repair workflow](references/mesh-repair.md#fit-and-bind-a-replacement) to fit landmarks, compare both parts on the same frame and inspect the seam through the saved motion.

1. Inspect exact owned inputs. Use `blender_model_inspect` for stable model nodes and actions, then discover the relevant native capabilities for geometry, materials, lighting, rigs, simulation, animation or Grease Pencil. Build a typed scene from discovered controls and retain immutable source pins.
2. For new authored animation, follow the [reference and storyboard approval procedure](../contentfactory/references/director-approval.md) before submitting moving renders, including motion tests. Stage a complete action with character, object, drawing or simulation changes. If this replaces a failed model take, preserve the beat and get approval for materially changed staging.
3. Use supported scene inspection or animation preview for material staging checks, then render the planned range. Poll the durable job and verify actual motion, contacts, occlusions, continuity and the requested output. Endpoint stills establish poses and geometry. Playback establishes how the action unfolds.
4. Use `blender_scene_export` or the supported operation for the required editable result. Check export fidelity since editable BLEND, evaluated GLB, static simulation samples and MP4 preserve different kinds of data.

When a silhouette or joint looks wrong, compare the static source, bind pose and affected frame from the same cameras. If the defect appears during motion, inspect bone orientation, weights and pose. For a defect visible in the static mesh, follow [component selection, repair and verification](references/mesh-repair.md) before rigging. Use the [surface refinement workflow](../contentfactory-photo-scene/SKILL.md#refine-the-surface-of-an-accepted-mesh) when the shape is correct and the finish, markings or surface detail need work.

## Prepare a model for character motion

Discover and describe `model_mesh_process` on the live media MCP. Each call takes one project GLB pinned by asset ID, file ID and SHA-256 and creates a separate paid job. Use a new idempotency key for a different operation. Wait on the same job with `media_processing_job_wait` and pin its published output before the next stage.

- Choose `processing.retopology` when a dense mesh needs fewer triangles for editing or rigging. Omit `faceLimit` for an adaptive target or set it between 500 and 20,000. Use `smartUv` when a new UV layout is needed. Compare the resulting silhouette, seams and baked material with the source. Keep the higher-detail mesh for close-ups if reduction damages visible features.
- Choose `processing.rigging` when a character needs a skeleton for preset motion. Select the matching `rigType` and inspect the published skin, joint hierarchy and bind pose in Blender. Keep the ContentFactory rigging job ID alongside its output pin.
- Choose `processing.animation` for a performance available as a preset. Pass the same project's rigging job ID as `riggingJobId`, its exact GLB as `sourceMesh`, and one to five `presets`. Set `inPlace` when Blender should control travel or the subject must keep its footing. Inspect the returned GLB's actions, select the intended action and range, and play it in the staged Blender scene. Check the feet, extremities and attached objects throughout the shot.

For a rigid prop turn or camera move, animate the model or camera transform in Blender. Add a skeleton when the requested motion deforms the subject.

## Use a catalog model

Search `model_catalog_list` in the media or unified MCP when a ready-made object or character fits the brief. Search by object name or description. Filter by `polyhaven`, `ambientcg` or `sweethome3d` when the source matters. Pass `nextAfterId` as `afterId` to continue a search.

Inspect the preview, creator, source and license with `model_catalog_get`. The editable download is a ContentFactory-generated `.blend`. To use the model in a scene, call `model_catalog_import` with its `id`, the selected `revisionId` and the destination `projectId`. This requires a writable project and an assets write grant. A retry with the same identifiers returns the same project asset.

Use the returned project asset and GLB file identity for Blender scene operations. Keep the Blender file for editable delivery and carry the model’s source credit into derivatives as its license requires. Public download links expire. Resolve the current revision again if the catalog reports that the selected revision has changed.

For a catalog-to-scene export, read the [editable catalog scene example](references/catalog-scene.md). Put the active project and imported GLB under `scene.projectId` and `scene.models[].source`. Select `BLENDER_SCENE_EXPORT_FORMAT_BLEND` in the request's top-level `outputFormat` for an editable Blender result; omitting that field selects GLB. Match the scene's objects and staging to the brief.

For photorealistic stills or films, [find visual references and review material and character continuity](references/catalog-scene.md#judge-photorealism-across-shots) at the intended delivery size.

For a product still with an editable source, follow [light, review and deliver a product scene](references/catalog-scene.md#light-review-and-deliver-a-product-scene). When the user requests an action log, start it before the first scene operation. At each step record the action, its result and any change that result prompted. Include the final render and editable file locations in both the log and the handoff. Keep download tickets out of the log.

See [operation routes](../contentfactory/references/operation-routes.md). Deliver owned output pins and editable state to the orchestrator when part of a film. Report a missing native capability with the affected beat or artifact.

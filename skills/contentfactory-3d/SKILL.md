---
name: contentfactory-3d
description: Author, inspect, simulate, animate, export or render ContentFactory Blender and supported 2D scenes.
---

# ContentFactory 3D and 2D animation

Follow the [shared workflow](../contentfactory/SKILL.md). For a film, recover the director's staged action and continuity. A standalone model or still render uses its own brief. For editable meshes reconstructed from a photograph, start with [Photo to 3D](../contentfactory-photo-scene/SKILL.md).

1. Inspect exact owned inputs. Use `blender_model_inspect` for stable model nodes and actions, then discover the relevant native capabilities for geometry, materials, lighting, rigs, simulation, animation or Grease Pencil. Build a typed scene from discovered controls and retain immutable source pins.
2. For new authored animation, follow the [reference and storyboard approval procedure](../contentfactory/references/director-approval.md) before submitting moving renders, including motion tests. Stage a complete action with character, object, drawing or simulation changes. If this replaces a failed model take, preserve the beat and get approval for materially changed staging.
3. Use supported scene inspection or animation preview for material staging checks, then render the planned range. Poll the durable job and verify actual motion, contacts, occlusions, continuity and the requested output. Endpoint stills establish poses and geometry. Playback establishes how the action unfolds.
4. Use `blender_scene_export` or the supported operation for the required editable result. Check export fidelity since editable BLEND, evaluated GLB, static simulation samples and MP4 preserve different kinds of data.

Use a texture pass on an existing project GLB when its silhouette and proportions are correct and a reference calls for a different finish, sharper markings or improved surface detail. Discover `photo_object_texture` and follow the [surface refinement workflow](../contentfactory-photo-scene/SKILL.md#refine-the-surface-of-an-accepted-mesh). Rebuild or edit the geometry for missing parts and silhouette errors.

## Prepare a model for character motion

Discover and describe `model_mesh_process` on the live media MCP. Each call takes one project GLB pinned by asset ID, file ID and SHA-256 and creates a separate paid job. Use a new idempotency key for a different operation. Wait on the same job with `media_processing_job_wait` and pin its published output before the next stage.

- Choose `processing.retopology` when a dense mesh needs fewer triangles for editing or rigging. Omit `faceLimit` for an adaptive target or set it between 500 and 20,000. Use `smartUv` when a new UV layout is needed. Compare the resulting silhouette, seams and baked material with the source. Keep the higher-detail mesh for close-ups if reduction damages visible features.
- Choose `processing.rigging` when a character needs a skeleton for preset motion. Select the matching `rigType` and inspect the published skin, joint hierarchy and bind pose in Blender. Keep the ContentFactory rigging job ID alongside its output pin.
- Choose `processing.animation` for a performance available as a preset. Pass the same project's rigging job ID as `riggingJobId`, its exact GLB as `sourceMesh`, and one to five `presets`. Set `inPlace` when Blender should control travel or the subject must keep its footing. Inspect the returned GLB's actions, select the intended action and range, and play it in the staged Blender scene. Check the feet, extremities and attached objects throughout the shot.

For a rigid prop turn or camera move, animate the model or camera transform in Blender. Add a skeleton when the requested motion deforms the subject.

See [operation routes](../contentfactory/references/operation-routes.md). Deliver owned output pins and editable state to the orchestrator when part of a film. Report a missing native capability with the affected beat or artifact.

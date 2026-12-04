# Import a catalog model into an editable Blender scene

Find the requested object with `model_catalog_list`. Copy its returned `id` and `revisionId` into `model_catalog_import` with the active writable `projectId`. Read `model_catalog_get` when you need its preview, attribution or download details. The listing already provides the identifiers needed for import.

## Discover the export contract

Describe `blender_scene_export` with this request:

```json
{"operationId":"blender_scene_export","schemaSelection":{"includeInput":true,"includeOutput":false}}
```

`schemaSelection` is an object. To inspect one part of a large input, add `inputPath`, for example `"inputPath":"scene.models"`. Use a separate describe call for another path in the same operation. Each describe batch contains distinct operation IDs. Retain the returned `operation.contractRevision` for the export call.

## Bind the imported files

Bind `projectId` to the selected project, `imported` to the import result, and `glb` to the entry in `imported.files` whose `contentType` is `model/gltf-binary`. Confirm `imported.projectId` matches the destination. An absent GLB needs investigation before scene submission.

The scene source uses `imported.id` and `glb.id`. The catalog model ID, catalog revision, public download URL and imported `.blend` file serve different purposes. Keep their identities separate.

## Editable BLEND example

This example places one imported object at `(1,0,0)`. Adapt its staging, object count, camera and settings to the requested scene. Choose a fresh `requestId` for this scene; retry the identical request with the same key.

Pass this object as `arguments` to `operations_execute`, with `operationId:"blender_scene_export"` and the discovered export `contractRevision`. The JavaScript identifiers below refer to the actual bindings above.

```javascript
const exportArguments = {
  scene: {
    projectId,
    width: 320,
    height: 180,
    samples: 8,
    background: { red: 0, green: 0, blue: 0, alpha: 1 },
    models: [{
      objectId: "catalog-model",
      source: { assetId: imported.id, fileId: glb.id },
      position: { x: 1, y: 0, z: 0 },
      rotationDegrees: { x: 0, y: 0, z: 0 },
      scale: { x: 1, y: 1, z: 1 }
    }],
    camera: {
      position: { x: 1, y: -6, z: 3 },
      target: { x: 1, y: 0, z: 0 },
      projection: "BLENDER_CAMERA_PROJECTION_ORTHOGRAPHIC",
      orthoScale: 4
    },
    light: {
      position: { x: 0, y: -3, z: 4 },
      energy: 1,
      color: { red: 1, green: 1, blue: 1, alpha: 1 }
    }
  },
  outputFormat: "BLENDER_SCENE_EXPORT_FORMAT_BLEND",
  idempotencyKey: requestId,
  outputName: "Catalog model scene"
};
```

Before submission, check the active `scene.projectId`, requested `outputFormat`, intended `scene.models` and each imported GLB source. A successful submission returns a job. Poll that job with `media_processing_job_wait` or `media_processing_job_get` until it succeeds, then verify its published output asset and Blender file. Report completion only after the owned result exists.

### Walk one catalog object through delivery

Use the unified project MCP connection. Fetch the schema slices needed for the next step together. For example, send this batch to `operations_describe`.

```json
{"operations":[
  {"operationId":"blender_model_inspect","schemaSelection":{"includeOutput":false}},
  {"operationId":"blender_scene_render","schemaSelection":{"inputPath":"scene.models","includeOutput":false}},
  {"operationId":"blender_scene_export","schemaSelection":{"inputPath":"outputFormat","includeOutput":false}},
  {"operationId":"creative_task_get","schemaSelection":{"includeInput":false,"outputPath":"task.context"}}
]}
```

For each response under `operations`, record its domain, operation ID, returned `operation.contractRevision` and the requested slice. Use the cached schema document for that exact tuple. On restore, compare the compact revisions from `operations_list` and fetch only missing or changed slices. A `CONTRACT_CHANGED` response requires a fresh description. Get the current grants, limits, prices and download tickets on each run.

The calls below use the example scene above. Bind each operation's own revision in its `operations_read` or `operations_execute` envelope. Values in italics refer to fields returned by earlier calls.

| Call | Arguments and result to keep |
| --- | --- |
| Read `model_catalog_list`, then `model_catalog_get` | Search with `{"query":"lemon","limit":5}`, then get the chosen *id*. Check its preview, license and *revisionId*. |
| Execute `model_catalog_import` | Send *id*, *revisionId* and *projectId*. The returned *id* now identifies a project asset. In *files*, select the GLB by content type. Keep its *id* and *sha256*. |
| Read `blender_model_inspect` | Send `{projectId, source:{assetId:imported.id,fileId:glb.id}}`. Use the returned model nodes and bounds to stage the scene. |
| Read `blender_export_limits`, then execute `blender_scene_render` and `blender_scene_export` | Read limits with `{projectId}` before a long render. Submit `{scene,idempotencyKey,outputName}` for the still, then the export example above with its own key. Poll each *jobId* with `media_processing_job_wait` using `{projectId,jobId,timeoutMs:25000}` until terminal. Keep each succeeded job's *output.assetId*, *output.fileId* and *media.sha256*. |
| Read `assets_get`, then execute `file_download` | Send `{id:job.output.assetId}` and match *files[].id* and *sha256*. Pass `{assetId:job.output.assetId,mediaId:job.output.fileId}` through **operations_execute**. Use the returned *method* and *url*, stream the response to the delivery path and verify its SHA-256. |
| Save and restore | Execute `creative_task_save` with the brief, production method, render location, visual reference pins, approved shots and licensing in *context.brief* and *context.reviewNotes*. Include exact BLEND, still and movie pins, media job IDs and the schema cache keys. Retain the returned *id* and *revision*. Read `creative_task_get` with `{projectId,taskId:id}`. The restored context is **task.context** inside the operation result. Resume the recorded jobs and check their output pins. |

For an Atelier-style brief, the approved handoff is a server-rendered animation and its editable BLEND. Record any earlier camera move over a photograph as a separate deliverable. Respect the character license when handing off source files or publishing a film.

## Light, review and deliver a product scene

Place supporting pieces and props from the imported models' transformed bounds. For a countertop, check that the base meets the floor, the shelf ends have support, and the board and vase sit on the stone. Inspect these contacts from the intended camera.

For an interior showcase, decide what happens in the room. An espresso bar gives the island a reason to be there: someone at a stool can see the machine, cups and work surface behind it. Use an establishing camera to show that relationship. Move a second camera close enough to reveal a material joint, a reflection or the contact between a prop and its support. A crop of the wide shot cannot reveal a newly exposed surface.

For a lighting comparison, keep the camera, geometry and framing fixed across both renders. Change the motivated lights and the visible exterior together. Inspect the darker image at delivery size for noise, lost texture and clipped practical lights. Record which settings changed.

For independently adjustable lights, replace the example's `scene.light` with `scene.lighting`. Describe `scene.lighting.lights` on the render or export operation. Give each source its own stable `lightId`, linear RGB color and one light type. This example uses two rectangular emitters for a roughly two-metre island. The larger warm source shapes the stone highlight. The cooler fill controls how much detail is visible beneath the top.

```json
{
  "lights": [
    {
      "lightId": "north-window",
      "color": {"red": 1, "green": 0.91, "blue": 0.79},
      "area": {
        "position": {"x": -2.1, "y": -1.5, "z": 3},
        "target": {"x": 0.1, "y": 0, "z": 0.76},
        "powerWatts": 165, "width": 2.3, "height": 1.9
      }
    },
    {
      "lightId": "cool-fill",
      "color": {"red": 0.81, "green": 0.91, "blue": 1},
      "area": {
        "position": {"x": 2, "y": 0.9, "z": 2.1},
        "target": {"x": 0, "y": 0, "z": 0.7},
        "powerWatts": 65, "width": 1.4, "height": 1.6
      }
    }
  ]
}
```

Render a proof with `blender_scene_render`. Inspect the image for cut-off edges, floating props, blown highlights and shadow noise. After any corrections, render and inspect the final still. Pass that exact final `scene` to `blender_scene_export` with `BLENDER_SCENE_EXPORT_FORMAT_BLEND` to retain editable Area lights.

For a high-resolution delivery, describe the deployed `blender_scene_render` and set the final pixel dimensions and sample count explicitly. UHD 4K is 3840 × 2160 and UHD 8K is 7680 × 4320. A 128-sample proof is a starting point for a lit interior. Inspect native-size crops of a smooth shadow, a material texture and a hard edge. If fine details flicker or smear, compare the same camera and lights at a higher sample count. Check the downloaded PNG dimensions before delivery.

For a lighting comparison in motion, use camera keyframes in `blender_animation_render`. Keep the camera path, lens and geometry consistent between lighting setups. Play the rendered frames at the delivery frame rate and watch fine texture and shadow edges through the move.

Recover both completed jobs and keep each output's asset ID, file ID and SHA-256 with the source credits in the project task. For local delivery, describe `file_download` and use its declared invocation kind. It currently takes `assetId` and `mediaId` (the output file ID) through `operations_execute`. Save each ticket's HTTP response to the intended path, compare its SHA-256 with `media.sha256` from that job, and give the user both verified paths.

Read `packedBlendMaxBytes` and `measurementNote` from `blender_export_limits`. Packing determines the final byte count. Supply `completedJobId` for the exact size of an existing export. Retry an identical export with its original key. For a size refusal, keep the successful render receipt and check the separate authorized file-upload limits before planning an alternate delivery.

## Measure contact on the saved scene

Reopen the same pinned file for every measurement. For the example below, bind `blend` to `{source:{assetId,fileId},sha256}` from the verified export. Bind names and face selections from the actual saved mesh inspection. Execute `blender_collision_check` with a fresh key for each changed pair.

```javascript
{
  idempotencyKey: requestId, outputName: "Lemon on cutting board",
  savedContact: {
    projectId, sourceBlend: blend,
    first: {objectName: lemonName}, second: {objectName: boardName},
    metric: "VERTICAL_SUPPORT", maxGapMm: 0.5,
    frameStart: 1, frameEnd: 1, frameStep: 1
  }
}
```

First measure board against countertop, then each lemon against the board triangles beneath its footprint. Here 0.5 mm is the example shot tolerance. For a grasp, switch to `CLOSEST_SURFACES`, set the first region to `{objectName: handMesh, selection:{faceIds: fingerPad}}` and the second to the deformed peel. Repeat for the other hand. Compare left and right hand regions on the same mesh using disjoint face IDs. Limit `allowedContact` to the intended subset on the second surface. Use step 1 from approach through the last release frame.

Wait for the job, then download `report.json` from `blenderPart.artifacts`. Inspect `frames[].frame`, `status`, `gapMm`, the witness points and triangle intersection counts. Check `checkedFrames` and `unknownFrames` before accepting a pass. A 6.21 mm fruit gap exceeds the example tolerance. A clean squeeze followed by an intersection during withdrawal still fails the shot. After repair, repeat the identical selections and frames against the newly saved file's digest.

## Compare materials and inspect motion

Get the exact material name from `objects[].materials` in the `blender_mesh_inspect_faces` report for the saved mesh. For two reopened BLENDs, execute `blender_scene_compare_parts` with `{projectId,idempotencyKey,outputName,sourceBlend,frame:42,materialComparison:{otherBlend,otherFrame:42,materialName:"Stone",reflectionPair:true}}`. Both BLEND pins use the shape above. Download the report and both reflection images from `blenderPart.artifacts`. A changed roughness map or mapping scale should give `CHANGED` with the parameter path and two values. A lighting-only change should give `UNCHANGED`. Read the unchecked entries for an inconclusive comparison. Compare `reflections-on.png` and `reflections-off.png` at the saved camera and frame.

Use `media_preview` on the delivery image with `{projectId,source,idempotencyKey,frames:{timestampsMs:[0]},nativeRegion:{x:80,y:120,width:512,height:512}}`. Inspect the 512 × 512 crop at 1:1 beside the approved photographic reference. Repeat at the reverse-hand view and the closed and reopening eyelid frames.

For movement, select `clip:{startMs:0,endMs:1000}` on the delivered movie and use an even-sized native region. Play the clip at delivery speed. Read `media_quality_check` with `{projectId,source,flicker:{interval:{startMs:0,endMs:1000},region:{x:80,y:120,width:96,height:96},searchRadiusPixels:8}}`. Inspect `flicker.frames` for large `meanAbsoluteLumaDelta`, the tracked pixel shift and `uncheckedReason`. Examine the corresponding frame pair when rotation, zoom or occlusion makes translation tracking unreliable.

Before authorizing a whole-film review, read `video_review_preflight` with the corrected file's `source.file`, `expectedSourceSha256`, criteria, language and `submission:{projectId,maxChargeCents:0}`. Read `quote.maximumChargeCents` and `sourceSha256`. After a separately authorized review, compare `analysis.review.sourceSha256` and `operation.chargedCents` in `media_analysis_result_get` against the approved cut.

## Judge photorealism across shots

When the brief calls for photorealism, search for photographs and published high-quality 3D renders of the actual subject before look development. Open the images, choose views with comparable light and camera distance, and keep those images and source URLs beside the working scene for the final review. A kitchen wide shot, a grazing view of the finish, and a portrait reveal different defects. Use third-party artwork as a private reference unless its license permits inclusion in the deliverable.

Identify what the reference shows: grain size and direction, variation in the width of a reflected window edge, falloff into shadow, fabric weave, skin highlights, or the eyelid touching the globe. Give each visible surface the channels it needs and check their color spaces and mapping on the object. For a new texture atlas, retain the original UV layout and inspect seams, stretches and mirrored markings in the posed model.

Keep recurring surfaces and set dressing in one master look. Reuse the same material, maps, UV origin, scale, props and placements across the cut. Store intentional changes with their shot. Compare shots from a common camera under the same light when a finish appears to change. On polished surfaces, choose a camera angle where an actual object or window is reflected. A matched render with that object hidden from glossy rays can confirm what supplies the reflection.

Compare the actual finals against the references and each other. Inspect native-size crops of the focal subject, a material edge and the reflection, plus the whole frame for scale, lighting and continuity. For a person handling a prop, inspect both sides of the hand, fingertip contact, wrist silhouette, eyes, clothing and intersections. Play through the approach, contact and release. If sharp texture becomes smeared, check source texel density, UV scale, focus and denoising separately. Repair visible defects and re-render the affected shots before selecting the public example.

In a two-hand close-up, a fingertip can appear to touch the prop while passing through the supporting hand. Check the posed meshes where their silhouettes overlap. Measure fingertip clearance to both the prop and the other hand through the contact interval when the camera hides the gap. For a portrait, inspect the pupil, iris and window reflection in each eye at delivery resolution. Adjust the reflection on the cornea independently if lighting the eye washes out the sclera.

For an acted close-up, watch the gesture at delivery speed alongside a reference of someone performing it. Look for the leading finger to settle or roll across the surface, the supporting fingers to take the weight, and the shoulder and elbow to follow the wrist. Measure contact again after deforming a fingertip or a soft prop. Pressing a dent into the prop can open a visible gap under the finger. Time a change in gaze, breath or expression to what the performer senses. Inspect the eyelid and lashes together through any blink.

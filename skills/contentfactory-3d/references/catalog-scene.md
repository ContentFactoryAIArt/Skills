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

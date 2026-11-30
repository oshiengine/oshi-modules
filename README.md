# oshi-modules

Store index for [Oshi Engine](https://github.com/oshiengine/oshi-engine) modules.

`index.json` lists every module release the engine can install, with the core versions each release runs on and a checksum per artifact. Each tagged `oshi-engine` release uploads a `store.json` with its module entries, and the sync job here merges them into `index.json`. Nobody edits it by hand.

The engine reads it from `modules.registry_url`:

```
https://raw.githubusercontent.com/oshiengine/oshi-modules/main/index.json
```

`.github/workflows/sync.yml` rebuilds the index twice an hour from the `store.json` asset of every `oshi-engine` release, and on demand with `gh workflow run sync -R oshiengine/oshi-modules`. A module version keeps the artifacts of the first release that shipped it.

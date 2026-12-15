# Contributing to `unity-offline-check`

Contributions are very welcome—especially small, focused PRs that expand Unity version coverage, shader stubs, and package support!

## High-Impact, Bite-Sized Ways to Contribute

1. **Add URP / HDRP / Built-in Shader Stubs (`shader_stubs/`)**
   - Missing a URP include like `Shadows.hlsl` or `DeclareDepthTexture.hlsl`, or Built-in `UnityCG.cginc`?
   - Add a lightweight header with matching Unity function/struct signatures under `shader_stubs/Packages/...` or `shader_stubs/`.
2. **Add C# Package Stubs (`scripts/offline_unity_compile/`)**
   - Projects using **Cinemachine**, **Addressables**, **TextMeshPro**, **Netcode**, or **UniTask** need small stub assemblies or `.asmdef` mappings in `generate_projects.py`.
3. **Test & Document Additional Unity Versions (`--image-tag`)**
   - Verify `--image-tag` against `ubuntu-2022.3.*` or newer `ubuntu-6000.*` GameCI images and document any path differences.
4. **Add Tests (`tests/`)**
   - Sample `.shader`, `.hlsl`, `.asmdef`, and `.meta` fixtures that exercise edge cases.

## Try the Example Project

A minimal sample Unity project lives in `examples/minimal-unity-project/` (one `.asmdef`, one `.cs`, one `.shader`, and matching `.meta` files). Use it to try the CLI without setting up your own Unity project:

```bash
./unity-offline-check meta --project examples/minimal-unity-project
./unity-offline-check shaders --project examples/minimal-unity-project
./unity-offline-check csharp --project examples/minimal-unity-project
# Run all three checks:
./unity-offline-check all --project examples/minimal-unity-project
```

The `shaders` check skips when no `dxc`/`fxc` compiler is found (see the README for requirements), and the `csharp` check needs Docker plus the .NET 8 SDK to populate its cache on the first run. `tests/test_minimal_example.py` smoke-tests this fixture without those external tools.

## Running Local Checks Before Opening a PR

```bash
bash -n unity-offline-check scripts/offline_unity_compile.sh
python3 -m py_compile scripts/unity_meta.py scripts/offline_shader_compile.py scripts/offline_unity_compile/generate_projects.py
pytest -v
```

Please keep changes focused, preserve existing CLI flags, and include a brief test or fixture demonstrating what your PR covers.

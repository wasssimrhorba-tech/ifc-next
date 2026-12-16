# ifcnext for Windows x64

**Version 0.3.0+local.2** · Community build published by [wasssimrhorba-tech](https://github.com/wasssimrhorba-tech/ifc-next) on 2026-12-16.

This fork is based on [chuongmep/ifc-next v0.3.0](https://github.com/chuongmep/ifc-next/tree/v0.3.0).
The changes were prepared with OpenAI Codex. The CLI and its bundled MCP server carry the fork version. The upstream SDK version numbers are unchanged.

## What changed

- The writer emits `IfcDuctSegment` for IFC4 and `IfcFlowSegment` for IFC2X3. Typed ducts use `IfcDuctSegmentType` in both schemas.
- Deleting or replacing a product removes its private shape representations and supported geometry, including extruded solids. Shared representations, geometry and styles stay in use.
- HTTP regression tests feed malformed and oversized headers directly into the server's request reader. Live HTTP tests check both sides of the 8 KiB header limit. Request limits remain unchanged.

## Run the MCP server

Download the ZIP from the [release page](https://github.com/wasssimrhorba-tech/ifc-next/releases/tag/ifcnext-0.3.0-local.2), compare its SHA-256 digest with the checksum file, and extract it. The Windows executable is unsigned.

In PowerShell, run `.\ifcnext.exe --version` to verify the version. Configure your MCP client to run the extracted executable over stdio. Supply the arguments below, replacing the example folder with an existing folder of IFC models.

| Mode | Arguments |
| --- | --- |
| Read-only | `mcp --root "C:\IFC Models"` |
| All nine tools, including creation and editing | `mcp --root "C:\IFC Models" --allow-write` |

Enable write access only for a folder where you want the client to save changes.

The server communicates over standard input and output. After registration, reconnect your client and check `ifc_list_models`.

## Build and test from source

The [release source](https://github.com/wasssimrhorba-tech/ifc-next/tree/ifcnext-0.3.0-local.2) includes the original license texts and all modifications. Use the repository's Rust toolchain and an appropriate native linker. The published binary was built for `x86_64-pc-windows-gnu` with Rust 1.97.1. Compiler path remapping removes local build paths from the executable.

```sh
cargo build --locked --release -p ifcnext-cli
cargo test --locked --workspace --no-fail-fast -- --include-ignored
cargo clippy --locked --workspace --all-targets -- -D warnings
```

## License

This modified build is distributed under LGPL-3.0-or-later. See [COPYING.LESSER](COPYING.LESSER) and [COPYING](COPYING). Original author and copyright notices are retained. Dependency notices are in [THIRD-PARTY-LICENSES.txt](THIRD-PARTY-LICENSES.txt).

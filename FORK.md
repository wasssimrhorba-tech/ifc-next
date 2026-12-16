# ifcnext for Windows x64

Community build maintained by [wasssimrhorba-tech](https://github.com/wasssimrhorba-tech/ifc-next). Run `ifcnext.exe --version` to identify a build.

This fork is based on [chuongmep/ifc-next v0.3.0](https://github.com/chuongmep/ifc-next/tree/v0.3.0).
The changes were prepared with OpenAI Codex. The CLI and its bundled MCP server carry the fork version. The upstream SDK version numbers are unchanged.

## What changed

- The writer emits `IfcDuctSegment` for IFC4 and `IfcFlowSegment` for IFC2X3. Typed ducts use `IfcDuctSegmentType` in both schemas.
- Deleting or replacing a product removes its private shape representations and supported geometry, including extruded solids. Shared representations, geometry and styles stay in use.
- HTTP regression tests feed malformed and oversized headers directly into the server's request reader. Live HTTP tests check both sides of the 8 KiB header limit. Request limits remain unchanged.

## Run the MCP server

Download the Windows x64 ZIP from the [latest release](https://github.com/wasssimrhorba-tech/ifc-next/releases/latest), compare its SHA-256 digest with the checksum file, and extract it. The Windows executable is unsigned.

In PowerShell, run `.\ifcnext.exe --version` to verify the version. Configure your MCP client to run the extracted executable over stdio. Supply the arguments below, replacing the example folder with an existing folder of IFC models.

| Mode | Arguments |
| --- | --- |
| Read-only | `mcp --root "C:\IFC Models"` |
| All nine tools, including creation and editing | `mcp --root "C:\IFC Models" --allow-write` |

Enable write access only for a folder where you want the client to save changes.

The server communicates over standard input and output. After registration, reconnect your client and check `ifc_list_models`.

## Automated builds

[IFC MCP for Windows](https://github.com/wasssimrhorba-tech/ifc-next/actions/workflows/ifc-mcp.yml) runs on pushes and pull requests to `ifc-mcp`, on `ifcnext-*` tags, and from **Run workflow** in GitHub Actions. A manual run on `ifc-mcp` produces a build without creating a release.

- The test job checks dependency licenses, the Rust workspace including ignored tests, and Clippy.
- The build job produces an optimized Windows x64 executable. It extracts the ZIP and checks its version, all seven read-only tools and all nine write-enabled tools, including a duct replacement in a temporary model.
- Choose a run with **both jobs green**. Download `ifcnext-windows-x64` under **Artifacts** within 14 days. Inside are the distribution ZIP and `SHA256SUMS.txt`. In PowerShell, use `Get-FileHash .\ifcnext-*-windows-x86_64.zip` and compare it with the first line. The second line covers the extracted executable.

### Prepare the next release

1. Update the CLI version in `crates/ifcnext-cli/Cargo.toml` and the matching `ifcnext-cli` entry in `Cargo.lock`. Record the changes in `CHANGELOG.md` and push them to `ifc-mcp`.
2. After both jobs pass, tag the tested commit with `ifcnext-` followed by the CLI version with `+` replaced by `-`. For example, version `0.3.0+local.3` uses tag `ifcnext-0.3.0-local.3`. Push only that new tag. Tags beginning with `v` belong to the inherited upstream release workflow.
3. GitHub repeats both checks and verifies the tag, branch history and digests. It prepares a **draft** with the ZIP and checksums. Review the files and release notes before choosing **Publish release**. This workflow never publishes to package registries.

## Build and test from source

Use the source from the matching release tag, the pinned Rust toolchain and an appropriate native linker. The original 0.3.0+local.2 release used Windows GNU. GitHub Actions uses the Windows x64 MSVC toolchain. Compiler path remapping removes local build paths from the executable.

```sh
cargo build --locked --release -p ifcnext-cli
cargo test --locked --workspace --no-fail-fast -- --include-ignored
cargo clippy --locked --workspace --all-targets -- -D warnings
python .github/scripts/package_windows.py
```

## License

This modified build is distributed under LGPL-3.0-or-later. See [COPYING.LESSER](COPYING.LESSER) and [COPYING](COPYING). Original author and copyright notices are retained. Dependency notices are in [THIRD-PARTY-LICENSES.txt](THIRD-PARTY-LICENSES.txt).

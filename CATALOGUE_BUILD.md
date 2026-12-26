# Build the precision screwdriver catalogue

The version 3 catalogue has one handle plate per round bit shaft diameter and one cap per drive and size. Purchased hardware has its own record. The retired [catalogues, drawings and source YAMLs](archive/README.md) are outside the active scanners.

## Pick a print pair

[Choose the handle and cap online](https://oomlout.github.io/oomlout_oobb_tool_precision_screwdriver_version_5/assembly/choose.html) or use the [print matrix](assembly/selection.csv). Each cap fits the shared 606 outer ring in CAD. The drive marking identifies the bit independently of its measured round shaft. The example uses a 100 mm long quarter-inch hex T5 with a 3.5 mm round shaft. Verify the actual bit, grip and bearing fit on a trial print.

The handle plate has five stable indices in left-to-right order. Use the body, key, cradle, lifter and insert from the same plate. The thumbnail for each role comes from the illustrated 3.5 mm example. Each individual STL is centred from its own production plate. Its SCAD file loads the adjacent STL. Edit the parent drawing to change its shape. Use direct links while indexed redirects await a refresh.

## Rebuild

Run `python action_make_all.py` for a populated build or use the explicit commands below. Install the OOBB and OOMP version 5 Python libraries used by this project, OpenSCAD, Blender, and the packages in `requirements-catalogue.txt`. Use `OPENSCAD_EXE` or `BLENDER_EXE` when needed.

```powershell
python catalogue.py build --populate --workers 4 --slice
python verify_screwdriver_version_3.py
python -m unittest discover -s tests -q
```

The build runs `working_oomp_populate`, synchronous `working_oomp` source materialisation, and `working_scad`. It exports the production and nominal meshes, a teal five-piece handle 3MF per shaft diameter, registered label STLs and a material-assigned banded 3MF per cap, studio sheets, cap face previews, illustrated assembly instructions, and Markdown navigation. `python working.py` also performs a populated build. Without `--populate`, the source YAMLs and catalogue definition already on disk control the build.

For a single variant, use e.g. `python catalogue.py build --filter version_3_label_top_torx_t5_size`. Use `python catalogue.py render` after exporting meshes independently, `python catalogue.py docs` for Markdown alone, and `python catalogue.py verify` to check navigation, local links, renders, and the manual. Published models live under `parts`, and each printable navigation leaf carries a byte-verified production STL. The shared instructions live under `assembly`. Editable P1S print projects and their plate descriptions are in `parts/<part-id>/` and the paginated collection is in `output/main/`. `working_3mf.py` retains each handle’s five individual pieces and each cap’s registered colour volumes. Use `--slice` to validate the delivered plates in Bambu Studio.

## Edit the design or instructions

- [Drawing routines](working_scad_version_3.py) use the existing multiline `p3` style. Grip stations and wrench lands are in `draw_handle_body_version_3`. The cap socket uses a 0.07 mm allowance on **diameter**.
- [Individual YAML definitions](config/part_details/) hold the shaft diameters and drive sizes. Keep sizes as quoted strings. [Populate](working_oomp_populate.py) checks their full IDs and owns the shared assembly sequence. Run with `--populate` after changing these.
- Run `python action_generate_readmes.py` to republish the guide, indexed pieces and selection files with unchanged CAD and assembly poses. The HTML includes the exact assembly PDF, inventory and selection CSV. Use `python presentation/scripts/lib/verify_offline.py assembly/assembly_instructions.html assembly/assembly_instructions.pdf assembly/parts.csv assembly/selection.csv` with Playwright Chromium to check them.
- [Colour separations](screwdriver_book/bands.py) use a local copy of the [OOMP Band 5 definitions](source_file/oomp_drive_type_colours.yaml) from `oomp_hardware_color_code/source_files/band_definition_band_5/working.yaml`. The 3MF writer splits the production cap at printable layer heights and preserves the registered face inlay.
- [README generation](screwdriver_book/readmes.py) links every active part to the [communal assembly guide](assembly/README.md). Five operations in populate supply the shared Markdown, the landscape A4 booklet and HTML viewer. The viewer opens on the cover. Parts is page 3 and steps 1–4 begin on page 4. Cumulative views show the assembly as each part is added, followed by the completed build, notes and sketch pages. The images use the production cap’s 3MF material assignments. The version README contains the print selector, colour key and design study.
- The studio and face renders reside in the canonical part folders. The shared illustrations, PDF, viewer, hardware inventory and source hashes live under [assembly](assembly/). Hardware codes identify specifications; redirect registration and website publication are separate operations.
- [OOBB README guidelines](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/README_GUIDELINES.md) · [Assembly instructions guide](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/ASSEMBLY_INSTRUCTIONS_GUIDE.md)

## Storage and Git history

The initial refresh was explicitly authorised to replace history after verification.
Verified worktree archives, hash manifests and original Git bundles are retained
outside this checkout under `C:/gh/_repository_recovery/catalogue_refresh_2026-11-14/`.
They preserve old navigation-only material and uncommitted work. Ignored build and
dependency caches are local and excluded from the published tree.

Normal future updates use ordinary commits. Do not reset history on each build.
Any future reset must preserve current files, all relevant refs, dirty/index changes
and remote-only work, then validate the final tree. Create a parentless commit from
that reviewed tree and publish only with an explicit old-remote-SHA lease. Verify an
independent full clone before expiring old local reflogs or collecting objects.
Do not claim GitHub server storage is reclaimed simply because its branch changed.

[Refresh record](MAINTENANCE.md)

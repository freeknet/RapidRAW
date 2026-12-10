import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prs3")
os.makedirs(OUT, exist_ok=True)
UNTESTED = ("**Not tested in the app by anyone.** Neither a person nor an AI agent has run this change in a build yet. "
            "It has only been checked with the {what} below.")
TYPES = [("bug", "Bug fix"), ("feature", "New feature"), (None, "Breaking change"), ("perf", "Performance improvement"),
         (None, "Code refactoring"), (None, "Documentation update"), ("ui", "UI/UX improvement"), (None, "Build/CI or Dependency update")]
P = {
 "l4": dict(title="remember the import dialog's file naming and date folder options",
  desc="Fixes #474. The import dialog forgot the file naming template and the date folder options every time the app restarted.",
  types=["bug"], tests=False, changes=[
   "`ImportSettingsModal.tsx`: loads the last used file naming template, \"organize by date\" and date folder format when the dialog opens, and saves them when an import starts.",
   "New `lastImportSettings` setting (`settings.rs`, `settings.ts`)."]),
 "l5": dict(title="delete all files of a raw and jpeg group together",
  desc="Fixes #1955 and #1584. With RAW+JPEG grouping on, deleting a grouped image only deleted the visible file, leaving the other file of the pair and the XMP sidecars behind.",
  types=["feature"], tests=False, changes=[
   "New option \"delete all files of a group\" in the grouping view options (`LibraryHeader.tsx`, `deleteGroupedFiles` setting in `settings.rs` / `settings.ts`). It's off by default.",
   "With it on, `useFileOperations.ts` expands a deletion to every file of the group (`imageGrouping.ts`).",
   "`file_ops.rs`: XMP sidecars (`IMG.xmp` and `IMG.CR2.xmp`) of deleted files go to the trash with them.",
   "New strings in every locale (English text in `vi.json`)."]),
 "n1": dict(title="match lenses by their words like lensfun and try saved lenses first",
  desc="Fixes #1689, #1748 and #2010. Lens profile selection could pick the wrong calibration entry for a lens (for example a full-frame lens on a crop body, #1689), often failed to find a lens when the EXIF name used a different word order or punctuation than the lens database, and ignored lenses the user had already saved.",
  types=["bug"], tests=True, changes=[
   "`lens_correction.rs`: lens names are matched by their words, the way lensfun does, so word order and punctuation no longer matter.",
   "Lenses saved in \"My lenses\" are tried first (`set_saved_lenses`, fed from the settings when they load and change in `settings.rs`).",
   "Ties between calibration entries are broken by the crop factor closest to the camera's instead of taking the last entry, and distortion or vignetting data is taken from another crop entry of the same lens when the chosen one lacks it.",
   "Keeps upstream's cached lens lookup."]),
 "n3": dict(title="rename the centré adjustment keys to centre and keep loading old edits",
  desc="Fixes #1480. The vignette and radial mask centre keys were spelled `centré`, `centréX` and `centréY`. They were the only non-ASCII keys in the saved adjustments, which trips up tools and scripts that read sidecars and presets.",
  types=["bug"], tests=True, changes=[
   "The keys are now `centre`, `centreX` and `centreY` in the frontend (`adjustments.ts`, `Details.tsx`, `CenterMarkerShape.tsx`) and the backend (`uniforms.rs`, `auto_adjust.rs`, `lut_processing.rs`), including upstream's new video look code (`video/model.rs`, `render/gpu/pipelines.rs`).",
   "Old keys are moved to the new ones when sidecars, presets and community presets load (`migrateLegacyAdjustmentKeys` in `adjustments.ts`, `usePresets.ts`, `CommunityPage.tsx`), and the renderer still reads the old keys (`adjustment_utils.rs`), so existing edits look the same.",
   "The saved copy and paste settings are renamed too (`settings.rs`)."]),
 "p1": dict(title="render each culling preview once, keep it and prefetch the next",
  desc="Part of #521. In the culling view every image was rendered again each time it was shown, and stepping back to an image rendered it from scratch.",
  types=["perf"], tests=False, changes=[
   "`CullingView.tsx`: one preview render per image is shared between the views that show it, finished renders stay cached after navigating away, and the next image's preview starts once the current one is shown."]),
 "p2": dict(title="cap batch decode workers at four and size them by free memory",
  desc="Fixes #1753 and #412. Pasting adjustments onto many images or regenerating thumbnails started one full RAW decode per CPU thread, which could use all memory and make the app unresponsive.",
  types=["perf", "bug"], tests=True, changes=[
   "`sidecars.rs`: batch workers are capped at four (`MAX_BATCH_WORKERS`) and limited by the currently free memory instead of the total, with at least one worker.",
   "Unit tests for `batch_worker_count`."]),
 "p3": dict(title="render only the newest crop preview while dragging the crop",
  desc="Dragging the crop quickly queued up an uncropped preview render for every move, so the preview fell further and further behind the cursor.",
  types=["perf"], tests=True, changes=[
   "New `render/latest_wins.rs`: a small guard that lets only the newest request run, so superseded previews skip their render instead of waiting behind the running one. Unit tests included.",
   "`render/commands.rs`: `generate_uncropped_preview` (upstream's current body) runs inside that guard.",
   "`useImageProcessing.ts`: ignores results from superseded requests."]),
 "d1": dict(title="keep the full crop of compressed fujifilm raf files",
  desc="Fixes #2156. Compressed RAF files (for example from the X-Pro2) came out 96 pixels narrower than uncompressed ones, 5904x4000 instead of 6000x4000. dnglab takes the active area from the camera definition and the crop from the file, and RapidRAW intersected the two, so the crop was cut.",
  types=["bug"], tests=True, synthetic=True, changes=[
   "`raw_processing.rs`: for compressed RAFs whose active area is narrower than the decoded crop, the active area is extended to the crop (`extend_active_area_to_crop`, `keep_raf_crop`).",
   "Applied both when developing and when reading the developed dimensions, so the reported size matches.",
   "Three unit tests."]),
 "g1": dict(title="clamp the preview region to the image and wait for gpu readbacks in short steps",
  desc="Two GPU fixes. At high zoom or when panning to the image edge, the normalized preview region could round to one pixel past the image or to zero pixels, which made the region copy fail validation, so the frame never showed. Separately, some drivers end a long `device.poll` wait early, which failed exports.",
  types=["bug"], tests=True, changes=[
   "`processor.rs`: new `Roi::from_normalized` that rounds the start and size together and keeps the region inside the image; used by `preview_worker.rs`.",
   "Readbacks wait in short steps (`wait_in_steps`, `wait_for_submission`) in `read_texture_rows`, `complete_analytics_readback` and `read_buffer`, on top of upstream's readback pool.",
   "Seven unit tests."]),
 "tca": dict(title="skip tca sampling on images smaller than 2x2",
  desc="Lens TCA (chromatic aberration) sampling read one pixel past the image on images 1 pixel wide or high, because the bilinear sample always reads `x0 + 1`. With upstream's new unchecked texel reader that is an out-of-bounds read.",
  types=["bug"], tests=True, changes=[
   "`geometry.rs`: `interpolate_pixel_with_tca` returns early for images smaller than 2x2.",
   "Two unit tests; the small-image one failed before the fix."]),
}
CHECKS = open(os.path.join(OUT, "checks.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(OUT, "checks.txt")) else ""
checks = {}
for line in CHECKS.splitlines():
    if ":" in line:
        k, v = line.split(":", 1); checks[k.strip()] = v.strip()
for slug, p in P.items():
    tl = "\n".join(f"- [{'x' if k and k in p['types'] else ' '}] {n}" for k, n in TYPES)
    ch = "\n".join(f"- {c}" for c in p["changes"])
    what = "unit tests and static checks" if p["tests"] else "static checks"
    t = UNTESTED.format(what=what)
    if p.get("synthetic"):
        t += " The unit tests use synthetic image dimensions, not a real compressed RAF file."
    c = checks.get(slug, "CHECKS_PENDING")
    body = f"""## Description

{p['desc']}

## Type of Change

{tl}

## Changes Made

{ch}

## Screenshots/Videos

None.

## Testing

- [ ] These changes were tested locally by a human and confirmed to work.
- [{' ' if p['tests'] else ' '}] I haven't added any automated tests to the code because the codebase currently lacks a test suite.

{t}

Based on main (462ffb3d). {c}

**Test Configuration:**

- **OS:** Windows 10 Pro 22H2
- **Hardware:** AMD Radeon RX 580 (Vulkan backend)

## Checklist

- [x] My code follows the project's code style
- [x] I haven't added unnecessary AI-generated code comments
- [x] My changes generate no new warnings or errors

## Additional Notes

None.

## AI Disclaimer:

Please state the involvement of AI in this PR:

- [ ] This PR is created by an AI agent
- [x] This PR is mostly AI-generated but edited/merged together by a human
- [ ] This PR was handwritten with AI assistance (spell check, logic suggestions, error resolving)
- [ ] This PR contains only blood, sweat, and coffee (AI-free)
"""
    open(os.path.join(OUT, slug + ".md"), "w", encoding="utf-8", newline="\n").write(body)
    open(os.path.join(OUT, slug + ".title"), "w", encoding="utf-8", newline="\n").write(p["title"])
print("written", len(P))

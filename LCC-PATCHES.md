# LCC patches on the `lcc` branch

Sam's local changes to BlenderDMX for the Lifeway Church Celina (LCC) sanctuary visualizer
(`sanctuary-lights.blend`, Vista 3 sending sACN universes 1 and 2, Blender 5.3).

- The branch lives in the worktree `.worktrees/lcc` of Sam's fork clone, and Blender links to that worktree.
- `main` tracks upstream (open-stage/blender-dmx). `lcc` is based on `main` at ff82a30 (version 2.3.2 plus the #373 fix).
- Nothing on `lcc` is pushed or offered upstream.

| Change | Commit on `lcc` | Upstream status |
|---|---|---|
| Pixel addressing of multipixel fixtures (#373) | none, already in `main` | Merged upstream in ff82a30 |
| Fuze Focus blur | `feat: soften beam edge and blur gobo from Focus1` | Local only, not reported upstream |
| Master dimmer and whole-bar amber/white/UV on pixel fixtures | `feat: apply master dimmer and whole-bar amber/white/UV to pixel fixtures` | Local only, not reported upstream |
| Vista Preview opens in Rendered | `feat: open the Vista Preview workspace in Rendered shading` | Local only, LCC-specific, not for upstream |
| Gobo spin runs live, without the timeline | `feat: spin rotating gobos live from network DMX` | Local only, not reported upstream |

## 1. Pixel addressing (#373), now upstream

- **What:** geometry names are matched exactly (`g == geometry`) instead of by substring when updating colour and dimmer.
- **Why:** with substring matching, `Beam_1` also matched `Beam_10`-`Beam_12`. Pixel 1 of each 59-ch COLORdash bar
  showed pixel 12's colour.
- **Status:** Sam reported it as https://github.com/open-stage/blender-dmx/issues/373. Upstream fixed it in ff82a30
  ("Improve pixel addressing of multipixel fixtures fix #373"). That commit is the same four-line change Sam had
  patched locally, so `lcc` carries no commit for it.

## 2. Fuze Focus blur (`fixture.py`, `panels/fixtures.py`)

- **What:** the Focus1 channel softens the spot edge (spot Blend) and blurs the gobo and iris images. The blur is
  16 texture samples over a disc, in the EEVEE gobo material and in the light node tree. The amount grows with the
  distance of Focus from a per-fixture "sharp" value.
  - Settings per fixture: Sharp Focus (default 50%), Blur Range (40%) and Blur Strength (1.0).
  - They are in a "Focus Blur" box under the DMX sidebar's Fixtures list, for selected fixtures that have Focus1.
- **Why:** the Fuze SFX preset (Focus 80, Zoom 85, Iris 100) is soft-edged in the building. BlenderDMX ignored
  Focus, so Blender drew it with a hard edge.
- **Scope:** only fixtures with a Focus1 channel run the code. In the sanctuary file that is the two Fuze SFX.
- **Details and tests:** `AVL/.agents/tasks/blenderdmx-focus-patch/report.md`.

## 3. Master dimmer and whole-bar amber/white/UV (`fixture.py`)

- **What:** some pixel fixtures put whole-fixture values on a geometry that has no lens or light. On these fixtures
  the values are moved onto every pixel geometry:
  - The master dimmer multiplies each pixel's dimmer.
  - Amber, white and UV fill each pixel's empty colour slots and mix on top of the pixel's own RGB.
- **Why:** the COLORdash Batten H12X IP in 59Ch mode puts the master dimmer (ch 1-2) and amber/white/UV (ch 51-53)
  on `Body`. BlenderDMX dropped them, so a bar at master 0 still lit and the whole-bar wash never showed.
- **Brightness rule:** each pixel's brightness is master x virtual pixel dimmer. An unset virtual dimmer counts as
  full, so with Vista alone a bar renders as master x RGB.
  - This follows the GDTF: ch 1-2 is the Grand master, and each `Beam_n` virtual Dimmer multiplies that pixel's RGB.
  - At master full the bar looks as before the patch.
  - The commit message explains the choice and its limits, including what happens with the BlenderDMX programmer.
- **Scope:** fixtures with two or more emitting colour geometries plus an emitter-less one. In the sanctuary file
  that is only the five 59-ch bars. The 14-ch bars and every other fixture are unchanged.
- **Background:** `AVL/.agents/tasks/sanctuary-59ch-fix2/report.md` (proposal) and `sanctuary-59ch-diagnosis/`.

## 4. Vista Preview opens in Rendered (`lcc_viewport.py`, two calls in `__init__.py`)
- **What:** a persistent `load_post` handler. After a file opens, it sets the 3D view(s) of the workspace named
  "Vista Preview" to Rendered, on every screen of that workspace. While the file is open, a check every 0.5 s
  (`bpy.app.timers`) sets any Vista Preview screen it has not seen yet to Rendered once. That covers the copy Blender
  makes for Window > New Main Window and a second main window switching to the Vista Preview tab. Screens it has
  already set are left alone, so a manual Z > Solid stays until the next open. Window > New Window is not covered:
  it opens a child window with no workspace tabs, so it can't show Vista Preview.
- **Why:** Blender resets every Rendered 3D view to Solid when it reads a .blend, and when it copies a screen. No
  setting keeps it (`AVL/.agents/tasks/sanctuary-vista-preview-shading/report.md`).
- **Scope:** nothing happens in a file without a "Vista Preview" workspace. Other workspaces, the scene and DMX are
  not touched, and no timer runs. It registers after BlenderDMX's handlers and unregisters first, before BlenderDMX's
  `load_post.clear()`. The remove is guarded, so either order is safe.
- **Details and tests:** `AVL/.agents/tasks/sanctuary-cyc-narrow-handler/report.md`.

## 5. Live gobo spin (`fixture.py`, `dmx.py`)

- **What:** while a network input (sACN, Art-Net, Sinette, PSN) runs BlenderDMX's 24 Hz render timer, a gobo
  rotation value (Gobo1PosRotate/Gobo2PosRotate, degrees per second from the profile) is stored on the fixture and
  the timer adds speed x real elapsed time to the gobo angle. Index values set the exact angle, speed 0 holds it, and
  a hidden gobo stops spinning. Upstream's frame driver is still used when recording keyframes (auto-keying or the
  Recorder) and when no network input runs (the programmer alone).
- **Why:** upstream's driver `speed * frame / fps` only moves while the timeline plays. With it stopped, each new
  spin value just jumps the gobo to a fixed angle (speed x current frame / fps).
- **Scope:** only fixtures with a live spin speed are touched on each tick. In the sanctuary file: the two Fuze SFX.
- **Details and tests:** `AVL/.agents/tasks/blenderdmx-gobo-spin/report.md`.

## After upstream releases a new version

1. In the main clone, update `main`: `git -C /Users/sam/development/blender-dmx pull --ff-only`.
2. Check whether upstream now handles Focus1 (search `fixture.py` for `Focus1`) or pixel-bar master dimmers. If it
   does, drop that commit.
3. Rebase: `git -C /Users/sam/development/blender-dmx/.worktrees/lcc rebase main`. Fix any conflicts.
4. Restart Blender, open `sanctuary-lights.blend` and tick Enable sACN Input (sidebar > DMX > Protocols > sACN).
5. Check the Fuze Focus (the "Focus now" line moves), a 59-ch bar's master dimmer and a Fuze gobo spin (it turns
   with the timeline stopped) in Vista.

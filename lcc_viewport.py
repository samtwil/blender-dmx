# Copyright (C) 2026 Sam Wilson
#
# This file is part of BlenderDMX.
#
# BlenderDMX is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# BlenderDMX is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along
# with this program. If not, see <https://www.gnu.org/licenses/>.

# LCC local patch: open the "Vista Preview" workspace's 3D view in Rendered.
#
# Blender sets every Rendered 3D view back to Solid when it reads a .blend
# (view3d_space_blend_read_data) and when it copies a screen for a second
# window (view3d_duplicate). After a file opens, this sets the 3D views of the
# "Vista Preview" workspace to Rendered. While the file is open, a check every
# half second sets any Vista Preview screen it has not seen yet to Rendered
# once: the copy Blender makes for Window > New Main Window, or when another
# main window switches to the Vista Preview tab. Screens it has already set are
# left alone. Other workspaces, the scene and DMX are not touched. Without a
# workspace named "Vista Preview" it does nothing.

import bpy

WORKSPACE_NAME = "Vista Preview"

CHECK_INTERVAL = 0.5  # seconds
_seen_screens = set()  # session_uid of Vista Preview screens already set


def _set_rendered(screen):
    _seen_screens.add(screen.session_uid)
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.type = "RENDERED"


def _check_windows():
    for window in bpy.context.window_manager.windows:
        if window.workspace is None or window.workspace.name != WORKSPACE_NAME:
            continue
        if window.screen.session_uid not in _seen_screens:
            _set_rendered(window.screen)
    return CHECK_INTERVAL


def _stop_check():
    if bpy.app.timers.is_registered(_check_windows):
        bpy.app.timers.unregister(_check_windows)


@bpy.app.handlers.persistent
def onLoadFileVistaPreview(dummy):
    _stop_check()
    _seen_screens.clear()
    workspace = bpy.data.workspaces.get(WORKSPACE_NAME)
    if workspace is None:
        return
    for screen in workspace.screens:
        _set_rendered(screen)
    bpy.app.timers.register(_check_windows, first_interval=CHECK_INTERVAL)


def register():
    if onLoadFileVistaPreview not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(onLoadFileVistaPreview)


def unregister():
    if onLoadFileVistaPreview in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(onLoadFileVistaPreview)
    _stop_check()
    _seen_screens.clear()

import os
import threading
import time
import traceback
import open3d as o3d
import open3d.visualization.gui as gui
import open3d.visualization.rendering as rendering
import metrics
import models

METHODS = models.METHODS
DISPLAY_MODES = ["Surface", "Surface + edges", "Edges only"]

app = gui.Application.instance
app.initialize()
window = app.create_window("Mesh Simplification", 1280, 720)
em = window.theme.font_size

scene = gui.SceneWidget()
scene.scene = rendering.Open3DScene(window.renderer)
material = rendering.MaterialRecord()
material.shader = "defaultLit"
edge_material = rendering.MaterialRecord()
edge_material.shader = "unlitLine"
edge_material.line_width = 1.5
edge_material.base_color = (0, 0, 0, 1)

model_box = gui.Combobox()
for name in models.MODELS:
    model_box.add_item(name)
method_box = gui.Combobox()
for method in METHODS:
    method_box.add_item(method)
level_box = gui.Combobox()
for level in models.LEVELS:
    level_box.add_item(f"{level:.0%}")
percent_edit = gui.NumberEdit(gui.NumberEdit.DOUBLE)
percent_edit.double_value = 50
display_box = gui.Combobox()
for mode in DISPLAY_MODES:
    display_box.add_item(mode)
status = gui.Label("")
progress = gui.ProgressBar()
info = gui.Label("")
open_button = gui.Button("Open model...")
export_button = gui.Button("Export simplified...")
last_simplified = None

panel = gui.Vert(0.5 * em, gui.Margins(em, em, em, em))
panel.add_child(open_button)
panel.add_child(gui.Label("Model"))
panel.add_child(model_box)
panel.add_child(gui.Label("Method"))
panel.add_child(method_box)
panel.add_child(gui.Label("Preset"))
panel.add_child(level_box)
panel.add_child(gui.Label("Keep triangles (%)"))
panel.add_child(percent_edit)
panel.add_child(gui.Label("Display"))
panel.add_child(display_box)
panel.add_child(export_button)
panel.add_child(status)
panel.add_child(progress)
panel.add_child(info)

window.add_child(scene)
window.add_child(panel)


def set_controls_enabled(enabled):
    for widget in (open_button, model_box, method_box, level_box, percent_edit, export_button):
        widget.enabled = enabled


def set_progress(value, text):
    def apply():
        progress.value = value
        status.text = text
    app.post_to_main_thread(window, apply)


def update():
    set_controls_enabled(False)
    name = model_box.selected_text
    method = method_box.selected_text
    percent = min(max(percent_edit.double_value, 0.01), 100)
    percent_edit.double_value = percent
    level = percent / 100
    threading.Thread(target=run_safely, args=(name, method, level), daemon=True).start()


def run_safely(name, method, level):
    try:
        work(name, method, level)
    except Exception as error:
        traceback.print_exc()
        message = f"Error: {error}"
        app.post_to_main_thread(window, lambda: show_error(message))


def show_error(message):
    status.text = message
    progress.value = 0
    set_controls_enabled(True)


def work(name, method, level):
    set_progress(0.1, f"Loading {name}...")
    original = models.load(name)

    set_progress(0.3, "Simplifying...")
    start = time.perf_counter()
    simplified = METHODS[method](original, level)
    seconds = time.perf_counter() - start
    unshifted = o3d.geometry.TriangleMesh(simplified)
    unshifted.compute_vertex_normals()

    set_progress(0.6, "Measuring error...")
    chamfer, hausdorff = metrics.shape_error(original, simplified)

    set_progress(0.8, "Preparing display...")
    original.compute_vertex_normals()
    simplified.compute_vertex_normals()
    width = original.get_axis_aligned_bounding_box().get_extent()[0]
    simplified.translate((width * 1.2, 0, 0))

    geometries = []
    for mesh_name, mesh in (("original", original), ("simplified", simplified)):
        geometries.append((mesh_name, mesh, material))
        edges = o3d.geometry.LineSet.create_from_triangle_mesh(mesh)
        geometries.append((mesh_name + "_edges", edges, edge_material))

    text = (
        "Left: original\nRight: simplified\n\n"
        f"Method: {method}\n"
        f"Level: {level:.1%}\n"
        f"Original: {len(original.triangles)} triangles\n"
        f"Simplified: {len(simplified.triangles)} triangles\n"
        f"Time: {seconds:.2f} s\n"
        f"Chamfer: {chamfer:.3%}\n"
        f"Hausdorff: {hausdorff:.3%}"
    )
    app.post_to_main_thread(window, lambda: show(geometries, text, unshifted))


def show(geometries, text, unshifted):
    global last_simplified
    last_simplified = unshifted
    scene.scene.clear_geometry()
    for name, geometry, geometry_material in geometries:
        scene.scene.add_geometry(name, geometry, geometry_material)
    apply_display(display_box.selected_index)
    bounds = scene.scene.bounding_box
    scene.setup_camera(60, bounds, bounds.get_center())
    info.text = text
    progress.value = 1.0
    status.text = "Done"
    set_controls_enabled(True)


def apply_display(index):
    show_surface = index != 2
    show_edges = index != 0
    for name in ("original", "simplified"):
        scene.scene.show_geometry(name, show_surface)
        scene.scene.show_geometry(name + "_edges", show_edges)


def pick_preset(index):
    percent_edit.double_value = models.LEVELS[index] * 100
    update()


def open_model():
    dialog = gui.FileDialog(gui.FileDialog.OPEN, "Open a 3D model", window.theme)
    dialog.add_filter(".ply .obj .stl .off .gltf .glb", "3D models")
    dialog.set_on_cancel(window.close_dialog)
    dialog.set_on_done(model_chosen)
    window.show_dialog(dialog)


def model_chosen(path):
    window.close_dialog()
    name = os.path.basename(path)
    models.MODELS[name] = path
    model_box.add_item(name)
    model_box.selected_index = model_box.number_of_items - 1
    update()


def export_model():
    dialog = gui.FileDialog(gui.FileDialog.SAVE, "Export simplified model", window.theme)
    dialog.add_filter(".ply .obj .stl", "3D models")
    dialog.set_on_cancel(window.close_dialog)
    dialog.set_on_done(export_chosen)
    window.show_dialog(dialog)


def export_chosen(path):
    window.close_dialog()
    if o3d.io.write_triangle_mesh(path, last_simplified):
        status.text = f"Exported to {path}"
    else:
        status.text = f"Could not export to {path}"


def on_layout(context):
    rect = window.content_rect
    panel_width = 15 * em
    scene.frame = gui.Rect(rect.x, rect.y, rect.width - panel_width, rect.height)
    panel.frame = gui.Rect(scene.frame.get_right(), rect.y, panel_width, rect.height)


model_box.set_on_selection_changed(lambda text, index: update())
method_box.set_on_selection_changed(lambda text, index: update())
level_box.set_on_selection_changed(lambda text, index: pick_preset(index))
percent_edit.set_on_value_changed(lambda value: update())
display_box.set_on_selection_changed(lambda text, index: apply_display(index))
open_button.set_on_clicked(open_model)
export_button.set_on_clicked(export_model)
window.set_on_layout(on_layout)
update()
app.run()

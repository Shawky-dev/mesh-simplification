import time
import open3d as o3d
import open3d.visualization.gui as gui
import open3d.visualization.rendering as rendering
import simplify

DISPLAY_MODES = ["Surface", "Surface + edges", "Edges only"]

app = gui.Application.instance
app.initialize()
window = app.create_window("Mesh Simplification", 1280, 720)
em = window.theme.font_size

# 3D view
scene = gui.SceneWidget()
scene.scene = rendering.Open3DScene(window.renderer)
material = rendering.MaterialRecord()
material.shader = "defaultLit"
edge_material = rendering.MaterialRecord()
edge_material.shader = "unlitLine"
edge_material.line_width = 1.5
edge_material.base_color = (0, 0, 0, 1)  # black, fully opaque

# Side panel
model_box = gui.Combobox()
for name in simplify.MODELS:
    model_box.add_item(name)
level_box = gui.Combobox()
for level in simplify.LEVELS:
    level_box.add_item(f"{level:.0%}")
percent_edit = gui.NumberEdit(gui.NumberEdit.DOUBLE)
percent_edit.set_limits(1, 100)
percent_edit.double_value = 50
display_box = gui.Combobox()
for mode in DISPLAY_MODES:
    display_box.add_item(mode)
info = gui.Label("")

panel = gui.Vert(0.5 * em, gui.Margins(em, em, em, em))
panel.add_child(gui.Label("Model"))
panel.add_child(model_box)
panel.add_child(gui.Label("Preset"))
panel.add_child(level_box)
panel.add_child(gui.Label("Keep triangles (%)"))
panel.add_child(percent_edit)
panel.add_child(gui.Label("Display"))
panel.add_child(display_box)
panel.add_child(info)

window.add_child(scene)
window.add_child(panel)


def update():
    original = simplify.load(model_box.selected_text)
    level = percent_edit.double_value / 100

    start = time.perf_counter()
    simplified = simplify.quadric(original, level)
    seconds = time.perf_counter() - start

    original.compute_vertex_normals()
    simplified.compute_vertex_normals()
    width = original.get_axis_aligned_bounding_box().get_extent()[0]
    simplified.translate((width * 1.2, 0, 0))

    scene.scene.clear_geometry()
    for name, mesh in (("original", original), ("simplified", simplified)):
        scene.scene.add_geometry(name, mesh, material)
        edges = o3d.geometry.LineSet.create_from_triangle_mesh(mesh)
        scene.scene.add_geometry(name + "_edges", edges, edge_material)
    apply_display(display_box.selected_index)
    bounds = scene.scene.bounding_box
    scene.setup_camera(60, bounds, bounds.get_center())

    info.text = (
        "Left: original\nRight: simplified\n\n"
        f"Level: {level:.1%}\n"
        f"Original: {len(original.triangles)} triangles\n"
        f"Simplified: {len(simplified.triangles)} triangles\n"
        f"Time: {seconds:.2f} s"
    )


def apply_display(index):
    show_surface = index != 2  # every mode except "Edges only"
    show_edges = index != 0  # every mode except "Surface"
    for name in ("original", "simplified"):
        scene.scene.show_geometry(name, show_surface)
        scene.scene.show_geometry(name + "_edges", show_edges)


def pick_preset(index):
    percent_edit.double_value = simplify.LEVELS[index] * 100
    update()


def on_layout(context):
    rect = window.content_rect
    panel_width = 15 * em
    scene.frame = gui.Rect(rect.x, rect.y, rect.width - panel_width, rect.height)
    panel.frame = gui.Rect(scene.frame.get_right(), rect.y, panel_width, rect.height)


model_box.set_on_selection_changed(lambda text, index: update())
level_box.set_on_selection_changed(lambda text, index: pick_preset(index))
percent_edit.set_on_value_changed(lambda value: update())
display_box.set_on_selection_changed(lambda text, index: apply_display(index))
window.set_on_layout(on_layout)
update()
app.run()

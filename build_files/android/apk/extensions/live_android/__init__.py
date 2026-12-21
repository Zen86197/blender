# Live Android v0.6.0 — mode mudah Prisma di dalam Blender Android.
# Mesin/fitur Blender asli; addon ini hanya wajah tombol besarnya.
bl_info = {
    "name": "Live Android",
    "author": "Airi untuk Nabil",
    "version": (0, 7, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Live Android",
    "description": "Mode modeling semudah Prisma, fitur Blender asli",
    "category": "3D View",
}

import bpy
from bpy.app.handlers import persistent

BENTUK = [
    ("KUBUS", "Kubus", "primitive_cube_add"),
    ("BOLA", "Bola", "primitive_uv_sphere_add"),
    ("SILINDER", "Silinder", "primitive_cylinder_add"),
    ("KERUCUT", "Kerucut", "primitive_cone_add"),
    ("TORUS", "Torus", "primitive_torus_add"),
    ("MONKEY", "Monkey", "primitive_monkey_add"),
]
ALAT = [("GESER", "Geser", "builtin.move"),
        ("PUTAR", "Putar", "builtin.rotate"),
        ("SKALA", "Skala", "builtin.scale")]


def sembunyi_tulang(scene):
    n = 0
    for obj in scene.objects:
        if obj.type == "ARMATURE":
            obj.hide_viewport = True
            obj.show_in_front = False
            n += 1
    return n


def tampil_tulang(scene):
    n = 0
    for obj in scene.objects:
        if obj.type == "ARMATURE":
            obj.hide_viewport = False
            n += 1
    return n


def terapkan_warna(obj, rgb):
    """Warna ke Principled Base Color; buat material bila belum ada."""
    mats = obj.data.materials
    if len(mats) == 0 or mats[0] is None:
        mat = bpy.data.materials.new(name="LiveWarna")
        mat.use_nodes = True
        if len(mats) == 0:
            mats.append(mat)
        else:
            mats[0] = mat
    else:
        mat = mats[0]
        mat.use_nodes = True
    for node in mat.node_tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            node.inputs["Base Color"].default_value = (*rgb, 1.0)
            return True
    return False


def pastikan_workspace():
    """Workspace Live Android ada + aktif. Diam bila tanpa window."""
    win = bpy.context.window
    if win is None:
        return None
    ws = bpy.data.workspaces.get("Live Android")
    if ws is None:
        try:
            bpy.ops.workspace.duplicate()
            ws = win.workspace
            ws.name = "Live Android"
        except Exception:
            return None
    return ws


@persistent
def live_load_post(*_):
    # Tiap file dibuka: tulang sembunyi, mode tidak mati.
    try:
        sembunyi_tulang(bpy.context.scene)
    except Exception:
        pass


class LIVE_OT_tambah_bentuk(bpy.types.Operator):
    bl_idname = "live.tambah_bentuk"
    bl_label = "Tambah Bentuk"
    bl_options = {"REGISTER", "UNDO"}
    kind: bpy.props.EnumProperty(items=[(k, l, "") for k, l, _ in BENTUK])

    def execute(self, context):
        fn = dict((k, f) for k, _, f in BENTUK)[self.kind]
        getattr(bpy.ops.mesh, fn)()
        return {"FINISHED"}


class LIVE_MT_tambah(bpy.types.Menu):
    bl_idname = "LIVE_MT_tambah"
    bl_label = "Tambah Bentuk"

    def draw(self, context):
        for kind, label, _ in BENTUK:
            self.layout.operator("live.tambah_bentuk", text=label).kind = kind


class LIVE_OT_alat(bpy.types.Operator):
    bl_idname = "live.alat"
    bl_label = "Alat"
    nama: bpy.props.EnumProperty(items=[(k, l, "") for k, l, _ in ALAT])

    def execute(self, context):
        tool = dict((k, t) for k, _, t in ALAT)[self.nama]
        bpy.ops.wm.tool_set_by_id(name=tool)
        return {"FINISHED"}


class LIVE_OT_warna(bpy.types.Operator):
    bl_idname = "live.warna"
    bl_label = "Warna Objek"
    bl_options = {"REGISTER", "UNDO"}
    warna: bpy.props.FloatVectorProperty(
        subtype="COLOR", size=3, min=0.0, max=1.0, default=(0.1, 0.8, 0.7))

    def execute(self, context):
        obj = context.active_object
        if obj is None or obj.type != "MESH":
            self.report({"WARNING"}, "Pilih objek mesh dulu")
            return {"CANCELLED"}
        terapkan_warna(obj, tuple(self.warna))
        return {"FINISHED"}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)


class LIVE_OT_tulang_toggle(bpy.types.Operator):
    bl_idname = "live.tulang_toggle"
    bl_label = "Tulang Tampil/Sembunyi"

    def execute(self, context):
        arms = [o for o in context.scene.objects if o.type == "ARMATURE"]
        if not arms:
            self.report({"INFO"}, "Tidak ada tulang di scene ini")
            return {"CANCELLED"}
        if any(not o.hide_viewport for o in arms):
            sembunyi_tulang(context.scene)
        else:
            tampil_tulang(context.scene)
        return {"FINISHED"}


class LIVE_OT_mode_lanjutan(bpy.types.Operator):
    bl_idname = "live.mode_lanjutan"
    bl_label = "Mode Lanjutan Blender"

    def execute(self, context):
        ws = bpy.data.workspaces.get("Layout")
        if ws:
            context.window.workspace = ws
        return {"FINISHED"}


class LIVE_OT_mode_live(bpy.types.Operator):
    bl_idname = "live.mode_live"
    bl_label = "Mode Live Android"

    def execute(self, context):
        ws = pastikan_workspace()
        if ws:
            context.window.workspace = ws
        sembunyi_tulang(context.scene)
        return {"FINISHED"}


class VIEW3D_PT_live_toolbar(bpy.types.Panel):
    bl_label = "Live Android"
    bl_idname = "VIEW3D_PT_live_toolbar"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Live Android"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.scale_y = 2.4
        col.operator("live.prisma_penuh", text="Mode Prisma Penuh",
                     icon="FULLSCREEN_ENTER")
        col.menu("LIVE_MT_tambah", text="Tambah", icon="ADD")
        for kind, label, _ in ALAT:
            col.operator("live.alat", text=label).nama = kind
        col.operator("live.warna", text="Warna", icon="COLOR")
        col.operator("live.tulang_toggle", text="Tulang", icon="ARMATURE_DATA")
        col.separator()
        col.operator("live.mode_lanjutan", text="Mode Lanjutan", icon="PREFERENCES")


class VIEW3D_PT_live_properti(bpy.types.Panel):
    bl_label = "Objek Terpilih"
    bl_idname = "VIEW3D_PT_live_properti"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Live Android"

    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        if obj is None:
            layout.label(text="Ketuk objek untuk memilih")
            return
        layout.label(text=obj.name, icon="OBJECT_DATA")
        col = layout.column(align=True)
        col.scale_y = 1.8
        col.prop(obj, "location", text="Posisi")
        col.prop(obj, "scale", text="Ukuran")
        arms = [o for o in context.scene.objects if o.type == "ARMATURE"]
        if arms:
            hidden = all(o.hide_viewport for o in arms)
            layout.label(text="Tulang: tersembunyi" if hidden else "Tulang: tampil")


# --- Mode Prisma Penuh: chrome Blender sembunyi, toolbar bawah gambar sendiri ---
TOMBOL = [("TAMBAH", "Tambah"), ("GESER", "Geser"), ("PUTAR", "Putar"),
          ("SKALA", "Skala"), ("WARNA", "Warna"), ("TULANG", "Tulang"),
          ("LANJUTAN", "Lanjutan")]
BAR_H = 76


def tombol_di(x, y, w, h):
    if y > BAR_H or x < 0 or x >= w or w <= 0:
        return None
    return TOMBOL[min(len(TOMBOL) - 1, int(x / (w / len(TOMBOL))))][0]


def _kotak(x, y, w, h, warna):
    import gpu
    from gpu_extras.batch import batch_for_shader
    shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    batch = batch_for_shader(shader, "TRIS",
        {"pos": [(x, y), (x + w, y), (x + w, y + h),
                 (x, y), (x + w, y + h), (x, y + h)]})
    gpu.state.blend_set("ALPHA")
    shader.bind()
    shader.uniform_float("color", warna)
    batch.draw(shader)
    gpu.state.blend_set("NONE")


def _gambar_bar():
    import blf
    region = bpy.context.region
    if region is None:
        return
    w = region.width
    _kotak(0, 0, w, BAR_H, (0.03, 0.10, 0.13, 0.96))       # navy logo B
    _kotak(0, BAR_H, w, 3, (0.05, 0.65, 0.60, 1.0))        # garis teal
    bw = w / len(TOMBOL)
    blf.size(0, 20)
    for i, (_kode, label) in enumerate(TOMBOL):
        tw, _th = blf.dimensions(0, label)
        blf.color(0, 0.92, 0.97, 0.97, 1.0)
        blf.position(0, i * bw + (bw - tw) / 2, BAR_H / 2 - 7, 0)
        blf.draw(0, label)


def _chrome(context, tampil):
    space = context.space_data
    for attr in ("show_region_header", "show_region_toolbar", "show_region_ui"):
        if hasattr(space, attr):
            setattr(space, attr, tampil)


class LIVE_OT_prisma_penuh(bpy.types.Operator):
    bl_idname = "live.prisma_penuh"
    bl_label = "Mode Prisma Penuh"
    _handle = None

    def _keluar(self, context):
        try:
            if context.screen.show_fullscreen:
                bpy.ops.screen.screen_full_area(use_hide_panels=True)
        except Exception:
            pass
        if self._handle:
            bpy.types.SpaceView3D.draw_handler_remove(self._handle, "WINDOW")
            self._handle = None
        _chrome(context, True)

    def invoke(self, context, event):
        try:
            if not context.screen.show_fullscreen:
                bpy.ops.screen.screen_full_area(use_hide_panels=True)
        except Exception:
            pass
        _chrome(context, False)
        sembunyi_tulang(context.scene)
        self._handle = bpy.types.SpaceView3D.draw_handler_add(
            _gambar_bar, (), "WINDOW", "POST_PIXEL")
        context.window_manager.modal_handler_add(self)
        context.area.tag_redraw()
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type == "ESC" and event.value == "PRESS":
            self._keluar(context)
            return {"FINISHED"}
        if event.type == "LEFTMOUSE" and event.value == "PRESS":
            region = context.region
            kode = tombol_di(event.mouse_region_x, event.mouse_region_y,
                             region.width, region.height)
            if kode:
                if kode == "LANJUTAN":
                    self._keluar(context)
                    return {"FINISHED"}
                if kode == "TAMBAH":
                    bpy.ops.wm.call_menu(name="LIVE_MT_tambah")
                elif kode in ("GESER", "PUTAR", "SKALA"):
                    bpy.ops.live.alat(nama=kode)
                elif kode == "WARNA":
                    bpy.ops.live.warna("INVOKE_DEFAULT")
                elif kode == "TULANG":
                    bpy.ops.live.tulang_toggle()
                context.area.tag_redraw()
                return {"RUNNING_MODAL"}
        return {"PASS_THROUGH"}



CLASSES = (LIVE_OT_tambah_bentuk, LIVE_MT_tambah, LIVE_OT_alat, LIVE_OT_warna,
           LIVE_OT_tulang_toggle, LIVE_OT_mode_lanjutan, LIVE_OT_mode_live,
           LIVE_OT_prisma_penuh, VIEW3D_PT_live_toolbar, VIEW3D_PT_live_properti)


def _header_live(self, context):
    row = self.layout.row()
    row.scale_x = 1.6
    row.scale_y = 1.6
    row.operator("live.prisma_penuh", text="LIVE", icon="FULLSCREEN_ENTER")


def _masuk_live_otomatis():
    """Langsung masuk Mode Prisma Penuh saat aplikasi dibuka."""
    try:
        win = bpy.context.window
        if win is None:
            return 0.5
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                region = next((r for r in area.regions if r.type == "WINDOW"), None)
                with bpy.context.temp_override(window=win, area=area, region=region):
                    bpy.ops.live.prisma_penuh("INVOKE_DEFAULT")
                return None
    except Exception:
        pass
    return None


def register():
    try:
        bpy.types.VIEW3D_HT_header.append(_header_live)
    except Exception:
        pass
    for cls in CLASSES:
        try:
            bpy.utils.register_class(cls)
        except Exception:
            pass  # sudah terdaftar (enable ulang)
    if live_load_post not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(live_load_post)
    if not bpy.app.background:
        try:
            bpy.app.timers.register(_masuk_live_otomatis, first_interval=1.0, persistent=True)
        except Exception:
            pass


def unregister():
    try:
        bpy.types.VIEW3D_HT_header.remove(_header_live)
    except Exception:
        pass
    if live_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(live_load_post)
    for cls in reversed(CLASSES):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()

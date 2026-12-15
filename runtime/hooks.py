# SPDX-License-Identifier: MIT
"""Presentation bindings for the USA revision 0 executable."""

from native_hook_codegen import wrap_bodies


def after_dol(output, profile, options):
    # GXSetProjection writes the first two XF coefficients at 800E546C
    # and 800E5474. Change only what reaches GX. The game uses the original
    # camera matrix for picking, in the same coordinates as the 2D cursor.
    body = 'static void dr_native_body_800E53F4(DrNativeCpu* cpu, u8* mem) {\n'
    paths = [p for p in output.glob('native_[0-9]*.c')
             if body in p.read_text(encoding='utf-8')]
    if len(paths) != 1:
        raise ValueError('Expected one GPAE01 GXSetProjection body')
    path = paths[0]
    before, function = path.read_text(encoding='utf-8').split(body)
    function, after = function.split('\n}\n', 1)
    # A new submission always derives its view from the current field, even
    # immediately after pause or a scene change. No saved matrix or mode.
    setup = """    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    const float channel_ratio = dr_native_ui_view_pixel_aspect(640, 480);
    const bool channel_video = cpu->lr == 0x80027AACu;
    const bool channel_sprite = cpu->lr == 0x800A1A60u;
    const float channel_scale = (channel_video || channel_sprite || channel_ratio <= 1.f)
        ? 1.f : 1.f / channel_ratio;
"""
    load = '    { u32 ea = r[4] + 0x000004%02Xu;'
    coefficient = 'dr_native_float32_bits(f[0].lane[0])'
    for offset in (0x24, 0x28):
        left, tail = function.split(load % offset)
        transfer, right = tail.split(load % (offset + 4))
        if transfer.count(coefficient) != 1 or 'r[5] + 0xFFFF8000u' not in transfer:
            raise ValueError('Changed GX projection register transfer')
        transfer = transfer.replace(coefficient, 'dr_native_float32_bits(f[0].lane[0] * channel_scale)')
        function = left + load % offset + transfer + load % (offset + 4) + right
    path.write_text(before + body + setup + function + '\n}\n' + after, encoding='utf-8', newline='\n')

    # The sprite list has its own 640 by 448 projection. Use the renderer's UI scope
    # so the clip rectangle moves with the graphics. The original playfield
    # stays centered for interactive elements, text and the pointing cursor.
    def centered_scope(aspect):
        return (f"""    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
    const u32 view = dr_native_ui_view_begin(cpu, ratio > 1.f ? ({aspect}) : 1.f, 0.f);""",
                "dr_native_ui_view_end(cpu, view);")

    wrap_bodies(output, {
        '0x800A1984': centered_scope('ratio'),
        # Keep a TV program proportional when shown directly. The draw into
        # the smaller TV texture (r6 = width) must retain all its source pixels.
        '0x80027A58': centered_scope('cpu->gpr[6] < 640u ? 1.f : ratio'),
        # The game sizes transition quads from the original camera bounds.
        # Undo the horizontal correction for this solid cover alone.
        '0x800AC3B4': centered_scope('1.f / ratio'),
    })

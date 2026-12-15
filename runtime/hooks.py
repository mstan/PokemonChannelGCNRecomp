# SPDX-License-Identifier: MIT
"""Display passes in the GPAE01 revision 0 executable."""

from native_hook_codegen import wrap_bodies


def edit_body(output, address, edit):
    header = f'static void dr_native_body_{address}(DrNativeCpu* cpu, u8* mem) {{\n'
    paths = [p for p in output.glob('native_[0-9]*.c')
             if header in p.read_text(encoding='utf-8')]
    if len(paths) != 1:
        raise ValueError('Expected one native body for ' + address)
    path = paths[0]
    before, function = path.read_text(encoding='utf-8').split(header)
    function, after = function.split('\n}\n', 1)
    path.write_text(before + header + edit(function) + '\n}\n' + after,
                    encoding='utf-8', newline='\n')


def projection(function):
    # The camera dispatcher saves its caller at SP+0x154 (800F24AC).
    # The projection argument points to SP+0x2c (800F2860).
    # Only its call from the final world pass at 800368DC is widescreen.
    # In particular the TV renders another 3D scene into a texture first.
    setup = """    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    float channel_scale = 1.f;
    if (cpu->lr == 0x800F2868u && cpu->gpr[4] == 0) {
        const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
        if (ratio > 1.f && dr_native_memory_read(cpu, mem, cpu->gpr[3]+0x128u, 4, true, cpu->work) == 0x800368E0u)
            channel_scale = 1.f / ratio;
    }
"""
    # Change the X coefficients sent to XF at 800E546C and 800E5474.
    # Leave the matrices used for picking and the GX shadow untouched.
    load = '    { u32 ea = r[4] + 0x000004%02Xu;'
    coefficient = 'dr_native_float32_bits(f[0].lane[0])'
    for offset in (0x24, 0x28):
        left, tail = function.split(load % offset)
        transfer, right = tail.split(load % (offset + 4))
        if transfer.count(coefficient) != 1 or 'r[5] + 0xFFFF8000u' not in transfer:
            raise ValueError('Changed GX projection register transfer')
        transfer = transfer.replace(coefficient, 'dr_native_float32_bits(f[0].lane[0] * channel_scale)')
        function = left + load % offset + transfer + load % (offset + 4) + right
    return setup + function


def display(function):
    # The two offscreen passes end at 80036738. The final pass draws
    # backgrounds, then the world, then the foreground including the pointer.
    # Keep native clipping on both overlay layers so parked sprites stay out
    # of view. The shared origin preserves the game's original hit targets.
    setup = """    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    u32 channel_view = UINT32_MAX;
"""
    begin = """
    {
        const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
        if (ratio > 1.f) channel_view = dr_native_ui_view_begin(cpu, ratio, 0.f);
    }"""
    end = """
    dr_native_ui_view_end(cpu, channel_view);
    channel_view = UINT32_MAX;"""
    for pc, action in (('8003674C', begin), ('800368D4', end),
                       ('80036978', begin), ('80036C64', end)):
        label = f'loc_{pc}: ;'
        if function.count(label) != 1:
            raise ValueError('Changed display pass at ' + pc)
        function = function.replace(label, label + action)
    return setup + function


def after_dol(output, profile, options):
    edit_body(output, '800E53F4', projection)
    edit_body(output, '800359C4', display)
    # The solid fade uses the whole display, including the margins.
    wrap_bodies(output, {
        # Model draws in the foreground and HUD lists. Resolve the immutable
        # descriptor through the live model, since instances change on load.
        '0x80075E18': ("""    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    u32 cover = UINT32_MAX;
    if (cpu->lr == 0x80036A58u || cpu->lr == 0x80036A78u || cpu->lr == 0x8002B124u) {
        const u32 model = dr_native_memory_read(cpu, mem, cpu->gpr[3]+0x5cu, 4, true, cpu->work);
        if (model) {
            const u32 desc = dr_native_memory_read(cpu, mem, model+8u, 4, true, cpu->work);
            switch (desc) {
            case 0x801C5E78u: /* cinematic bars */
            case 0x8016963Cu: /* black fade */
            case 0x801697C0u: /* white fade */
            case 0x80169884u: /* ball wipe */
            case 0x80169948u: /* iris wipe */
            case 0x801699ECu: /* line wipe */
                cover = dr_native_ui_view_begin(cpu, 1.f, 0.f);
                break;
            }
        }
    }""", "dr_native_ui_view_end(cpu, cover);"),
        '0x800AC3B4': ("""    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    const u32 cover = dr_native_ui_view_begin(cpu, 1.f, 0.f);""",
                       "dr_native_ui_view_end(cpu, cover);"),
    })

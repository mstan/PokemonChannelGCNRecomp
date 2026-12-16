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
    # Only the final room view uses this adjustment. The opening has
    # its own camera, handled in display() below.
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
    # The TV passes end at 80036738. The final pass draws
    # backgrounds, then the world, then the foreground including the pointer.
    # Keep native clipping on both overlay layers so parked sprites stay out
    # of view. The shared origin preserves the game's original hit targets.
    setup = """    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    u32 channel_view = UINT32_MAX;
    u32 opening_camera = 0, saved_aspect = 0, meadow = 0;
    /* Paired edge vertices along the stepped foreground of the opening
       meadow. Keep the center, windmill foundations and all actors intact. */
    static const u8 rim[] = {0,32, 17,121, 18,120, 20,119, 35,107, 36,16,
                             38,15, 47,133, 48,92, 50,91, 65,194, 66,193};
    u32 original_x[sizeof rim];
"""
    begin = """
    {
        const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
        if (ratio > 1.f) channel_view = dr_native_ui_view_begin(cpu, ratio, 0.f);
    }"""
    end = """
    dr_native_ui_view_end(cpu, channel_view);
    channel_view = UINT32_MAX;"""
    # Expand just the 3D pass of the full-screen opening. Restore the
    # centered overlay before drawing titles, captions and transitions.
    # Follow the same foreground objects as 800367D4 / 80036A78. Check
    # the prompt descriptor, not a transient model instance or animation time.
    # The normal TV model itself is shared between programs. r29 excludes
    # its texture pass. Both the GX setup and culling read CObj aspect at
    # +0x44 (800F39E0), so scope the camera change around both operations.
    world = """
    if (r[29] == 1u && dr_native_ui_view_pixel_aspect(640, 480) > 1.f) {
        const u32 camera = r[3];
        const u32 scene = dr_native_memory_read(cpu, mem, r[13]-0x5c78u, 4, true, work);
        if (scene && camera && dr_native_memory_read(cpu, mem, camera+0x50u, 1, true, work) == 1u) {
            for (u32 item = dr_native_memory_read(cpu, mem, scene+0x27cu, 4, true, work);
                 item; item = dr_native_memory_read(cpu, mem, item+0x34u, 4, true, work)) {
                const u32 model = dr_native_memory_read(cpu, mem, item+0x5cu, 4, true, work);
                if (model && dr_native_memory_read(cpu, mem, model+8u, 4, true, work) == 0x801785b4u) {
                    opening_camera = camera;
                    saved_aspect = dr_native_memory_read(cpu, mem, camera+0x44u, 4, true, work);
                    const float aspect = dr_native_float32(saved_aspect) * dr_native_ui_view_pixel_aspect(640, 480);
                    dr_native_memory_write(cpu, mem, camera+0x44u, 4, dr_native_float32_bits(aspect), true, work);
                    dr_native_ui_view_end(cpu, channel_view);
                    channel_view = UINT32_MAX;
                    break;
                }
            }
        }
    }"""
    # Read the live stage from the same scene tree used by 800A8608.
    # Walk JObj -> DObj -> PObj -> position array. Resource addresses
    # change on reload. Leave replacement meshes with other layouts alone.
    terrain = """
    if (opening_camera) {
        const u32 scene = dr_native_memory_read(cpu, mem, r[31]+0x278u, 4, true, work);
        const u32 tree = dr_native_memory_read(cpu, mem, scene+0x10u, 4, true, work);
        const u32 offset = dr_native_memory_read(cpu, mem, scene+0x14u, 4, true, work);
        u32 stack[32], count = 0;
        if (tree && offset == 0x3cu) stack[count++] = tree;
        while (count && count < 31) {
            const u32 item = stack[--count];
            const u32 model = dr_native_memory_read(cpu, mem, item+0x5cu, 4, true, work);
            if (model >= 0x80000000u && model < 0x81800000u &&
                dr_native_memory_read(cpu, mem, model+8u, 4, true, work) == 0x80177eb0u) {
                static const u8 path[] = {0x64, 0x10, 0x08, 0x18, 0x0c};
                u32 polygon = item;
                for (u32 i = 0; polygon && i < sizeof path; ++i)
                    polygon = dr_native_memory_read(cpu, mem, polygon+path[i], 4, true, work);
                if (!polygon || dr_native_memory_read(cpu, mem, polygon+0xcu, 4, true, work) != 0x800000aeu) break;
                const u32 attr = dr_native_memory_read(cpu, mem, polygon+8u, 4, true, work);
                if (!attr || dr_native_memory_read(cpu, mem, attr, 4, true, work) != 9u ||
                    dr_native_memory_read(cpu, mem, attr+0x10u, 4, true, work) != 12u) break;
                meadow = dr_native_memory_read(cpu, mem, attr+0x14u, 4, true, work);
                break;
            }
            const u32 left = dr_native_memory_read(cpu, mem, item+offset+4u, 4, true, work);
            const u32 right = dr_native_memory_read(cpu, mem, item+offset+8u, 4, true, work);
            if (left) stack[count++] = left;
            if (right) stack[count++] = right;
        }
        if (meadow) {
            const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
            for (u32 i = 0; i < sizeof rim; ++i) {
                const u32 pos = meadow+12u*rim[i];
                original_x[i] = dr_native_memory_read(cpu, mem, pos, 4, true, work);
                dr_native_memory_write(cpu, mem, pos, 4,
                    dr_native_float32_bits(dr_native_float32(original_x[i])*ratio), true, work);
            }
        }
    }"""
    restore = """
    if (meadow) {
        for (u32 i = 0; i < sizeof rim; ++i)
            dr_native_memory_write(cpu, mem, meadow+12u*rim[i], 4, original_x[i], true, work);
        meadow = 0;
    }
    if (opening_camera) {
        dr_native_memory_write(cpu, mem, opening_camera+0x44u, 4, saved_aspect, true, work);
        opening_camera = 0;
""" + begin + """
    }"""
    direct = '\n    if (r[29] == 1u)' + begin
    for pc, action in (('80035D78', direct), ('80035E74', end),
                       ('80035F24', direct), ('800361EC', world),
                       ('80036248', terrain), ('80036260', restore), ('80036404', end),
                       ('8003674C', begin), ('800368D4', end + '\n    if (r[26])' + begin),
                       ('80036978', end + begin), ('80036C64', end)):
        label = f'loc_{pc}: ;'
        if function.count(label) != 1:
            raise ValueError('Changed display pass at ' + pc)
        function = function.replace(label, label + action)
    return setup + function


def extend_view(function):
    # The game builds a normalized frustum from the camera aspect and FOV.
    # Only expand the room frustum here. The opening uses the camera aspect.
    label = 'loc_80016D3C: ;'
    if function.count(label) != 1:
        raise ValueError('Missing world frustum calculation')
    return function.replace(label, label + """
    {
        extern float dr_native_ui_view_pixel_aspect(u32, u32);
        const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
        if (ratio > 1.f && dr_native_memory_read(cpu, mem, r[1]+0x34u, 4, true, work) == 0x80036954u)
            f[1].lane[0] *= ratio;
    }""")


def pointer(function):
    # Add relative motion to the proposed coordinates after stick filtering,
    # before D-pad precision movement, scrolling, bounds and hit testing.
    label = 'loc_8001E844: ;'
    if function.count(label) != 1:
        raise ValueError('Missing cursor update')
    return function.replace(label, label + """
    {
        extern void channel_pointer_motion(DrNativeCpu*, double*, double*);
        channel_pointer_motion(cpu, &f[25].lane[0], &f[24].lane[0]);
    }""")


def after_dol(output, profile, options):
    edit_body(output, '80016CEC', extend_view)
    edit_body(output, '8001E6F0', pointer)
    edit_body(output, '800E53F4', projection)
    edit_body(output, '800359C4', display)
    # The solid fade uses the whole display, including the margins.
    wrap_bodies(output, {
        # Smeargle Paint has its own display loop. The drawing, cursor and
        # modal menus all use one fixed canvas and share its picking space.
        '0x80012170': ("""    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
    const u32 canvas = ratio > 1.f ? dr_native_ui_view_begin(cpu, ratio, 0.f) : UINT32_MAX;""",
                       "dr_native_ui_view_end(cpu, canvas);"),
        # Model draws in the foreground and HUD lists. Resolve the immutable
        # descriptor through the live model, since instances change on load.
        '0x80075E18': ("""    extern float dr_native_ui_view_pixel_aspect(u32, u32);
    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    u32 cover = UINT32_MAX;
    u32 channel_joint = 0, saved_x = 0, saved_y = 0, saved_z = 0;
    if (cpu->lr == 0x80036A58u || cpu->lr == 0x80036A78u || cpu->lr == 0x8002B124u) {
        const u32 model = dr_native_memory_read(cpu, mem, cpu->gpr[3]+0x5cu, 4, true, cpu->work);
        if (model) {
            const u32 desc = dr_native_memory_read(cpu, mem, model+8u, 4, true, cpu->work);
            switch (desc) {
            case 0x8017E3ECu: /* first joint is the solid white plate */
            case 0x801785B4u: { /* scrolling Press START */
                const float ratio = dr_native_ui_view_pixel_aspect(640, 480);
                const bool plate = desc == 0x8017E3ECu;
                if (plate ? cpu->gpr[6] != 4u : ratio <= 1.f) break;
                const u32 root = dr_native_memory_read(cpu, mem, cpu->gpr[3]+0x64u, 4, true, cpu->work);
                if (!root) break;
                channel_joint = dr_native_memory_read(cpu, mem, root+0x10u, 4, true, cpu->work);
                if (!channel_joint) break;
                cover = dr_native_ui_view_begin(cpu, 1.f, 0.f);
                saved_x = dr_native_memory_read(cpu, mem, channel_joint+0x2cu, 4, true, cpu->work);
                saved_y = dr_native_memory_read(cpu, mem, channel_joint+0x30u, 4, true, cpu->work);
                saved_z = dr_native_memory_read(cpu, mem, channel_joint+0x40u, 4, true, cpu->work);
                if (plate) {
                    /* Offset the background behind the coplanar fade. */
                    dr_native_memory_write(cpu,mem,channel_joint+0x40u,4,
                        dr_native_float32_bits(dr_native_float32(saved_z)-0.0078125f),true,cpu->work);
                    dr_native_memory_write(cpu,mem,channel_joint+0x30u,4,
                        dr_native_float32_bits(dr_native_float32(saved_y)*1.0078125f),true,cpu->work);
                }
                /* The prompt keeps its own animated translation and a full
                   scissor. Correct only its width, never the hit targets. */
                dr_native_memory_write(cpu,mem,channel_joint+0x2cu,4,
                    dr_native_float32_bits(dr_native_float32(saved_x)*(plate ? 1.0078125f : 1.f/ratio)),true,cpu->work);
                break;
            }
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
    }""", """if (channel_joint) {
        dr_native_memory_write(cpu,mem,channel_joint+0x2cu,4,saved_x,true,cpu->work);
        dr_native_memory_write(cpu,mem,channel_joint+0x30u,4,saved_y,true,cpu->work);
        dr_native_memory_write(cpu,mem,channel_joint+0x40u,4,saved_z,true,cpu->work);
    }
    dr_native_ui_view_end(cpu, cover);"""),
        '0x800AC3B4': ("""    extern u32 dr_native_ui_view_begin(DrNativeCpu*, float, float);
    extern void dr_native_ui_view_end(DrNativeCpu*, u32);
    const u32 cover = dr_native_ui_view_begin(cpu, 1.f, 0.f);""",
                       "dr_native_ui_view_end(cpu, cover);"),
    })

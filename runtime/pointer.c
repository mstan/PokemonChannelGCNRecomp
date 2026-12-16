// SPDX-License-Identifier: MIT
#include "backend/native_function_abi.h"
#include "gcnllr/native_gx.h"

extern bool gcn_native_keyboard_mouse(DrNativeCpu*, u32, u32, GcnllrKeyboardMouseInput*);

void channel_pointer_motion(DrNativeCpu* cpu, double* x, double* y) {
    GcnllrKeyboardMouseInput input;
    if (!gcn_native_keyboard_mouse(cpu, 0, GCNLLR_MOUSE_TAKE_AIM | GCNLLR_MOUSE_KEEP_CAPTURE, &input)) return;
    // The game uses Y up and one unit per half screen. At normal sensitivity
    // traverse the height in 720 mouse counts. Shift allows fine adjustments.
    const double scale = (input.lock_on ? 0.35 : 1.0) * (2.0 / (720.0 * 0.00130899694));
    *x = (float)(*x - input.yaw * scale);
    *y = (float)(*y + input.pitch * scale);
}

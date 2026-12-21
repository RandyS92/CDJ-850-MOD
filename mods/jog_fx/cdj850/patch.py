# SPDX-License-Identifier: GPL-2.0-or-later
"""jog_fx on the CDJ-850 MAIN 1.13: the CDJ-400's jog effects JET, WAH, BUBBLE, TRANS and ROLL.

Five pool-word redirects and the shared display hook; the code is C in
payload/jog_fx.c plus the shared payload/common/c850_ui.c (key filter chain,
FX/hot-cue mode exclusion, display flash). docs/cdj850-jog-fx-design.md.

* jog_fx_keys: pool 0x0C0ED038 (FUN_0C0DD492), read only by the mov.l at
  0x0C0ECEFC in panel_keys_to_internal_words: the shared key filter chain
  c850_ui_keys (beat_jump, hot_cues, ...). jog_fx's filter takes BEAT SELECT +
  VINYL (FX mode) and, in FX mode, the BEAT keys pressed with BEAT SELECT up.
* jog_fx_unpack: pool 0x0C0ED24C (FUN_0C0D60BC, the panel frame unpack), read
  only by the mov.l at 0x0C0ED1D6 in the playertask loop: jog_fx_unpack,
  which feeds the stock function an edited copy of the raw frame (the jog
  sets the depth, not scratch or bend) and writes the effect bits of
  0x0CE6C938 (SHI word 0). At run time it points the stock function's only
  read of the raw frame, pool 0x0C0D62EC (read at 0x0C0D610E), at the copy
  for the call and puts it back; the image keeps the stock word.
* jog_fx_send: pool 0x0C014EDC (dsp_build_runtime_shi_command 0x0C005D54),
  read only by the mov.l at 0x0C014E08, DjControlTask's runtime SHI send in deck
  playback: jog_fx_shi_send sets the TRANS gate bits, then calls the builder
  with the caller's r4..r7. The USB-audio send (pool 0x0C0159BC, mode 2)
  ignores the flags and stays stock.
* jog_fx_tick: pool 0x0C0EC838 (FUN_0C0EB388), the shared state tick c850_ui_tick
  (hot_cues, loop_roll, beat_jump, ...): ROLL's one-cycle BEAT 1 press that
  starts the stock loop and the RELOOP press that leaves it.
* jog_fx_roll: pool 0x0C07730C (isr_loop_out_reached 0x0C0158D4), the IRQ7
  feeder's forward loop-out test, the shared c850_loop_out_isr (loop_roll,
  quant_loops_blocks): jog_fx_out_hook comes first and owns the wrap while a
  ROLL plays, then lands on the shadow position at release.
* jog_fx_flash: c850_ui_flash_hook on the tail of display_stage_bpm (shared
  trampoline with bpm999 / bpm_decimals / hot_cues / beat_jump): JOG FX ON,
  the effect names, HOLD ON/OFF.
"""
from dsppatch import DspMod
from sigpatch import Anchor, Mod, PoolRedirect

PAYLOAD_COMMON = ('c850_ui', 'c850_loop_out', 'c850_ring')

# Tail of display_stage_bpm, as in mods/bpm999/cdj850/patch.py.
BPM_SITE = dict(
    sig=[0xD62E, 0x6260, 0x2228, 0x8902, 0xD62A, 0x6061, 0x8154],
    start=0,
    end=7,
)


def _redirect(what, sig, index, old, routine):
    return PoolRedirect(what=what, target='main', fw_versions=('1.13',),
                        anchor=Anchor(sig=sig, index=index, literal=True),
                        old=old, routine='payload:' + routine)


MODS = {
    # 0x0C0ECEF8: shared key filter chain c850_ui_keys (pool 0x0C0ED038).
    'jog_fx_keys': _redirect(
        'jog fx: BEAT SELECT + VINYL and the BEAT effect keys (shared key filter)',
        [0xD44E, 0x2AD1, 0xDE4E, 0x4E0B, 0x2401, 0xD94E], 2,
        0x0C0DD492, 'c850_ui_keys'),
    # 0x0C0ED1D6: mov.l @(0x0C0ED24C),r1; jsr/n @r1 (FUN_0C0D60BC).
    'jog_fx_unpack': _redirect(
        'jog fx: the jog sets the effect depth (panel frame unpack wrapper)',
        [0xD11D, 0x414B, 0xD71D, 0xDD1D, 0x6B70], 0,
        0x0C0D60BC, 'jog_fx_unpack'),
    # 0x0C014E00..: tst of 0x0C7F666D, then 0x0C014E08: mov.l @(0x0C014EDC),r3; jsr/n @r3
    # (DjControlTask; the mode-2 send at 0x0C01589A has the same three words after it).
    'jog_fx_send': _redirect(
        'jog fx: the TRANS gate on the runtime SHI send',
        [0xD635, 0x6260, 0x2228, 0x8B07, 0xD334, 0x434B, 0xE606], 4,
        0x0C005D54, 'jog_fx_shi_send'),
    # 0x0C0EC73A: the shared state tick (as hot_cues_tick / loop_roll_tick).
    'jog_fx_tick': _redirect(
        'jog fx: ROLL starts and leaves its stock loop (shared state tick)',
        [0x4F16, 0x4BF0, 0xD33E, 0x434B, 0xD63E, 0x6060], 2,
        0x0C0EB388, 'c850_ui_tick'),
    # 0x0C07715A: the IRQ7 loop-out test (as loop_roll / quant_loops_blocks).
    'jog_fx_roll': _redirect(
        'jog fx: ROLL owns the loop wrap and lands on the shadow (IRQ7 loop-out test)',
        [0x6471, 0xE600, 0xDD6B, 0x4D0B, 0x55F4, 0x6E0C], 2,
        0x0C0158D4, 'c850_loop_out_isr'),
    # 0x0C062FEE: bsr display_stage_navigation_leds; nop; mov.l @(0x0C063130),r3; jsr/n @r3
    # (display_pack_saved_cues); mov.l @(0x0C063134),r3; jmp @r3. In the boot-critical
    # closure: players/cdj850.GATED_BOOT_POOLS.
    'jog_fx_leds': _redirect(
        'jog fx: the BEAT LEDs show the effect and HOLD in FX mode (display_stage_status, gated)',
        [0xB005, 0x0009, 0xD34F, 0x434B, 0xD34F, 0x432B], 2,
        0x0C06664E, 'jog_fx_leds'),
    'jog_fx_flash': Mod(
        what='jog fx: JOG FX ON / OFF and the effect names on the dot matrix',
        target='main',
        fw_versions=('1.13',),
        args=[],
        literal=False,
        hook=True,
        after=('bpm_decimals',),
        routine='payload:c850_ui_flash_hook',
        **BPM_SITE,
    ),
    'jog_fx_svf': DspMod(
        what='jog fx: r6-free 2x-oversampled Xone:92 SVF (HPF/LPF, 10%-100% Q) at WAH P:0D4E -> P:0080',
        target='dsp',
        fw_versions=('1.13',),
        edits=(
            (0x0D4E, 0x62F400, 0x0C0080),
            (0x0895, 0x4E5813, 0x0D0D50),
            (0x0896, 0xB58F52, 0x000000),
            (0x0D50, 0x0BC460, 0x0A22D0),
            (0x0D51, 0x35D000, 0x000D58),
            (0x0D52, 0x3D021B, 0x200051),
            (0x0D53, 0x3A0200, 0x0D0D5B),
            (0x0D54, 0x4CA213, 0x21C600),
            (0x0D55, 0x2CFF00, 0x200071),
            (0x0D56, 0x200046, 0x0D0D5B),
            (0x0D57, 0x0C1D1E, 0x21C700),
            (0x0D58, 0x0C1C11, 0x4E5813),
            (0x0D59, 0x2F0010, 0xB58F52),
            (0x0D5A, 0x0A0C93, 0x00000C),
            (0x0D5B, 0x000D64, 0x44F400),
            (0x0D5C, 0x020AFE, 0x700000),
            (0x0D5D, 0x47F403, 0x200009),
            (0x0D5E, 0x7FFE00, 0x20002E),
            (0x0D5F, 0x0E2DAD, 0x20004C),
            (0x0D60, 0x0A224B, 0x0EFD6B),
            (0x0D61, 0x0A2249, 0x200003),
            (0x0D62, 0x0A2248, 0x0E9D67),
            (0x0D63, 0x0C0DAD, 0x20002A),
            (0x0D64, 0x21C400, 0x200048),
            (0x0D65, 0x200080, 0x200001),
            (0x0D66, 0x0A22CB, 0x00000C),
            (0x0D67, 0x000D7D, 0x20002A),
            (0x0D68, 0x21C713, 0x200048),
            (0x0D69, 0x0141C8, 0x20003E),
            (0x0D6A, 0x195CC5, 0x200001),
            (0x0D6B, 0x5EB100, 0x00000C),
        ),
        code=((0x0080, (
            0x0A0CB3, 0x0000E0, 0x64F400, 0x000430, 0x5EA200, 0x44F400, 0x000007, 0x200046,
            0x0C1D28, 0x200009, 0x0C1C89, 0x200014, 0x45F400, 0x780000, 0x200069, 0x20001C,
            0x21E500, 0x5EA200, 0x44F400, 0x0000F8, 0x200046, 0x0C1C06, 0x200009, 0x0C1C85,
            0x44F400, 0x000007, 0x20004C, 0x20003E, 0x21E700, 0x44F400, 0x000003, 0x200046,
            0x0C1D28, 0x2F4000, 0x200010, 0x0C1E6E, 0x21C400, 0x56BB00, 0x4EDC00, 0x200054,
            0x4FE400, 0x2000F6, 0x21C779, 0x2000CA, 0x21E751, 0x2000C2, 0x21C600, 0x56BB00,
            0x21E754, 0x2000F6, 0x21C700, 0x2000CA, 0x21E751, 0x2000C2, 0x5F5400, 0x5E5C00,
            0x4EDC00, 0x0A22EC, 0x0000BF, 0x57BB00, 0x20001C, 0x2000FE, 0x200001, 0x563B00,
            0x56BC00, 0x4EDC00, 0x200054, 0x4FE400, 0x2000F6, 0x21C779, 0x2000CA, 0x21E751,
            0x2000C2, 0x21C600, 0x56BC00, 0x21E754, 0x2000F6, 0x21C700, 0x2000CA, 0x21E751,
            0x2000C2, 0x5F5400, 0x5E6400, 0x0A22EC, 0x0000D9, 0x57BC00, 0x20001C, 0x2000FE,
            0x200001, 0x200009, 0x56BB00, 0x200032, 0x200011, 0x20003A, 0x21C619, 0x0C083B,
            0x0A0C13, 0x0A224B, 0x0A2249, 0x0A2248, 0x200013, 0x64F400, 0x000430, 0x5E5C00,
            0x5E5C00, 0x5E5C00, 0x5E6400, 0x56BC00, 0x200009, 0x56BB00, 0x0C00DB,
        )),),
    ),
}

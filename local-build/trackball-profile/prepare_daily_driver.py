#!/usr/bin/env python3
"""Stage the pinned PMW3610 driver with only the accepted motion corrections.

This deliberately excludes the temporary PMW/HCI/cadence diagnostics.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

PIN = 'f6e234367b22508b5c0a6bcc82437c64f320089b'
MOTION_Q = 1_048_576


def once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f'Pinned driver hook is not unique: {before[:90]!r}')
    return text.replace(before, after, 1)


def prepare(source: Path, output: Path, angle: int = 15):
    source, output = source.resolve(), output.resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError('The staged driver must be outside the source checkout')
    head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    status = subprocess.check_output(['git', '-C', str(source), 'status', '--porcelain'], text=True)
    if head != PIN or status:
        raise ValueError(f'Requires clean pinned PMW3610 driver {PIN}; got {head}, dirty={bool(status)}')

    marker = output / '.generated-by-prospector-daily-driver'
    if output.exists():
        if not marker.is_file():
            raise ValueError(f'Refusing to replace unmarked directory: {output}')
        shutil.rmtree(output)
    shutil.copytree(source, output, ignore=shutil.ignore_patterns('.git', '__pycache__'))
    marker.touch()

    driver = source / 'src/pmw3610.c'
    text = driver.read_text()
    # Preserve sub-degree motion between reports; no diagnostic hooks/logs.
    cosine = round(math.cos(math.radians(angle)) * MOTION_Q)
    sine = round(math.sin(math.radians(angle)) * MOTION_Q)
    text = once(text, 'static int64_t dy = 0;', '''static int64_t dy = 0;
static int64_t rotation_remainder_x = 0;
static int64_t rotation_remainder_y = 0;

#define MOTION_Q 1048576LL
static int16_t quantize_rotated(int64_t value, int64_t *remainder) {
    int64_t integer = value / MOTION_Q;
    *remainder = value - integer * MOTION_Q;
    if (integer > INT16_MAX) return INT16_MAX;
    if (integer < INT16_MIN) return INT16_MIN;
    return (int16_t)integer;
}

static void rotate_motion(int16_t x, int16_t y, int16_t *out_x, int16_t *out_y) {
    int64_t nx = (int64_t)x * ''' + str(cosine) + ''' - (int64_t)y * ''' + str(sine) + ''' + rotation_remainder_x;
    int64_t ny = (int64_t)x * ''' + str(sine) + ''' + (int64_t)y * ''' + str(cosine) + ''' + rotation_remainder_y;
    *out_x = quantize_rotated(nx, &rotation_remainder_x);
    *out_y = quantize_rotated(ny, &rotation_remainder_y);
}''')

    # The old 8/12ms experiment discarded accumulated motion after a sampling
    # gap. Keep all sampled movement until it is emitted in the next report.
    text = once(text, '    static int64_t last_smp_time = 0;\n', '')
    text = once(text, '''    // purge accumulated delta, if last sampled had not been reported on last report tick
    if (now - last_smp_time >= CONFIG_PMW3610_ALT_REPORT_INTERVAL_MIN) {
        dx = 0;
        dy = 0;
    }
    last_smp_time = now;
''', '')

    # Clear raw accumulators and rotate once, carrying fractional counts so
    # slow diagonal motion is not rounded away on every short report.
    text = once(text, '''        dx = 0;
        dy = 0;
        if (have_x) {''', '''        dx = 0;
        dy = 0;
        rotate_motion(rx, ry, &rx, &ry);
        have_x = rx != 0;
        have_y = ry != 0;
        if (have_x) {''')
    if 'pmw_profile_' in text or 'pipe_' in text or 'BTSTAT' in text:
        raise ValueError('Unexpected diagnostic instrumentation in staged driver')
    (output / 'src/pmw3610.c').write_text(text)
    manifest = {
        'driver_base_sha': PIN,
        'sensor_cpi': 800,
        'att_tx_count': 3,
        'report_interval_ms': 8,
        'rotation_degrees_clockwise': angle,
        'fractional_rotation_carry': True,
        'preserve_accumulated_motion_across_sampling_gaps': True,
        'diagnostic_instrumentation': False,
        'driver_sha256': hashlib.sha256(text.encode()).hexdigest(),
    }
    (output / 'daily-driver-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--angle', type=int, default=15)
    args = parser.parse_args()
    if not -180 <= args.angle <= 180:
        parser.error('--angle must be between -180 and 180 degrees')
    prepare(args.source, args.output, args.angle)


if __name__ == '__main__':
    main()

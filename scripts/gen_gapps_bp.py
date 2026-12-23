#!/usr/bin/env python3
"""Copy MindTheGapps (Android TV full) into the NewBeePi A7 TV gapps tree and generate Soong
modules (Android.bp) + gapps.mk.

Usage:
    gen_gapps_bp.py --src <extracted MindTheGapps zip root> --dst <.../rk3576_newbeepi_a7_tv/gapps>

How it works
------------
* Every file under <src>/system/ is copied to <dst>/<path relative to system/>:

      system/product/...     -> product/...
      system/system_ext/...  -> system_ext/...
      system/system/...      -> system/...
      system/addon.d/...     -> addon.d/...

  Existing files in <dst> that are not part of the zip (the source-built atv_overlay/ RRO and
  product/etc/default-permissions/default-newbeepi-permissions.xml) are left untouched.

* The stock product/overlay/ATVOverlay.apk is NOT installed: atv_overlay/ provides a
  source-built runtime_resource_overlay with the same package name and contents, because a
  prebuilt_etc module cannot install into <partition>/overlay.

* APKs become android_app_import modules:
      presigned: true        keep the Google signature
      preprocessed: true     required for targetSdk >= 30 so the v2 signature is not broken
      privileged: true       for */priv-app
      product_specific / system_ext_specific / (system)
      dex_preopt disabled    avoid pre-optimising 17 large prebuilt APKs
      optional_uses_libs     every <uses-library> in the manifest (except
                             android.ext.adservices, whose Soong module has restricted
                             visibility and is provided by the platform image anyway)

* Non-APK files (permissions / sysconfig XML, default-permissions, gapps.rc, addon.d) stay in
  PRODUCT_COPY_FILES, mapped to the matching partition.

Requires aapt2 (the AOSP build's out/host/linux-x86/bin/aapt2 is used when not in PATH).
"""
import argparse
import os
import re
import shutil
import subprocess

NON_APK_MAP = [
    ('product/', '$(TARGET_COPY_OUT_PRODUCT)/'),
    ('system_ext/', '$(TARGET_COPY_OUT_SYSTEM_EXT)/'),
    ('system/', '$(TARGET_COPY_OUT_SYSTEM)/'),
    ('addon.d/', '$(TARGET_COPY_OUT_SYSTEM)/addon.d/'),
]

PARTITIONS = [
    ('product/priv-app/', dict(privileged=True, product_specific=True)),
    ('product/app/', dict(product_specific=True)),
    ('system_ext/priv-app/', dict(privileged=True, system_ext_specific=True)),
    ('system_ext/app/', dict(system_ext_specific=True)),
    ('system/priv-app/', dict(privileged=True)),
    ('system/app/', dict()),
]

# Soong module has restricted visibility; the library is part of the platform image.
SKIP_OPTIONAL_LIBS = {'android.ext.adservices'}


def copy_from_zip(src, dst):
    system_root = os.path.join(src, 'system')
    copied = 0
    for root, _dirs, files in os.walk(system_root):
        for name in sorted(files):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, system_root).replace(os.sep, '/')
            if rel.startswith('product/overlay/') and name.endswith('.apk'):
                print('skip overlay apk (source-built RRO is used):', rel)
                continue
            target = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(full, target)
            copied += 1
    print('copied %d files from %s into %s' % (copied, src, dst))


def find_aapt2():
    aapt2 = shutil.which('aapt2')
    if aapt2:
        return aapt2
    for cand in ('out/host/linux-x86/bin/aapt2', 'out/host/linux-x86/bin/aapt'):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    return None


def uses_libs(aapt2, apk):
    if not aapt2:
        return []
    res = subprocess.run([aapt2, 'dump', 'xmltree', apk, '--file', 'AndroidManifest.xml'],
                         capture_output=True, text=True)
    libs = []
    lines = res.stdout.splitlines()
    for i, line in enumerate(lines):
        if 'E: uses-library' in line:
            for j in range(i + 1, min(i + 4, len(lines))):
                m = re.search(r'name\(0x[0-9a-f]+\)="([^"]+)"', lines[j])
                if m:
                    libs.append(m.group(1))
                    break
    return sorted(set(l for l in libs if l not in SKIP_OPTIONAL_LIBS))


def generate(dst):
    aapt2 = find_aapt2()
    if not aapt2:
        print('warning: aapt2 not found; optional_uses_libs will be empty')

    apks = []
    copy_files = []
    for root, _dirs, files in os.walk(dst):
        for name in sorted(files):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, dst).replace(os.sep, '/')
            if rel in ('Android.bp', 'gapps.mk') or rel.startswith('atv_overlay/'):
                continue
            if name.endswith('.apk'):
                apks.append((rel, full))
            else:
                for prefix, mapped in NON_APK_MAP:
                    if rel.startswith(prefix):
                        copy_files.append((rel, mapped + rel[len(prefix):]))
                        break
                else:
                    print('skip unmapped file:', rel)

    bp = [
        '// Generated by scripts/gen_gapps_bp.py from MindTheGapps-16.0.0-arm64-ATV-full.',
        'package {',
        '    default_applicable_licenses: ["Android-Apache-2.0"],',
        '}',
        '',
    ]
    packages = []

    for rel, full in sorted(apks):
        props = None
        for prefix, p in PARTITIONS:
            if rel.startswith(prefix):
                props = p
                break
        if props is None:
            print('skip unmapped apk:', rel)
            continue

        mod = 'Gapps' + os.path.splitext(os.path.basename(rel))[0]
        libs = uses_libs(aapt2, full)

        bp += [
            'android_app_import {',
            '    name: "%s",' % mod,
            '    apk: "%s",' % rel,
            '    presigned: true,',
            '    preprocessed: true,',
        ]
        if props.get('privileged'):
            bp.append('    privileged: true,')
        if props.get('product_specific'):
            bp.append('    product_specific: true,')
        if props.get('system_ext_specific'):
            bp.append('    system_ext_specific: true,')
        bp += [
            '    dex_preopt: {',
            '        enabled: false,',
            '    },',
        ]
        if libs:
            bp.append('    optional_uses_libs: [')
            for lib in libs:
                bp.append('        "%s",' % lib)
            bp.append('    ],')
        bp += ['}', '']
        packages.append(mod)
        print('module %-42s %s' % (mod, ','.join(libs)))

    with open(os.path.join(dst, 'Android.bp'), 'w') as fh:
        fh.write('\n'.join(bp))

    mk = [
        '# Generated by scripts/gen_gapps_bp.py from MindTheGapps-16.0.0-arm64-ATV-full.',
        '# APKs are Soong android_app_import modules (Android.bp); the remaining files are',
        '# copied verbatim to the same locations the flashable zip uses.',
        'GAPS_PATH := device/rockchip/rk3576/rk3576_newbeepi_a7_tv/gapps',
        '',
        'PRODUCT_PACKAGES += \\',
    ]
    for i, mod in enumerate(packages):
        mk.append('    %s%s' % (mod, ' \\' if i < len(packages) - 1 else ''))
    mk += ['', 'PRODUCT_COPY_FILES += \\']
    for i, (src, out) in enumerate(sorted(copy_files)):
        mk.append('    $(GAPS_PATH)/%s:%s%s' % (src, out, ' \\' if i < len(copy_files) - 1 else ''))

    with open(os.path.join(dst, 'gapps.mk'), 'w') as fh:
        fh.write('\n'.join(mk) + '\n')

    print('generated Android.bp (%d modules) and gapps.mk (%d copy files)'
          % (len(packages), len(copy_files)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, help='extracted MindTheGapps zip root')
    ap.add_argument('--dst', required=True, help='.../rk3576_newbeepi_a7_tv/gapps directory')
    args = ap.parse_args()
    copy_from_zip(args.src, args.dst)
    generate(args.dst)


if __name__ == '__main__':
    main()

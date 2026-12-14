"""Remove machine-local paths from the self-contained scene before distributing it."""
import sys
from pathlib import Path

import bpy

def validate():
    assert not bpy.data.libraries
    assert len(bpy.data.scenes) == 19
    assert all(sc.get('作者') == '浮生' and 'by 浮生.' in sc.get('资源许可', '') for sc in bpy.data.scenes)
    assert len([i for i in bpy.data.images if i.packed_file]) == 13
    unexpected = [p for p in bpy.utils.blend_paths(absolute=False) if p and not p.startswith('//')]
    assert not unexpected, f'{len(unexpected)} nonportable paths remain'
    for image in bpy.data.images:
        if image.source == 'FILE':
            assert image.packed_file
            assert all(f.filepath.startswith('//') for f in image.packed_files)
    for item in bpy.data.all_ids:
        ref = item.library_weak_reference
        if ref:
            assert not ref.filepath or ref.filepath.startswith('//')
    for params in browser_settings():
        assert params.directory in (b'//', b'', b'./')
    print('Verified packed textures and portable paths')


def browser_settings():
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    yield space.params


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    if args and args[0] != 'check':
        for image in bpy.data.images:
            if image.source == 'FILE':
                assert image.packed_file
                name = '//' + 'textures/' + Path(image.filepath).name
                image.filepath_raw = name
                for f in image.packed_files:
                    f.filepath = name
        for item in bpy.data.all_ids:
            if item.library_weak_reference:
                item.library_weak_reference.filepath = '//exterior.blend'
        for sc in bpy.data.scenes:
            sc['项目'] = '巨魔颅骨巷 · Trollskull Alley'
            sc['作者'] = '浮生'
            sc['资源许可'] = 'CC BY-NC 4.0 — original artwork by 浮生. Third-party IP excluded.'
            sc['项目来源'] = 'https://github.com/samleisaac/trollskull-alley'
            sc['同人声明'] = 'Unofficial fan content. Not approved or endorsed by Wizards of the Coast. © Wizards of the Coast LLC.'
            sc.render.filepath = '//renders/' + sc.name + '.png'
            sc.render.use_stamp = False
            sc.render.use_stamp_filename = False
        for params in browser_settings():
            # Reset the saved Shading workspace's machine-specific file browser.
            params.directory = b'/' * 512
            params.directory = b'//'
        validate()
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()), relative_remap=False, compress=True)
    validate()

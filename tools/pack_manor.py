"""将既有庄园玩家网页打成适用于 iframe.srcdoc 的自包含 HTML。

html() 仅读取原网页并返回字符串；不联网、不生成文件，不改分层交互。
二进制仍交给原 renderer.unpack 解码，只将原 fetch/Image 入口换为 data URI。
"""
from base64 import b64encode
from pathlib import Path
from urllib.parse import unquote, urlsplit
import html as html_module
import json
import re


SOURCE = Path(__file__).resolve().parent.parent / 'manor'
MIME = {
    '.svg': 'image/svg+xml', '.webp': 'image/webp',
    '.bin': 'application/octet-stream', '.css': 'text/css',
    '.js': 'text/javascript', '.html': 'text/html',
}


def html():
    """返回完整离线 HTML；可直接赋给 iframe.srcdoc，不创建外部资源。"""
    root = SOURCE.resolve(strict=True)
    resources = {}

    def local(name):
        name = html_module.unescape(name)
        url = urlsplit(name)
        if url.scheme or url.netloc:
            raise ValueError('庄园网页包含非本地资源：' + name)
        path = (root / unquote(url.path)).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError('庄园资源越出玩家网页目录：' + name)
        return path

    def uri(name):
        path = local(name)
        key = path.relative_to(root).as_posix()
        if key not in resources:
            if path.suffix.lower() not in MIME:
                raise ValueError('未支持的庄园资源类型：' + key)
            data = b64encode(path.read_bytes()).decode('ascii')
            resources[key] = 'data:' + MIME[path.suffix.lower()] + ';base64,' + data
        return resources[key]

    def text(name):
        return local(name).read_text(encoding='utf-8-sig')

    document = text('index.html')
    css = text('manor.css')
    renderer = text('renderer.js')
    app = text('manor.js')

    # 对现有两模块做最小加载适配；交互函数、着色器和模型解码均原样保留。
    # 断言命中数量，源加载结构改变时明确报错，避免交付一个悄悄漏资源的包。
    def replace_once(source, old, new, label):
        if source.count(old) != 1:
            raise ValueError('庄园网页加载结构已改变：' + label)
        return source.replace(old, new, 1)

    app, imports = re.subn(
        r"^import\s*\{\s*createRenderer\s*\}\s*from\s*['\"]\./renderer\.js(?:\?[^'\"]*)?['\"];?\s*",
        '', app, count=1, flags=re.MULTILINE)
    if imports != 1:
        raise ValueError('未找到庄园 renderer 模块入口')
    renderer = replace_once(renderer, 'export function createRenderer(',
                            'function createRenderer(', 'renderer 导出')
    renderer = replace_once(renderer, "img.src=key+'.webp';",
                            "img.src=__manorAsset(key+'.webp');", '楼层纹理')
    renderer = replace_once(renderer, "fetch(key+'.bin?v=3',",
                            "fetch(__manorAsset(key+'.bin'),", '二进制读取')
    app = replace_once(app,
                       "still.src=mode==='one'?level.toLowerCase()+'.webp':'all.webp';",
                       "still.src=__manorAsset(mode==='one'?level.toLowerCase()+'.webp':'all.webp');",
                       '无 WebGL 静态图回退')
    if re.search(r'^\s*(?:import\b|export\b)', renderer + '\n' + app, re.MULTILINE):
        raise ValueError('庄园网页出现尚未打包的模块依赖')

    dynamic = {}
    for key in ('b1', '1f', '2f', '3f', '4f'):
        for suffix in ('.webp', '.bin'):
            dynamic[key + suffix] = uri(key + suffix)
    dynamic['shell.bin'] = uri('shell.bin')
    dynamic['all.webp'] = uri('all.webp')

    def css_url(match):
        reference = match.group(2).strip()
        if not reference or reference.startswith(('data:', '#')):
            return match.group(0)
        return 'url("' + uri(reference) + '")'

    css = re.sub(r'url\(\s*([\'"]?)(.*?)\1\s*\)', css_url, css, flags=re.IGNORECASE)
    if re.search(r'@import\b', css, re.IGNORECASE):
        raise ValueError('庄园样式包含尚未内联的 @import')

    # srcdoc 不需要预加载已在内存中的 data URI，去掉以免重复嵌入大贴图。
    document = re.sub(r'<link\b(?=[^>]*\brel=[\'"]preload[\'"])[^>]*>',
                      '', document, flags=re.IGNORECASE)
    document, styles = re.subn(
        r'<link\b(?=[^>]*\brel=[\'"]stylesheet[\'"])[^>]*>',
        lambda _: '<style>\n' + css + '\n</style>', document, flags=re.IGNORECASE)
    if styles != 1:
        raise ValueError('庄园网页样式入口数量改变')

    def attribute(match):
        name, quote, value = match.group(1), match.group(2), match.group(3)
        # 原 JS 入口会由下一步替换，不把它嵌成第二份脚本 data URI。
        if value.split('?', 1)[0] == 'manor.js':
            return match.group(0)
        if not value or value.startswith(('#', 'data:', 'about:')):
            return match.group(0)
        return name + '=' + quote + uri(value) + quote

    # 此时文档尚无内联 JS；只匹配真实 HTML 引用，保留 SVG 内部 #symbol。
    document = re.sub(r'\b(src|href)=([\'"])(.*?)\2', attribute, document,
                      flags=re.IGNORECASE)
    document = re.sub(
        r'(<meta\b[^>]*\bproperty=[\'"]og:image[\'"][^>]*\bcontent=)([\'"])(.*?)\2',
        lambda m: m.group(1) + m.group(2) + uri(m.group(3)) + m.group(2),
        document, flags=re.IGNORECASE)

    # IIFE 封装原 renderer 的模块私有符号，避免与 manor.js 顶层名称碰撞。
    # type=module 保留原 defer 执行时序；整个包已不再有 import 或外部 fetch。
    payload = json.dumps(dynamic, ensure_ascii=False, separators=(',', ':'))
    bundle = (
        'const __manorFiles=' + payload + ';\n'
        'const __manorAsset=name=>{const key=String(name).split(/[?#]/,1)[0].replace(/^\\.\\//,\'\');'
        'if(!Object.hasOwn(__manorFiles,key))throw Error(\'未打包的庄园资源：\'+key);'
        'return __manorFiles[key]};\n'
        'const createRenderer=(()=>{\n' + renderer + '\nreturn createRenderer;})();\n' + app
    )
    bundle = re.sub(r'</script', r'<\/script', bundle, flags=re.IGNORECASE)
    document, scripts = re.subn(
        r'<script\b[^>]*\bsrc=[\'"]manor\.js(?:\?[^\'\"]*)?[\'"][^>]*>\s*</script>',
        lambda _: '<script type="module">\n' + bundle + '\n</script>',
        document, flags=re.IGNORECASE)
    if scripts != 1:
        raise ValueError('庄园网页脚本入口数量改变')
    return document

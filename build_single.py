"""把 math-map/ 目录里的页面构建成根目录下的单文件版本。

数学地图依赖四个外部脚本（i18n / defs_en / hist_en / mm_strings）。
单文件版把它们内联进去，并把导航链接改指到 math-map/ 子目录，
否则放在根目录时点 Home 会报“文件不存在”。
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE                    # 页面所在的 math-map/
OUT_ROOT = os.path.dirname(HERE)  # 单文件输出到上一级

INLINE = ['i18n.js', 'defs_en.js', 'hist_en.js', 'mm_strings.js', 'layers_en.js', 'results_data.js', 'search_data.js', 'kp_data.js', 'mathml.js']
PAGES = ['index.html', 'variations.html', 'fitting-lab.html', 'diagnose.html', 'math-map.html']
# v1.39/v1.40: the STIX fonts are embedded as base64 data URIs so the single-file
# edition has no external dependencies and still typesets identical math.
FONTS = {
    'font-face': 'assets/fonts/stix-two-math.woff2',
    'font-face-text': 'assets/fonts/stix-two-text-regular.woff2',
    'font-face-italic': 'assets/fonts/stix-two-text-italic.woff2',
}


def build(version):
    src = ig = io.open(os.path.join(ROOT, 'math-map.html'), encoding='utf-8').read()
    body = src
    for name in PAGES:
        body = body.replace('href="%s"' % name, 'href="math-map/%s"' % name)
    for name in INLINE:
        p = os.path.join(ROOT, name)
        if not os.path.exists(p):
            print('  ! 缺少', name)
            continue
        code = io.open(p, encoding='utf-8').read()
        tag = '<script src="%s"></script>' % name
        if tag not in body:
            print('  ! 找不到引用', name)
            continue
        body = body.replace(tag, '<script>/* %s (inlined) */\n%s\n</script>' % (name, code), 1)
    import base64
    for tag, rel in FONTS.items():
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            print('  ! 缺少字体', rel)
            continue
        data = base64.b64encode(open(path, 'rb').read()).decode('ascii')
        marker = '/*__%s__*/' % tag
        if marker not in body:
            print('  ! 找不到字体占位', tag)
            continue
        url = 'url(data:font/woff2;base64,%s) format("woff2")' % data
        body = body.replace(marker, url, 1)
    out = os.path.join(OUT_ROOT, '数学地图_v%s.html' % version)
    io.open(out, 'w', encoding='utf-8', newline='').write(body)
    print('  %s  %.0f KB' % (os.path.basename(out), os.path.getsize(out) / 1024))
    return out


if __name__ == '__main__':
    v = sys.argv[1] if len(sys.argv) > 1 else '1.9'
    print('构建 v%s' % v)
    build(v)

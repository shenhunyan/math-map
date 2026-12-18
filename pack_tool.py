# -*- coding: utf-8 -*-
"""把 MathMap 里的一个子工具打包成一个可独立分发的 zip。

    python pack_tool.py variations 1.15
    python pack_tool.py fitting-lab 1.15
    python pack_tool.py all 1.15

每个工具 = 页面 + 依赖脚本（i18n.js / mm_strings.js）+ 该工具的校验脚本
（有的话，如 verify_closure.js）+ 独立版 README 卡片。
产物写到仓库上一级的 <tool>_v<ver>.zip，顶层就是文件，解压即用。

为什么不是「真拆成独立仓库」：
    两页只依赖 i18n.js + mm_strings.js（894 KB 的翻译字典），不依赖
    math-map.html / defs_en.js / hist_en.js。源文件继续留在 math-map 仓库里
    一处改一处发；这个脚本负责按工具切出干净、可独立打开的最小包。
    将来真要拆成独立仓库，每个 zip 的内容就是新仓库的初始 commit。
"""
import io, json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, 'tools_cfg.json')
OUT_DIR = os.path.dirname(HERE)

CARD = """# {title} · {ver}

单文件离线工具，零依赖。解压后直接打开 `{page}`。

| 文件 | 作用 |
|---|---|
| `{page}` | 工具本体（`{title}`） |
| `i18n.js` | 双语切换（中文 / English），必需 |
| `mm_strings.js` | 英文译文字典，必需 |
{extra_rows}

来源：https://github.com/shenhunyan/math-map （MathMap 项目的一部分）
许可：代码 AGPL-3.0-or-later · 内容 CC BY-SA 4.0
"""


def load_cfg():
    return json.load(io.open(CFG, encoding='utf-8'))


def pack_one(name, ver):
    cfg = load_cfg()['tools'][name]
    files = [cfg['page']] + list(cfg['deps'])
    if cfg.get('verify'):
        files.append(cfg['verify'])
    zpath = os.path.join(OUT_DIR, '%s_v%s.zip' % (name, ver))
    extra = ''
    if cfg.get('verify'):
        extra += '\n| `%s` | 数据校验：`node %s`（退出码 0 = 通过） |' % (cfg['verify'], cfg['verify'])
    card = CARD.format(title=cfg['title'], ver=ver, page=cfg['page'], extra_rows=extra)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, 6) as z:
        for f in files:
            p = os.path.join(HERE, f)
            if not os.path.exists(p):
                raise SystemExit('缺少文件：' + f)
            z.write(p, f)
        z.writestr('README.md', card)
    print('  %-12s → %s  (%.1f MB, %d 文件)' % (
        name, os.path.basename(zpath), os.path.getsize(zpath) / 1048576, len(files) + 1))
    return zpath


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    name = args[0]
    ver = args[1] if len(args) > 1 else '1.15'
    tools = load_cfg()['tools']
    names = list(tools) if name == 'all' else [name]
    for n in names:
        if n not in tools:
            raise SystemExit('未知工具：%s（可选：%s / all）' % (n, ' / '.join(tools)))
        pack_one(n, ver)


if __name__ == '__main__':
    main()

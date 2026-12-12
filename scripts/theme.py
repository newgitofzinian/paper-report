"""Resolve a paper-report theme and optionally create a new editable presentation."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1] / 'assets' / 'themes'
config = json.loads((root / 'themes.json').read_text(encoding='utf-8'))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('theme', nargs='?', choices=list(config['templates']), default=config['default'])
parser.add_argument('--output', type=Path, help='新建 .pptx 工作副本，保留模板示例')
args = parser.parse_args()
source = (root / config['templates'][args.theme]).resolve()
if root not in source.parents or source.suffix.lower() not in ('.potx', '.pptx'):
    parser.error('主题路径需要指向主题目录内的 .potx 或 .pptx')
with ZipFile(source) as original:
    types = original.read('[Content_Types].xml')
    if b'presentationml.template.main+xml' not in types and b'presentationml.presentation.main+xml' not in types:
        parser.error('无法识别 PowerPoint 类型')
    if args.output:
        if args.output.suffix.lower() != '.pptx' or args.output.exists():
            parser.error('请指定未占用的 .pptx 路径')
        with ZipFile(args.output, 'x', ZIP_DEFLATED) as out:
            for path in original.namelist():
                data = original.read(path)
                if path == '[Content_Types].xml':
                    data = data.replace(b'presentationml.template.main+xml', b'presentationml.presentation.main+xml')
                out.writestr(path, data)
print((args.output or source).resolve())

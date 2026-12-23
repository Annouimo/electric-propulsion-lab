"""比较原始试算与整理后的代码；默认使用公开示例，也可传入私有配置。"""
import json
from pathlib import Path
import sys

import numpy as np

from first_run import run as original_run

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from target_pic import run


def main():
    paths = [Path(arg) for arg in sys.argv[1:]] or [ROOT / 'example.json']
    for path in paths:
        config = json.loads(path.read_text())
        old_stats, old_arrays = original_run(config)
        stats, arrays = run(config)
        assert stats == old_stats, '统计结果不同'
        assert arrays.keys() == old_arrays.keys(), '数组字段不同'
        for name in arrays:
            np.testing.assert_array_equal(arrays[name], old_arrays[name], err_msg=name)
        print(f'{path.name}: {len(stats)} 个统计字段、{len(arrays)} 个诊断数组完全一致')


if __name__ == '__main__':
    main()

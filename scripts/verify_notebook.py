"""Execute notebook cells with standard Python and save captured outputs.

This checks the code without requiring a Jupyter installation. It does not
claim to test Jupyter's UI or kernel lifecycle.
"""
import ast
import contextlib
import io
import json
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
path=ROOT/'notebooks'/'NEREIS_RO.ipynb'
notebook=json.loads(path.read_text(encoding='utf-8'))
scope={}; count=0
for cell in notebook['cells']:
    if cell['cell_type']!='code': continue
    count+=1; stream=io.StringIO(); outputs=[]
    tree=ast.parse(''.join(cell['source']))
    final=tree.body.pop() if tree.body and isinstance(tree.body[-1],ast.Expr) else None
    with contextlib.redirect_stdout(stream):
        exec(compile(tree,'notebook-cell','exec'),scope)
        value=eval(compile(ast.Expression(final.value),'notebook-cell','eval'),scope) if final else None
    if stream.getvalue(): outputs.append(dict(output_type='stream',name='stdout',text=stream.getvalue().splitlines(keepends=True)))
    if value is not None: outputs.append(dict(output_type='execute_result',execution_count=count,metadata={},data={'text/plain':[repr(value)]}))
    cell.update(execution_count=count,outputs=outputs)
path.write_text(json.dumps(notebook,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{count} notebook code cells executed successfully; outputs saved.')

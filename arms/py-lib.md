# Your tools: Python 3.12 and biop-ai

- `./python` runs Python. `./run` already uses it.
- For tests: `./python -m pytest`. `hypothesis`, which makes up test input, is installed too.
- The program may use the standard library and **biop-ai**, a fork of Biopython. Use biop-ai wherever it helps. It is
  imported as `Bio`: sequence files, alignment, translation, melting temperatures and more.
- Documentation: `./python -m pydoc NAME`, such as `./python -m pydoc Bio.SeqIO`. You may read its source in
  `{TOOLS}/py-lib/lib/python3.12/site-packages/Bio`.

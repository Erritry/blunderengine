A chess engine that is fundamentally incapable of delivering checkmate

Compile with:
pyinstaller --onefile --console --hidden-import chess --name blunder_uci blunder_uci.py or use precompiled one

Will work on every chess GUI (UCI compatible)

For now its slow, because of way it works (counting every possible move and picking worst one)

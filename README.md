A chess engine that is fundamentally incapable of delivering checkmate

You can build engine or use precompiled one

How to build:
  
  1. Install dependencies:
    Python 3.11+
    pip install chess pyinstaller
  2. Build with:
    pyinstaller --onefile --console --hidden-import chess --name blunder_uci blunder_uci.py

Will work on every chess GUI (UCI compatible)

For now its slow, because of way it works (counting every possible move and picking worst one)

Example, where BlunderEngine plays against itself:
'1. a3 a5 2. b4 c5 3. d4 Nh6 4. g4 e5 5. Bf4 Qg5 6. h4 Qf5 7. Qd3 Ra6 8. Bg5 Qf3
9. Bd8 Nf5 10. Qe4 Rb6 11. Bh3 Ne3 12. Ra2 f6 13. Ra1 g5 14. Ra2 d5 15. Ra1 Nd1
16. Kf1 Nc3 17. Ra2 Kd7 18. bxc5 Rb2 19. a4 b5 20. axb5 Na6 21. Ra4 Ra2 22. Ra3
Bd6 23. Ra4 Ra1 24. Ra2 a4 25. Ra3 Ra2 26. Rb3 Ra3 27. Rb4 Rb3 28. Rxa4 Nb4 29.
Ra2 Na6 30. Ra3 Nc7 31. Ra2 Ba6 32. Ra3 Na2 33. Rxa6 Nc3 34. Ra2 Ra3 35. Ra1 Ra2
36. Be7 Rd8 37. e3 Na6 38. Ke1 Ra3 39. Ne2 Ra2 40. Na3 Nb1 *'

<img width="385" height="385" alt="изображение" src="https://github.com/user-attachments/assets/35892420-c96b-46f6-a1e8-10d40fdc34dc" />

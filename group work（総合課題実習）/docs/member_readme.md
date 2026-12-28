# モールス信号ジュークボックス走行体：メンバー用

ボタンで選んだモールス信号に合わせて、走行体が光りながら走るプログラムを、みんなで分けて作る。最後に、1 人 1 つ、自分のステージも作る（仮実装が入っているので、自分のものに書きかえる）。

## 読むもの

- [WBS](docs/05_wbs.md)：日程と担当。4 章から、自分の担当ページを開ける

**表：担当割り当て表**

| 担当 | 書くファイル | 担当ページ | 印刷用 |
|---|---|---|---|
| A 光と車輪 | `output.c` | [開く](docs/roles/a_output.md) | [PDF](docs/print/a_output.pdf) |
| B ボタン | `button.c` | [開く](docs/roles/b_button.md) | [PDF](docs/print/b_button.pdf) |
| C モールス信号 | `song.c` | [開く](docs/roles/c_song.md) | [PDF](docs/print/c_song.pdf) |
| D 再生 | `player.c` | [開く](docs/roles/d_player.md) | [PDF](docs/print/d_player.pdf) |
| E 進行 | `app.c` | [開く](docs/roles/e_app.md) | [PDF](docs/print/e_app.pdf) |
| F ランプ | `lamp.c` | [開く](docs/roles/f_lamp.md) | [PDF](docs/print/f_lamp.pdf) |
| G 回路・配線 | − | [開く](docs/roles/g_circuit.md) | [PDF](docs/print/g_circuit.pdf) |
| H ステージ（全員） | `member1.c`〜`member6.c` | [開く](docs/roles/h_stage.md) | [PDF](docs/print/h_stage.pdf) |

## 約束

- 書くのは `exercise/` の自分のファイルだけ。自分の関数の `{` と `}` の間の、「手順」のコメントのすぐ下に書く。
- 関数の上のコメント（`/* [B4] …` など）は消さない。採点プログラムが番号を探すのに使う。
- `pin.c`・`main.c`・`stage.c`・`include/`・`test/` は完成済み。変更しない。
- 変数の型は `short`。`int` は使わない（PC とマイコンで大きさが変わるため）。
- 関数の名前と `( )` の中は変えない。

## 採点する

1. `vs2022/exercise.sln` を Visual Studio 2022 で開く。
2. Ctrl ＋ F5 で実行する。
3. 番号を入力する（例：`D8`、D 担当の全部なら `D`、1 人目のステージなら `H1`）。

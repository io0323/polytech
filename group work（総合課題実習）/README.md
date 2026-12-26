# モールス信号ジュークボックス走行体

H8/36064 の走行体が、ボタンで選んだモールス信号に合わせて、LED を光らせながら走る。

| ボタン | 動作 |
|---|---|
| SW0 | `SOS`（`... --- ...`） |
| SW1 | `OK`（`--- -.-`） |
| SW2 | `SOS` ＋ `OK` |
| SW3 | 停止 |

ブレッドボードの LED は、押したボタン・選んだ曲・短点と長点に合わせて光る。

![配線図](docs/images/wiring.svg)

## 文書

1. [要件定義書](docs/01_requirements.md)
2. [基本設計書](docs/02_basic_design.md)
3. [関数の割り振り表](docs/03_function_assignment.md)：誰がどれを作るか
4. [関数カード](docs/04_function_cards.md)：何のために、何を書くか
5. [回路設計書](docs/05_circuit_design.md)：何 V・何 A だから何 kΩ か

## フォルダ

| フォルダ | 内容 |
|---|---|
| `exercise/` | **練習用**。中身は日本語の手順だけ。担当者はここに書く |
| `src/` | 完成版（答え）。採点と結合に使う |
| `include/` | 定数・型・関数の一覧。全員で共有し、勝手に変えない |
| `test/`・`tools/` | PC での採点 |

## PC で採点する

```sh
make one ID=B4   # 1 つの関数だけ
make ex ID=B     # 練習用の B 担当だけ
make ex          # 練習用の全部（Z1〜Z9 は、つないだ全体の動き）
make             # 完成版の確認
```

`make one` は、ほかの関数に完成版を使うので、自分の分だけで合否が分かる。`make ex` は、書き終わっていない関数があると、それを使う関数も NG になる。

`make` がない PC では、次の 1 行で練習用の全部を採点できる。

```sh
gcc -std=c90 -DPC_TEST -Iinclude -o test_ex test/test.c src/pin.c exercise/output.c exercise/button.c exercise/song.c exercise/player.c exercise/app.c exercise/lamp.c
./test_ex
```

## 実機に書き込む

1. PC のテストがすべて OK であることを確かめる。
2. 全員の答えを `src/` に入れ、`make hew` を実行する。`hew/` フォルダに、文字コードを Shift_JIS にしたファイルができる（UTF-8 のままでは、HEW で日本語のコメントが文字化けすることがある）。
3. HEW で新しいプロジェクトを作る。種類は **Application**（C 言語用。起動処理も作られる）、CPU は 300H の 36064。
4. 自動で作られた `main` のファイルをプロジェクトから外し、`hew/` の `.c` ファイル 8 個を追加する。
5. ビルドし、**車輪を浮かせて**から書き込む。
6. `WAIT_LOOP` と `FORWARD_…` を実機に合わせて直す（基本設計書 5 章・8 章）。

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
4. [詳細設計書](docs/04_detailed_design.md)：関数ごとの入力・出力・手順、状態の動き
5. [回路設計書](docs/05_circuit_design.md)：何 V・何 A だから何 kΩ か
6. [発表資料](docs/06_presentation.md)：Markdown のまま読める。Marp を使うとスライドとして表示できる

## ソースは 2 種類

| フォルダ | 内容 | 渡す相手 |
|---|---|---|
| `src/` | **完成版**。すべての答えが入っている | まとめ役だけ |
| `exercise/` | **配布用**。72 項目の中身を抜き、日本語の手順だけにしてある | メンバー |

どちらも `pin.c` と `main.c` は完成済みで入っていて、ファイルの名前も数も同じ。

| そのほか | 内容 |
|---|---|
| `include/` | 定数・関数の一覧。両方で共通。勝手に変えない |
| `test/`・`tools/` | PC での採点、配布用の作成 |

変数の型は `short` に統一し、環境で大きさが変わる `int` は使わない（基本設計書 4 章）。

## メンバーに渡す

```sh
make kit
```

答えの入っていない `member_kit.zip` ができるので、これを渡す。`exercise/` に答えが書き込まれていると、エラーになって作られない。

## PC で採点する

メンバーから受け取ったファイルを `exercise/` に入れてから行う。

```sh
make one ID=B4   # 1 つの関数だけ（ほかの関数は完成版を使う）
make ex ID=B     # B 担当だけ
make ex          # 全部（Z1〜Z9 は、つないだ全体の動き）
make             # 完成版の確認
```

`make one` は、自分の分だけで合否が分かる。`make ex` は、書き終わっていない関数があると、それを使う関数も NG になる。

`make` がない PC では、次の 2 行で `exercise/` を全部採点できる。

```sh
gcc -std=c90 -DPC_TEST -Iinclude -o test_ex test/test.c exercise/pin.c exercise/output.c exercise/button.c exercise/song.c exercise/player.c exercise/app.c exercise/lamp.c
./test_ex
```

## 実機に書き込む

1. PC のテストがすべて OK であることを確かめる。
2. HEW 用のファイルを作る。`hew/` フォルダに、文字コードを Shift_JIS にしたファイルができる（UTF-8 のままでは、HEW で日本語のコメントが文字化けすることがある）。
   - 完成版：`make hew`
   - メンバーが作ったもの：`make hew FROM=exercise`
3. HEW で新しいプロジェクトを作る。種類は **Application**（C 言語用。起動処理も作られる）、CPU は 300H の 36064。
4. 自動で作られた `main` のファイルをプロジェクトから外し、`hew/` の `.c` ファイル 8 個を追加する。
5. ビルドし、**車輪を浮かせて**から書き込む。
6. `WAIT_LOOP` と `FORWARD_…` を実機に合わせて直す（基本設計書 5 章・8 章）。

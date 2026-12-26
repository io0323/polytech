# モールス信号ジュークボックス走行体：メンバー用

ボタンで選んだモールス信号に合わせて、走行体が光りながら走るプログラムを、みんなで分けて作る。

## 読む順番

1. [関数の割り振り表](docs/03_function_assignment.md)：自分の担当と、作る手順
2. [詳細設計書](docs/04_detailed_design.md)：何のために、何を書くか

## 書く場所

`exercise/` フォルダの、自分の担当ファイル 1 つだけ。

| 担当 | ファイル |
|---|---|
| A 光と車輪 | `output.c` |
| B ボタン | `button.c` |
| C 曲 | `song.c` |
| D 再生 | `player.c` |
| E 進行 | `app.c` |
| F ランプ | `lamp.c` |

`pin.c`・`main.c`・`include/`・`test/` は完成済み。変更しない。

## 約束

- 「ここから」と「ここまで」の間だけに書く。
- 変数の型は `short`。`int` は使わない（PC とマイコンで大きさが変わるため）。
- 関数の名前と `( )` の中は変えない。

## 自分で採点する

```sh
make ex ID=D     # D 担当の場合
```

`make` がない PC では、次の 2 行。最後の文字を自分の担当に変える。

```sh
gcc -std=c90 -DPC_TEST -Iinclude -o test_ex test/test.c exercise/pin.c exercise/output.c exercise/button.c exercise/song.c exercise/player.c exercise/app.c exercise/lamp.c
./test_ex D
```

次の番号は、**ほかの担当の関数も使う**ので、正しく書いても、全員分がそろうまで NG になる。まとめ役に採点してもらう。

| 担当 | 番号 |
|---|---|
| A | A12 |
| B・C | なし |
| D | D4、D5、D7、D9、D11、D12 |
| E | E4、E5、E8〜E12 |
| F | F9〜F12 |

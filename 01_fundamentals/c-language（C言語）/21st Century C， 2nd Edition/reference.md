# 📌 21st Century C リファレンス（チートシート）

[目次](README.md)

本の内容から、すぐ使えるものだけを抜き出した早見表です。

## 1. コンパイル

```sh
gcc -g -Wall -O3 -std=gnu11 prog.c -o prog -lm
gcc -g -Wall -O0 prog.c -o prog                     # デバッグ用（最適化なし）
gcc $(pkg-config --cflags glib-2.0) prog.c $(pkg-config --libs glib-2.0)
gcc -fopenmp prog.c                                 # OpenMP
gcc -pthread prog.c                                 # pthreads / C11 threads
gcc -E prog.c                                       # プリプロセス結果だけ見る
gcc -c lib.c && ar rcs libmy.a lib.o                # 静的ライブラリ
gcc -fPIC -shared lib.c -o libmy.so                 # 共有ライブラリ
```

| 困ったとき | 確認すること |
|---|---|
| ヘッダが見つからない（`No such file`） | `-I パス`、dev パッケージ、`pkg-config --cflags` |
| 関数が見つからない（`undefined reference`） | `-l名前`、**順番（使う側より後ろ）**、`-L パス` |
| 実行時にライブラリがない（`cannot open shared object`） | `LD_LIBRARY_PATH`、`-Wl,-rpath,パス`、`ldconfig` |

## 2. makefile ひな形

```make
P = prog
OBJECTS = util.o
CFLAGS = -g -Wall -O3 -std=gnu11 `pkg-config --cflags glib-2.0`
LDLIBS = `pkg-config --libs glib-2.0` -lm

$(P): $(OBJECTS)

.PHONY: clean
clean:
	rm -f $(P) $(OBJECTS)
```

| 自動変数 | 意味 |
|---|---|
| `$@` | ターゲット |
| `$<` | 最初の依存ファイル |
| `$^` | すべての依存ファイル |
| `$*` | ターゲットから拡張子を除いた名前 |

## 3. モダン C の構文早見表

| やりたいこと | 書き方 | 規格 |
|---|---|---|
| ループ変数をその場で宣言 | `for (int i = 0; i < n; i++)` | C99 |
| 実行時の大きさの配列 | `double a[n];` | C99（C11 以降は任意機能） |
| 真偽値 | `#include <stdbool.h>` → `bool ok = true;` | C99 |
| 大きさの決まった整数 | `#include <stdint.h>` → `int32_t`・`uint8_t` | C99 |
| 1 行コメント | `// …` | C99 |
| 指定初期化子 | `point p = {.x = 1, .y = 2};`、`int a[5] = {[2] = 7};` | C99 |
| 複合リテラル | `f((double[]){1, 2, 3});`、`return (point){.x = 1};` | C99 |
| 可変長マクロ | `#define F(...) g(__VA_ARGS__)` | C99 |
| インライン関数 | `static inline int sq(int x) { return x * x; }` | C99 |
| 型で分岐 | `_Generic((x), int: f_i, double: f_d)(x)` | C11 |
| 静的アサーション | `_Static_assert(sizeof(int) == 4, "int is 4 bytes");` | C11 |
| スレッドローカル | `_Thread_local int n;` | C11 |
| アトミック | `#include <stdatomic.h>` → `atomic_int c;` | C11 |
| 無名構造体・共用体 | `struct { int t; union { int i; double d; }; } v; v.i = 1;` | C11 |
| アラインメント | `_Alignas(16) char buf[64];`、`_Alignof(double)` | C11 |
| `main` の `return 0` | 省略可 | C99 |

## 4. 便利マクロ集

```c
#define Swap(a, b) do { __typeof__(a) _t = (a); (a) = (b); (b) = _t; } while (0)   /* GCC 拡張の __typeof__ */
#define Show(x) printf(#x " = %g\n", (double)(x))
#define Len(arr) (sizeof(arr) / sizeof((arr)[0]))          /* 本物の配列にだけ使える */
#define Stopif(cond, action, ...) do { if (cond) { \
        fprintf(stderr, __VA_ARGS__); fprintf(stderr, "\n"); action; } } while (0)

/* 使い方 */
Stopif(!f, return -1, "can't open %s", path);
```

## 5. メモリの選び方

```mermaid
flowchart TD
    Q1{"大きさは<br>コンパイル時に決まる？"} -->|"はい"| Q2{"関数を抜けても<br>残したい？"}
    Q1 -->|"いいえ"| Q3{"あとで大きさを<br>変える？"}
    Q2 -->|"いいえ"| A1["自動変数<br>int a[10];"]
    Q2 -->|"はい"| A2["static 変数"]
    Q3 -->|"いいえ"| Q4{"小さい（数十 KB 以下）<br>かつ関数内だけ？"}
    Q3 -->|"はい"| A4["malloc / realloc / free"]
    Q4 -->|"はい"| A3["可変長配列<br>double a[n];"]
    Q4 -->|"いいえ"| A4
```

## 6. GDB

| コマンド | 働き |
|---|---|
| `gdb --args ./prog a b` | 引数付きで起動 |
| `b main`・`b f.c:10`・`b f if x > 3` | ブレークポイント（条件付きも可） |
| `r`・`c`・`n`・`s`・`finish` | 実行・続行・次の行・中へ・関数の終わりまで |
| `p x`・`p *arr@n`・`p x = 5`・`p func(2)` | 表示・配列表示・代入・関数呼び出し |
| `bt`・`f 2`・`up`・`down` | 呼び出し履歴・フレーム移動 |
| `info locals`・`info args`・`info break` | 局所変数・引数・ブレーク一覧 |
| `display x`・`watch x` | 毎回表示・変化で停止 |
| `l`（list） | ソース表示 |
| `gdb ./prog core` | コアファイルで落ちた場所を調べる |

## 7. Valgrind

```sh
valgrind ./prog                                  # 不正アクセス・未初期化
valgrind --leak-check=full --show-leak-kinds=all ./prog   # リーク
valgrind --track-origins=yes ./prog              # 未初期化値の出どころ
```

| 表示 | 意味 |
|---|---|
| `Invalid read/write of size N` | 範囲外・解放済みメモリへのアクセス |
| `Conditional jump … uninitialised value` | 初期化していない値で分岐 |
| `definitely lost` | 確実なリーク（free 忘れ） |
| `Invalid free()` | 二重解放・確保していないものの解放 |

## 8. Git

```sh
git init / git clone URL
git status / git diff / git log --oneline --graph
git add -p / git commit -m "msg" / git commit --amend
git switch -c feature / git merge feature / git rebase main
git stash / git stash pop
git remote add origin URL / git push -u origin main / git pull
```

## 9. Autotools

```sh
autoscan                       # configure.ac の下書き
autoreconf -iv                 # configure を作る
./configure && make && sudo make install
make distcheck                 # 配布物を作って検証
```

## 10. OpenMP・スレッド

```c
#pragma omp parallel for                     // ループを分割
#pragma omp parallel for reduction(+:sum)    // 集計
#pragma omp critical                         // 排他区間
#pragma omp atomic                           // 1 つの更新を不可分に
```

```sh
gcc -fopenmp prog.c && OMP_NUM_THREADS=4 ./a.out
```

---

[目次](README.md)

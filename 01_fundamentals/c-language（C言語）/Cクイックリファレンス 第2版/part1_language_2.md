# 第Ⅰ部 言語（9〜15章）

[← 1〜8章](part1_language_1.md) ｜ [目次](README.md) ｜ [次：第Ⅱ部 標準ライブラリ →](part2_stdlib.md)

---

## 9章 ポインタ

### 要約

- ポインタは**番地（アドレス）を値に持つ変数**。`&x` で番地を取り、`*p` で指す先を読み書きする。
- 初期化していないポインタは使わない。何も指さないときは `NULL`。
- **ポインタ演算**：`p + n` は n 要素先（バイト数は `n * sizeof(*p)`）。同じ配列の中を指すポインタどうしは引き算（結果は `ptrdiff_t`）と比較ができる。
- `p[i]` は `*(p + i)` と同じ意味。
- **型修飾子**：
  - `const`：書き換えない約束
  - `volatile`：外部（ハードウェア・割り込み）で変わるので最適化で読み飛ばさない
  - `restrict`：このポインタだけがその領域に触る（C99）。最適化のヒント
- **関数へのポインタ**で、呼ぶ関数を実行時に選べる（コールバック、`qsort` の比較関数）。

### 宣言と意味

| 宣言 | 意味 |
|---|---|
| `int *p;` | int へのポインタ |
| `int **pp;` | int へのポインタへのポインタ |
| `const int *p;` | 指す先が const（`*p = 1` 不可） |
| `int *const p = &x;` | ポインタ自身が const（`p = &y` 不可） |
| `volatile uint8_t *reg = (uint8_t *)0x40000000;` | ハードウェアのレジスタ |
| `void *vp;` | 何でも指せる汎用ポインタ（`*vp` は不可。キャストしてから） |
| `int (*pa)[10];` | 10 要素の int 配列へのポインタ |
| `int *ap[10];` | int へのポインタ 10 個の配列 |
| `int (*fp)(int);` | int を受けて int を返す関数へのポインタ |
| `int (*fa[3])(int);` | そういう関数ポインタ 3 つの配列 |

### 関数ポインタと qsort

```c
#include <stdio.h>
#include <stdlib.h>

int cmp_int(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);      /* 引き算はあふれる可能性があるので比較で */
}

int main(void) {
    int v[] = {5, 2, 9, 1};
    qsort(v, 4, sizeof v[0], cmp_int);
    for (int i = 0; i < 4; i++) printf("%d ", v[i]);   /* 1 2 5 9 */
    putchar('\n');
}
```

### restrict の意味

```c
void add(int n, double *restrict out, const double *restrict a, const double *restrict b);
/* out・a・b が重ならないと約束する → コンパイラは読み直しを省いて速くできる */
```

> **フォロー：memcpy と memmove**
> 標準ライブラリでも `memcpy` の引数は `restrict` で、「重なってはいけない」という意味です。重なる可能性があるときは `memmove` を使います。

---

## 10章 構造体、共用体、ビットフィールド

### 構造体

```c
struct point { double x, y; };            /* タグ名 point */
typedef struct point point;               /* 型名としても使えるように */

point a = {1.0, 2.0};
point b = {.y = 5.0};                     /* x は 0 */
point *p = &a;
p->x = 3.0;                               /* (*p).x と同じ */
```

| 項目 | 内容 |
|---|---|
| メンバのアクセス | `s.m`、ポインタなら `p->m` |
| 代入・引数・戻り値 | 構造体は丸ごとコピーできる（`==` での比較はできない） |
| パディング | メンバの間や最後にすき間が入ることがある。`sizeof` は合計より大きいことがある |
| `offsetof(型, メンバ)` | 先頭からメンバまでのバイト数（`<stddef.h>`） |
| フレキシブル配列メンバ | 最後のメンバを `double data[];` とし、`malloc(sizeof(s) + n * sizeof(double))` で確保（C99） |
| 無名構造体・共用体 | 名前を付けずに入れ子にし、メンバを直接参照（C11） |
| 自己参照 | `struct node { int v; struct node *next; };`（自分へのポインタは持てる） |

### 共用体

全メンバが**同じ場所**を共有します。大きさは最大のメンバ分。どのメンバが有効かは別の変数で管理するのが普通です。

```c
typedef struct {
    enum { T_INT, T_DBL } tag;
    union { int i; double d; };      /* C11 の無名共用体 */
} value;

value v = {.tag = T_DBL, .d = 2.5};
```

### ビットフィールド

```c
struct status {
    unsigned int ready : 1;     /* 1 ビット */
    unsigned int mode  : 3;     /* 3 ビット（0〜7） */
    unsigned int       : 4;     /* 名前なし：詰め物 */
    unsigned int count : 8;
};
```

> **フォロー：ビットフィールドの並び順は処理系依存**
> どのビットから詰めるか、境界をまたげるかは処理系によって違います。ハードウェアのレジスタに正確に合わせたいときは、シフトとマスク（`(reg >> 4) & 0x7`）で書くほうが移植性があります。

---

## 11章 宣言

### 宣言の読み方（右左の規則）

**名前から始めて、右（`[]`・`()`）を読み、次に左（`*`）を読む。かっこがあればその中を先に。**

| 宣言 | 読み方 |
|---|---|
| `char *s[10]` | s は「10 要素の配列」で、要素は「char へのポインタ」 |
| `char (*s)[10]` | s は「ポインタ」で、指す先は「10 要素の char 配列」 |
| `int *f(void)` | f は「関数」で、戻り値は「int へのポインタ」 |
| `int (*f)(void)` | f は「ポインタ」で、指す先は「int を返す関数」 |
| `void (*signal(int, void (*)(int)))(int)` | signal は関数で、戻り値は「int を受ける void 関数へのポインタ」 |

複雑な宣言は **typedef** で分けると読みやすくなります。

```c
typedef void (*handler_t)(int);
handler_t signal(int sig, handler_t func);
```

### 記憶域クラスとリンケージ

| 指定子 | 場所 | 寿命（記憶域期間） | リンケージ |
|---|---|---|---|
| なし（関数内） | ブロック | 自動 | なし |
| `static`（関数内） | ブロック | **静的**（プログラム全体） | なし |
| なし（ファイル） | ファイル | 静的 | **外部**（ほかのファイルから見える） |
| `static`（ファイル） | ファイル | 静的 | **内部**（このファイルだけ） |
| `extern` | どこでも | 静的 | 外部（定義は別の場所） |
| `register` | ブロック | 自動 | なし（`&` を取れない） |
| `_Thread_local` | — | **スレッド**（スレッドごと） | static/extern と組み合わせ |
| `malloc` | — | **割り当て**（free まで） | — |

### 初期化の規則

| 対象 | 初期化しないと | 初期化子 |
|---|---|---|
| 静的・スレッド記憶域 | **0**（ポインタは NULL） | 定数式だけ |
| 自動記憶域 | **不定** | 任意の式 |
| 配列・構造体の一部だけ初期化 | 残りは 0 | `{0}` で全部 0 にできる |

### `_Static_assert`（C11）

```c
_Static_assert(sizeof(int) >= 4, "int must be at least 32 bits");   /* コンパイル時に検査 */
```

---

## 12章 動的メモリ管理

### 関数

| 関数 | 働き | 注意 |
|---|---|---|
| `void *malloc(size_t size)` | size バイト確保。中身は不定 | 失敗すると NULL |
| `void *calloc(size_t n, size_t size)` | n × size バイト確保して **0 で埋める** | 掛け算のあふれを検査してくれる |
| `void *aligned_alloc(size_t align, size_t size)` | 境界をそろえて確保（C11） | size は align の倍数 |
| `void *realloc(void *p, size_t size)` | 大きさを変える。中身は保たれる | **場所が変わることがある**。失敗時は元のまま NULL |
| `void free(void *p)` | 解放。`free(NULL)` は何もしない | 二重解放・解放後の使用は未定義 |

### realloc の安全な書き方

```c
double *tmp = realloc(data, new_n * sizeof *data);
if (tmp == NULL) {
    /* data はまだ有効。エラー処理して free(data) など */
} else {
    data = tmp;          /* 成功したときだけ置き換える */
}
```

> **フォロー：`data = realloc(data, …)` が危ない理由**
> 失敗すると NULL が返り、元の番地を失ってしまいます（メモリリーク）。いったん別の変数で受けます。

### 本の例：二分探索木

本では、malloc と free を使った**二分探索木**（挿入・探索・削除・走査）を作り、動的メモリの使い方を示しています。要点を短く書くと次のとおりです。

```c
#include <stdio.h>
#include <stdlib.h>

typedef struct node {
    int key;
    struct node *left, *right;
} node;

node *insert(node *t, int key) {
    if (t == NULL) {
        node *n = malloc(sizeof *n);
        if (!n) return NULL;
        *n = (node){.key = key};
        return n;
    }
    if (key < t->key) t->left = insert(t->left, key);
    else              t->right = insert(t->right, key);
    return t;
}

void inorder(const node *t) {          /* 小さい順に表示 */
    if (!t) return;
    inorder(t->left);
    printf("%d ", t->key);
    inorder(t->right);
}

void destroy(node *t) {                /* 子から先に解放 */
    if (!t) return;
    destroy(t->left);
    destroy(t->right);
    free(t);
}

int main(void) {
    node *root = NULL;
    int keys[] = {50, 30, 70, 20, 40, 60};
    for (int i = 0; i < 6; i++) root = insert(root, keys[i]);
    inorder(root);                     /* 20 30 40 50 60 70 */
    putchar('\n');
    destroy(root);
}
```

---

## 13章 入出力

### 要約

- 入出力は**ストリーム**（`FILE *`）を通して行う。最初から開いているのは `stdin`・`stdout`・`stderr`。
- **テキストストリーム**（行単位、改行の変換があり得る）と**バイナリストリーム**（そのまま）。
- **バッファリング**：完全バッファ（ファイル）、行バッファ（端末の stdout）、なし（stderr）。`setvbuf` で変更、`fflush` で書き出し。
- 読み書きの単位：**文字**（fgetc・fputc）、**行**（fgets・fputs）、**ブロック**（fread・fwrite）、**書式付き**（fprintf・fscanf）。
- エラーと終端の判定：`ferror`・`feof`。**`feof` は読み込みに失敗した後で真になる**ので、ループの条件には読み込み関数の戻り値を使う。
- **ランダムアクセス**：`fseek`・`ftell`・`rewind`（大きなファイルは `fgetpos`・`fsetpos`）。

### fopen のモード

| モード | 意味 | ファイルがないとき | 既存の中身 |
|---|---|---|---|
| `"r"` | 読み込み | 失敗 | そのまま |
| `"w"` | 書き込み | 作る | **消える** |
| `"a"` | 追記 | 作る | そのまま（末尾に追加） |
| `"r+"` | 読み書き | 失敗 | そのまま |
| `"w+"` | 読み書き | 作る | 消える |
| `"a+"` | 読み＋追記 | 作る | そのまま |
| `"…b"` | バイナリ（`"rb"` など） | | |
| `"…x"` | `"wx"`：**既にあれば失敗**（C11） | | |

### 定番パターン

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    FILE *fp = fopen("data.txt", "r");
    if (fp == NULL) { perror("data.txt"); return EXIT_FAILURE; }

    char line[256];
    int n = 0;
    while (fgets(line, sizeof line, fp) != NULL)   /* 戻り値で判定 */
        n++;
    if (ferror(fp)) perror("read");

    fclose(fp);
    printf("%d 行\n", n);
}
```

```c
int c;                                /* char ではなく int で受ける（EOF を区別するため） */
while ((c = getchar()) != EOF) putchar(c);
```

```c
/* バイナリでの読み書き */
fwrite(arr, sizeof arr[0], n, fp);   /* 戻り値は書けた要素数 */
fread(arr, sizeof arr[0], n, fp);
```

printf・scanf の書式は [早見表](reference.md#2-printf-の書式) にあります。

---

## 14章 マルチスレッド処理

### 要約

- C11 で `<threads.h>` と `<stdatomic.h>` が標準になった（ただし**任意機能**で、`__STDC_NO_THREADS__` が定義されていればない）。
- 複数のスレッドが同じ変数に同時にアクセスし、少なくとも 1 つが書き込みなら**データ競合**で未定義動作。
- 対策は**アトミック型**か**ミューテックス**。
- **メモリオーダー**：アトミック操作の前後で、ほかの読み書きの順番をどこまで保証するか（既定は最も強い `memory_order_seq_cst`）。
- **条件変数**：ある条件が満たされるまでスレッドを眠らせて待つ（生産者・消費者）。
- **スレッドローカル**：`_Thread_local` 変数はスレッドごとに別の実体を持つ。

### `<threads.h>` の主な関数

| 分類 | 関数 |
|---|---|
| スレッド | `thrd_create`・`thrd_join`・`thrd_detach`・`thrd_exit`・`thrd_current`・`thrd_sleep`・`thrd_yield` |
| ミューテックス | `mtx_init`（`mtx_plain`・`mtx_timed`・`mtx_recursive`）・`mtx_lock`・`mtx_trylock`・`mtx_unlock`・`mtx_destroy` |
| 条件変数 | `cnd_init`・`cnd_wait`・`cnd_timedwait`・`cnd_signal`・`cnd_broadcast`・`cnd_destroy` |
| 1 回だけ実行 | `call_once(&flag, func)`（`ONCE_FLAG_INIT`） |
| スレッド固有記憶域 | `tss_create`・`tss_get`・`tss_set`・`tss_delete` |
| 戻り値 | `thrd_success`・`thrd_error`・`thrd_nomem`・`thrd_busy`・`thrd_timedout` |

```c
#include <stdio.h>
#include <threads.h>

int counter = 0;
mtx_t lock;

int worker(void *arg) {
    (void)arg;
    for (int i = 0; i < 100000; i++) {
        mtx_lock(&lock);
        counter++;               /* 守られた区間 */
        mtx_unlock(&lock);
    }
    return 0;
}

int main(void) {
    thrd_t t[4];
    mtx_init(&lock, mtx_plain);
    for (int i = 0; i < 4; i++) thrd_create(&t[i], worker, NULL);
    for (int i = 0; i < 4; i++) thrd_join(t[i], NULL);
    mtx_destroy(&lock);
    printf("%d\n", counter);     /* 400000 */
}
/* gcc -std=c11 -pthread th.c */
```

### `<stdatomic.h>`

| 項目 | 例 |
|---|---|
| アトミック型 | `atomic_int`・`atomic_bool`・`_Atomic(double)` |
| 読み書き | `atomic_load(&a)`・`atomic_store(&a, v)` |
| 読んで変更 | `atomic_fetch_add`・`fetch_sub`・`fetch_or`・`fetch_and`・`atomic_exchange` |
| 比較して交換 | `atomic_compare_exchange_strong(&a, &expected, desired)` |
| フラグ | `atomic_flag f = ATOMIC_FLAG_INIT;`・`atomic_flag_test_and_set`・`atomic_flag_clear` |
| メモリオーダー | `memory_order_relaxed`・`acquire`・`release`・`acq_rel`・`seq_cst`（`_explicit` 版の関数で指定） |

---

## 15章 プリプロセッサ指令

| 指令 | 働き |
|---|---|
| `#include <file.h>` | 標準・システムのヘッダを取り込む |
| `#include "file.h"` | まず自分のフォルダから探す |
| `#define NAME 値` | オブジェクト形式マクロ |
| `#define F(a, b) ((a) + (b))` | 関数形式マクロ（`F` と `(` の間に空白を入れない） |
| `#define F(fmt, ...) printf(fmt, __VA_ARGS__)` | 可変個数引数マクロ |
| `#x` | 引数を文字列にする |
| `a ## b` | トークンをつなぐ |
| `#undef NAME` | 定義を消す |
| `#if 式`・`#elif`・`#else`・`#endif` | 条件コンパイル（式は整数の定数式） |
| `#ifdef NAME`・`#ifndef NAME`・`defined(NAME)` | 定義されているか |
| `#line 番号 "file"` | 行番号・ファイル名を変える（コード生成ツール用） |
| `#error メッセージ` | コンパイルを止める |
| `#pragma …`・`_Pragma("…")` | 処理系への指示（`_Pragma` はマクロの中で使える） |

### 定義済みマクロ

| マクロ | 内容 |
|---|---|
| `__FILE__`・`__LINE__` | ファイル名・行番号 |
| `__DATE__`・`__TIME__` | コンパイルした日付・時刻 |
| `__STDC__` | 規格準拠なら 1 |
| `__STDC_VERSION__` | `199901L`（C99）・`201112L`（C11）・`201710L`（C17） |
| `__STDC_HOSTED__` | ホスト環境（標準ライブラリ全部あり）なら 1 |
| `__STDC_NO_THREADS__`・`__STDC_NO_ATOMICS__`・`__STDC_NO_VLA__` | 任意機能がないとき定義される |
| `__func__`（マクロではなく定義済み識別子） | 今の関数名 |

### インクルードガード

```c
#ifndef MYLIB_H
#define MYLIB_H
/* 宣言 */
#endif
```

### マクロの注意

| 問題 | 対策 |
|---|---|
| 演算子の優先順位で崩れる | 引数と全体をかっこで囲む |
| 引数が 2 回評価される（`MAX(i++, j)`） | 副作用のある式を渡さない／inline 関数にする |
| 複数の文が if の後で崩れる | `do { … } while (0)` で囲む |

---

[← 1〜8章](part1_language_1.md) ｜ [目次](README.md) ｜ [次：第Ⅱ部 標準ライブラリ →](part2_stdlib.md)

# 第Ⅱ部 言語（6〜11章）

[← 第Ⅰ部 環境](part1_environment.md) ｜ [目次](README.md) ｜ [次：並列処理とライブラリ →](part2_threads_libraries.md)

---

## 第6章 相棒のポインター

### 要約

- ポインタは「ほかのデータを指すデータ」。**エイリアス（別名）として使うこと**と、**malloc によるメモリ管理**は別の話なので、分けて考えると怖くない。
- C のメモリは 3 種類：**自動・静的・手動**（ほかにスレッドローカルと mmap）。
- **構造体は代入でコピーされる。配列は代入できず、名前はポインタとして扱われる（エイリアスになる）。**
- 関数から**自動変数の配列（のアドレス）を返してはいけない**。関数を抜けると消えるから。
- malloc が必要なのは、①実行中に大きさを変えたい、②関数を抜けても残したい（静的では足りない）ときくらい。
- `*` の規則：**宣言では「ポインタ型」**、**式では「指す先の値」**。
- **ポインタ演算**：`p + 1` は「次の要素」（バイト数は型の大きさ分）。`p[i]` は `*(p + i)` と同じ。
- **typedef** で型に名前を付けると、関数ポインタなどの読みにくい宣言が楽になる。

### 3 種類のメモリ

| | 静的（static） | 自動（auto） | 手動（malloc） |
|---|---|---|---|
| どこで | ファイルの外側の変数、関数内の `static` 変数 | 関数内の普通の変数 | `malloc`・`calloc`・`realloc` |
| いつまで | プログラムの最初から最後まで | 宣言したブロック `{ }` を抜けるまで | `free` するまで |
| 初期値 | **0（NULL）に自動で初期化** | 不定（自分で初期化する） | 不定（`calloc` なら 0） |
| 初期化に使える値 | **定数だけ**（main の前に決まる） | 何でも | — |
| 実行時に大きさを決める | × | ○（VLA） | ○ |
| あとで大きさを変える | × | × | ○（`realloc`） |
| `sizeof` で配列の大きさ | ○ | ○ | ×（ポインタの大きさになる） |
| 置き場所 | 静的領域 | スタック | ヒープ |

```mermaid
flowchart TB
    subgraph M["プログラムのメモリ"]
        S["静的領域<br>グローバル変数・static 変数"]
        H["ヒープ<br>malloc で確保（大きい・free が必要）"]
        K["スタック<br>自動変数（関数呼び出しごとに積む・小さめ）"]
    end
```

> **フォロー：スタックは小さい**
> スタックの大きさは数 MB 程度（Linux の初期値は 8 MB が多い）です。大きな配列を自動変数で作ると、スタックがあふれて落ちます。そのときはヒープ（malloc）や静的領域を使います。

### static 変数で「状態」を持つ

関数内の `static` 変数は呼び出しをまたいで値を覚えています。フィボナッチ数を 1 つずつ返す「状態機械」が作れます。

```c
#include <stdio.h>

long long fibonacci(void) {
    static long long first = 0, second = 1;   /* 最初の 1 回だけ初期化される */
    long long out = first + second;
    first = second;
    second = out;
    return out;
}

int main(void) {
    for (int i = 0; i < 10; i++) printf("%lld ", fibonacci());
    printf("\n");   /* 1 2 3 5 8 13 21 34 55 89 */
}
```

### コピーとエイリアス

```c
typedef struct { int a, b; } pair;

pair p1 = {1, 2};
pair p2 = p1;        /* 構造体：中身がコピーされる。p2.a を変えても p1 は変わらない */

int x[3] = {1, 2, 3};
int *y = x;          /* 配列：y は x の別名。y[0] = 9 とすると x[0] も 9 */

int z[3];
memcpy(z, x, sizeof(x));   /* 配列の中身をコピーしたいときは memcpy（重なるなら memmove） */
```

> **フォロー：構造体の中のポインタは「浅いコピー」**
> 構造体をコピーしても、メンバがポインタならコピーされるのは番地だけです。指す先のデータは共有されたままなので注意します。

### `int an_array[]` と `int *a_pointer` の違い

| | `int a[10];` | `int *p = malloc(10 * sizeof(int));` |
|---|---|---|
| 実体 | 10 個の int のメモリそのもの | 番地を入れる変数（＋別に確保したメモリ） |
| `sizeof` | 40（10 個分） | 8（ポインタの大きさ） |
| 代入 `a = …` | できない | できる（別の場所を指す） |
| 関数の引数にすると | **ポインタに変わる**（大きさの情報は失われる） | そのまま |

### 関数ポインタは typedef で

```c
typedef double (*math_fn)(double);     /* 「double を受けて double を返す関数」へのポインタ */

double apply(math_fn f, double x) { return f(x); }

double twice(double x) { return 2 * x; }
/* apply(twice, 3.0) → 6.0 */
```

### 多次元配列を 1 次元で（ベース＋ストライド）

```c
/* 行 rows、列 cols の行列を 1 本の配列で持つ */
double *m = malloc(rows * cols * sizeof(double));
m[i * cols + j] = 1.0;    /* i 行 j 列 */
```

---

## 第7章 教科書が多くの時間を割いて解説しているCの本質的でない構文

### 要約

C の規格は約 700 ページありますが、昔の制約のためにあった書き方の多くは、今は**削って簡潔にしてよい**ものです。

| 古い書き方 | 今どきの書き方 | 理由 |
|---|---|---|
| `main` の最後に `return 0;` | 省略 | 規格で「main の } に着いたら 0 を返す」と決まっている |
| 関数の先頭で全部宣言（登場人物一覧） | **最初に使う場所で宣言**、`for (int i = 0; …)` | 読みやすい、初期化し忘れが減る |
| 大きさが実行時に決まる配列は malloc | **可変長配列（VLA）** `double a[n];` | free 不要。ただし大きすぎるとスタックがあふれる |
| 何でもキャスト `(double)` `(int*)malloc(…)` | **キャストは最小限**。`malloc` の戻り値はキャスト不要 | void* は自動で変換される |
| `float` | **`double`** | 精度が足りないことが多い。今のマシンは double でも速い |
| `char` や `short` で節約 | **`int`**（必要なら `<stdint.h>` の型） | メモリ節約より分かりやすさ |
| 「`goto` は禁止」 | エラー時の後片付けに 1 か所へ飛ぶ使い方は OK | 単一の出口で free をまとめられる |
| `switch` を多用 | `if-else` でもよい。使うなら `break` 忘れに注意 | フォールスルーは事故のもと |
| 自前の真偽値マクロ | **`<stdbool.h>`** の `bool`・`true`・`false` | C99 で標準 |
| ダイグラフ・トライグラフ（`<%`、`??<`） | 使わない | `{` のないキーボードはもうない |

### goto でまとめて後片付け

```c
int process(const char *path) {
    int ret = -1;
    FILE *f = fopen(path, "r");
    if (!f) goto done;
    char *buf = malloc(1024);
    if (!buf) goto close_file;

    /* …処理… */
    ret = 0;

    free(buf);
close_file:
    fclose(f);
done:
    return ret;
}
```

> **フォロー：整数の割り算に注意**
> `7 / 2` は整数どうしなので `3` です。実数の結果がほしいときは `7 / 2.0` のように片方を実数にします。キャストを減らすコツは、最初から実数で書くことです。

---

## 第8章 教科書には載っていない重要なC構文

### 要約

- **マクロ**はテキストの置き換え。正しく書けば `assert`・`isfinite`・型総称の数学関数のように堅牢な道具になる。
- **プリプロセッサ**で環境の違いに対応できる（`#ifdef`・`#if defined(…)`・`__STDC_VERSION__`）。
- **リンケージ**：`static`（このファイルだけ）と `extern`（ほかのファイルで定義されたもの）。
- **const** は便利だが、規格とコンパイラにいくつか癖がある。

### 堅牢なマクロの 3 つの規則

| 規則 | 悪い例 | 良い例 |
|---|---|---|
| ① 引数と全体を**かっこで囲む** | `#define double(x) 2*x` → `double(1+1)*8` が `2*1+1*8` | `#define double(x) (2*(x))` |
| ② 引数を**2 回使わない**（副作用が 2 回起こる） | `#define sq(x) ((x)*(x))` → `sq(i++)` | 一度変数に入れる、または関数（inline）にする |
| ③ 文のマクロは**波かっこで囲む** | `#define swap(a,b) t=a; a=b; b=t;` → if の後で壊れる | `do { … } while (0)` で囲む |

```c
#define Swap(a, b) do { int _t = (a); (a) = (b); (b) = _t; } while (0)
```

### プリプロセッサの小技

| 書き方 | 働き |
|---|---|
| `#x` | 引数を文字列にする（`#define Show(x) printf(#x " = %g\n", (x))`） |
| `a##b` | 2 つのトークンをつなぐ |
| `__VA_ARGS__` | 可変長マクロの残りの引数 |
| `__FILE__`・`__LINE__`・`__func__` | ファイル名・行番号・関数名（エラー表示に便利） |
| `#if __STDC_VERSION__ >= 201112L` | C11 以降だけで有効にする |
| `#pragma once`・インクルードガード | ヘッダの二重読み込みを防ぐ |

```c
#define Show(x) printf(#x " = %g\n", (double)(x))
/* Show(3.0 * 4) → 「3.0 * 4 = 12」と表示 */
```

### static と extern

| 書き方 | 意味 |
|---|---|
| ファイルの外側の `static int count;` | このファイルの中だけで見える（**内部リンケージ**） |
| 関数の前の `static void helper(void)` | このファイル専用の関数 |
| 関数の中の `static int n;` | 呼び出しをまたいで値を覚える（**静的記憶域**） |
| ヘッダの `extern int count;` | 「どこか 1 か所で定義されている」と宣言する |
| `.c` の `int count = 0;` | 実際の定義（1 か所だけ） |

> **フォロー：static の 2 つの意味**
> `static` は、関数の外では「見える範囲をこのファイルに限る」、関数の中では「寿命をプログラム全体にする」という、別々の意味で使われます。紛らわしいので本でも注意されています。

### const の読み方

| 宣言 | 変えられないもの |
|---|---|
| `const int *p` | 指す先の値（`*p = 1` はエラー） |
| `int * const p` | ポインタ自身（`p = &y` はエラー） |
| `const int * const p` | 両方 |

右から左へ読むと分かりやすいです：`int * const p` は「p は const な、int へのポインタ」。関数の引数に `const` を付けると、「この関数は中身を書き換えない」という約束になります。

---

## 第9章 より簡単なテキスト・ハンドリング

### 要約

- 文字列は**長さの決まっていない char の配列**。自動変数の配列は大きさを変えられないので、作るたびに長さの計算・確保・ナル文字分の +1 が必要で面倒。
- **`asprintf`** は、必要な大きさを自分で確保して書き込んでくれる（GNU・BSD。標準 C ではない）。なければ `vsnprintf` で自作できる。
- 文字列を区切るには **`strtok_r`**（スレッドで安全な strtok）。
- C は英語中心で設計されたが、**UTF-8** なら ASCII と互換で、多くの処理はそのまま使える。ただし「1 文字＝1 バイト」ではない。文字単位の処理は GLib などの Unicode 関数を使う。

### asprintf で文字列を作る

```c
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    char *s;
    asprintf(&s, "x = %d, y = %.2f", 3, 1.5);   /* 必要な分だけ確保して書く */
    puts(s);
    free(s);                                     /* 使い終わったら free */
}
```

`asprintf` がない環境用の自作版：

```c
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>

int my_asprintf(char **str, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int len = vsnprintf(NULL, 0, fmt, ap);   /* まず長さだけ測る */
    va_end(ap);
    if (len < 0 || !(*str = malloc(len + 1))) return -1;
    va_start(ap, fmt);
    vsnprintf(*str, len + 1, fmt, ap);       /* 本番の書き込み */
    va_end(ap);
    return len;
}
```

### 文字列を伸ばしていく

```c
char *q = NULL;
asprintf(&q, "%s", "SELECT *");
char *tmp = q;
asprintf(&q, "%s FROM tbl", tmp);   /* 前の文字列を使って新しい文字列を作る */
free(tmp);
```

### strtok_r で区切る

```c
char line[] = "a,b,,c";
char *save;
for (char *tok = strtok_r(line, ",", &save); tok; tok = strtok_r(NULL, ",", &save))
    puts(tok);       /* a b c（空の項目は飛ばされる） */
```

> **フォロー：strtok は元の文字列を壊す**
> 区切り文字を `\0` に書き換えて切り分けるので、文字列リテラル（書き換え禁止）には使えません。配列にコピーしてから使います。

### UTF-8 の注意

| やりたいこと | 方法 |
|---|---|
| バイト数 | `strlen`（文字数ではない） |
| 文字数 | GLib の `g_utf8_strlen`、または `mbstowcs` |
| 大文字・小文字変換、比較 | GLib の `g_utf8_strup`・`g_utf8_collate` など |
| 正しい UTF-8 か調べる | `g_utf8_validate` |

---

## 第10章 より良い構造

### 要約

C99 で入った 3 つの構文 ―― **複合リテラル**、**可変長マクロ**、**指定初期化子** ―― を組み合わせると、使いやすい関数インターフェースが作れます。

- **複合リテラル**：`(double[]){1.0, 2.0, 3.0}` のように、その場で配列や構造体を作って渡せる。malloc も free も不要。
- **可変長マクロ**：`...` と `__VA_ARGS__` で、任意の数の引数を受け取れる。
- **指定初期化子**：`{.name = "Joe", .age = 22}` のように、メンバ名で初期化。書かなかったメンバは 0。
- これらで、**番兵（NaN など）で終わるリスト**、**foreach**、**関数のベクトル化**、**名前付き引数とデフォルト値**が実現できる。
- **構造体を返す**と、複数の値を返す関数がきれいに書ける。
- `void*` を使う汎用関数では、入力・出力を構造体にまとめて受け渡すと扱いやすい。

### 複合リテラルと番兵で「何個でも足す」関数

```c
#include <math.h>
#include <stdio.h>

double sum_array(double in[]) {          /* NaN が来るまで足す */
    double out = 0;
    for (int i = 0; !isnan(in[i]); i++) out += in[i];
    return out;
}

#define sum(...) sum_array((double[]){__VA_ARGS__, NAN})

int main(void) {
    printf("%g\n", sum(1, 2, 3));        /* 6 */
    printf("%g\n", sum(0.5, 0.25));      /* 0.75 */
}
```

### foreach

```c
#define Foreach_string(iterator, ...) \
    for (char **iterator = (char*[]){__VA_ARGS__, NULL}; *iterator; iterator++)

Foreach_string(s, "alpha", "beta", "gamma") puts(*s);
```

### 指定初期化子

```c
typedef struct {
    const char *name;
    int age;
    double weight_kg;
} person;

person p = {.name = "Joe", .age = 22};     /* weight_kg は 0 */
int counts[10] = {[3] = 1, [7] = 2};       /* 配列でも使える。残りは 0 */
```

### 名前付き引数とデフォルト値

```c
typedef struct {
    double amount, rate;
    int years;
} loan_s;

double loan_base(loan_s in);   /* 本体 */

#define loan(...) loan_base((loan_s){.years = 30, __VA_ARGS__})

/* loan(.amount = 200000, .rate = 4.5)              → years は 30
   loan(.rate = 4.5, .amount = 200000, .years = 15) → 順番は自由、15 年 */
```

> **フォロー：後から書いた指定が勝つ**
> 同じメンバを 2 回指定すると、後に書いたほうが有効になります（gcc は `-Woverride-init` で警告することがあります）。デフォルト値を先に書き、利用者の値を後ろに展開することで「上書き」を実現しています。

### 構造体で複数の値を返す

```c
typedef struct { double mean, var; } stats;

stats calc(const double *x, int n) {
    double s = 0, s2 = 0;
    for (int i = 0; i < n; i++) { s += x[i]; s2 += x[i] * x[i]; }
    double m = s / n;
    return (stats){.mean = m, .var = s2 / n - m * m};
}
```

---

## 第11章 C言語によるオブジェクト指向プログラミング

### 要約

- ライブラリの基本形は「**小さなデータ構造の集まり ＋ それを操作する関数群**」。これだけで十分オブジェクト指向的。
- よく使う拡張も、C では数行で書ける：
  - **継承** → 構造体を別の構造体に**埋め込む**（先頭メンバにすると親として扱える）。
  - **仮想関数** → 構造体に**関数ポインタ**を持たせ、既定の関数と差し替える。
  - **アクセス制御** → 構造体の中身をヘッダに書かない（**不透明型**）。
  - **オーバーロード** → C11 の **`_Generic`** で型ごとに関数を選ぶ。
  - **参照カウント** → カウンタを持たせ、0 になったら解放する。
- 書く関数のひな形は「`型_new`・`型_copy`・`型_free`」と、`型_動詞` の名前付け。

### 基本の形

```c
/* point.h */
typedef struct point point;          /* 中身は見せない（不透明型） */
point *point_new(double x, double y);
point *point_copy(const point *in);
void   point_free(point *in);
double point_dist(const point *a, const point *b);

/* point.c */
struct point { double x, y; };
point *point_new(double x, double y) {
    point *out = malloc(sizeof(point));
    *out = (point){.x = x, .y = y};
    return out;
}
```

### 関数ポインタで「仮想関数」

```c
typedef struct shape shape;
typedef double (*area_fn)(const shape *);

struct shape {
    const char *name;
    double w, h;
    area_fn area;            /* NULL なら既定の計算を使う */
};

double default_area(const shape *s) { return s->w * s->h; }
double triangle_area(const shape *s) { return s->w * s->h / 2; }

double shape_area(const shape *s) {           /* ディスパッチ関数 */
    return s->area ? s->area(s) : default_area(s);
}
```

### _Generic で型ごとに切り替え

```c
void print_int(int x)            { printf("%d\n", x); }
void print_double(double x)      { printf("%g\n", x); }
void print_str(const char *x)    { printf("%s\n", x); }

#define print_val(x) _Generic((x), \
    int: print_int,                 \
    double: print_double,           \
    char *: print_str)(x)           /* 型で「関数」を選んでから呼ぶ */

print_val(3);       /* 3 */
print_val(2.5);     /* 2.5 */
print_val("hi");    /* hi */
```

> **フォロー：_Generic は「関数を選ぶ」形で書く**
> `_Generic` は選ばれなかった分岐もコンパイラが型を調べます。分岐ごとに `printf` を直接書くと書式と型の不一致の警告が出るため、関数名を選んでから `(x)` を付けて呼ぶ形にします。

### 参照カウント

```c
typedef struct {
    char *data;
    int *refs;                 /* コピーどうしで共有するカウンタ */
} shared_str;

shared_str ss_copy(shared_str in) { (*in.refs)++; return in; }

void ss_free(shared_str in) {
    if (--(*in.refs) == 0) {   /* 最後の 1 つのときだけ本当に解放 */
        free(in.data);
        free(in.refs);
    }
}
```

---

[← 第Ⅰ部 環境](part1_environment.md) ｜ [目次](README.md) ｜ [次：並列処理とライブラリ →](part2_threads_libraries.md)

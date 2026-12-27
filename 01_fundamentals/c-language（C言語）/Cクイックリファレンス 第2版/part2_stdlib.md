# 第Ⅱ部 標準ライブラリ（16〜18章）

[← 第Ⅰ部 9〜15章](part1_language_2.md) ｜ [目次](README.md) ｜ [次：第Ⅲ部 基本ツール →](part3_tools.md)

---

## 16章 標準ヘッダ

### 29 個の標準ヘッダ（C11）

| ヘッダ | 内容 | 主なもの |
|---|---|---|
| `<assert.h>` | 診断 | `assert`、`static_assert` |
| `<complex.h>` | 複素数 | `complex`・`I`・`cabs`・`creal`・`cimag`・`cexp` |
| `<ctype.h>` | 文字の分類と変換 | `isalpha`・`isdigit`・`isspace`・`toupper`・`tolower` |
| `<errno.h>` | エラー番号 | `errno`・`EDOM`・`ERANGE`・`EILSEQ` |
| `<fenv.h>` | 浮動小数点環境 | `fesetround`・`feclearexcept`・`fetestexcept` |
| `<float.h>` | 浮動小数点型の特性 | `DBL_MAX`・`DBL_MIN`・`DBL_EPSILON`・`DBL_DIG` |
| `<inttypes.h>` | 整数型の書式と変換 | `PRId64`・`SCNu32`・`strtoimax`・`imaxabs` |
| `<iso646.h>` | 演算子の別名 | `and`・`or`・`not`・`xor`・`bitand` |
| `<limits.h>` | 整数型の範囲 | `CHAR_BIT`・`INT_MAX`・`INT_MIN`・`ULONG_MAX` |
| `<locale.h>` | ロケール | `setlocale`・`localeconv` |
| `<math.h>` | 数学関数 | `sqrt`・`pow`・`sin`・`exp`・`log`・`fabs`・`floor`・`round`・`isnan`・`HUGE_VAL`・`NAN` |
| `<setjmp.h>` | 非局所ジャンプ | `setjmp`・`longjmp`・`jmp_buf` |
| `<signal.h>` | シグナル | `signal`・`raise`・`SIGINT`・`SIGSEGV`・`sig_atomic_t` |
| `<stdalign.h>` | アラインメント | `alignas`・`alignof` |
| `<stdarg.h>` | 可変個数引数 | `va_list`・`va_start`・`va_arg`・`va_end`・`va_copy` |
| `<stdatomic.h>` | アトミック | `atomic_int`・`atomic_load`・`atomic_fetch_add`・`memory_order` |
| `<stdbool.h>` | 真偽値 | `bool`・`true`・`false` |
| `<stddef.h>` | 基本的な型とマクロ | `size_t`・`ptrdiff_t`・`NULL`・`offsetof`・`max_align_t` |
| `<stdint.h>` | 大きさの決まった整数 | `int32_t`・`uint8_t`・`intptr_t`・`SIZE_MAX` |
| `<stdio.h>` | 入出力 | `FILE`・`printf`・`scanf`・`fopen`・`fgets`・`EOF` |
| `<stdlib.h>` | 汎用 | `malloc`・`free`・`atoi`・`strtol`・`rand`・`qsort`・`bsearch`・`exit`・`getenv`・`abs` |
| `<stdnoreturn.h>` | 戻らない関数 | `noreturn` |
| `<string.h>` | 文字列・メモリ | `strlen`・`strcpy`・`strcmp`・`strchr`・`strstr`・`memcpy`・`memset` |
| `<tgmath.h>` | 型総称の数学 | 引数の型で float・double・複素数版を自動選択（`sqrt(2.0f)` → `sqrtf`） |
| `<threads.h>` | スレッド | `thrd_create`・`mtx_lock`・`cnd_wait`・`thread_local` |
| `<time.h>` | 日付と時刻 | `time`・`clock`・`localtime`・`strftime`・`difftime`・`timespec_get` |
| `<uchar.h>` | Unicode 文字 | `char16_t`・`char32_t`・`mbrtoc16`・`c32rtomb` |
| `<wchar.h>` | ワイド文字 | `wchar_t`・`wcslen`・`wprintf`・`mbstowcs` 関連 |
| `<wctype.h>` | ワイド文字の分類 | `iswalpha`・`towupper` |

### 境界検査関数（Annex K、名前が `_s` で終わる）

- C11 の**任意機能**。`#define __STDC_WANT_LIB_EXT1__ 1` をヘッダより前に書くと使える（処理系が対応していれば `__STDC_LIB_EXT1__` が定義される）。
- 例：`strcpy_s(dst, dst_size, src)`、`fopen_s(&fp, name, mode)`、`printf_s`、`gets_s`。
- 大きさは `rsize_t` 型で渡し、`RSIZE_MAX` を超えるとエラー。違反したときは**実行時制約ハンドラ**（`set_constraint_handler_s`）が呼ばれる。
- 実際には **glibc（Linux）は対応していない**。Microsoft の Visual C は独自の `_s` 関数を持つ（引数が規格と違うものがある）。

> **フォロー：移植性のある安全な書き方**
> `_s` 関数が使えない環境では、`snprintf(dst, sizeof dst, "%s", src)` や、`fgets` を使うのが定番です。`gets` は C11 で**削除**されました。

---

## 17章 関数の機能別まとめ

### 入出力 `<stdio.h>`

| 目的 | 関数 |
|---|---|
| ファイルの開閉 | `fopen`・`freopen`・`fclose`・`tmpfile`・`remove`・`rename` |
| 文字 | `fgetc`・`getc`・`getchar`・`ungetc`・`fputc`・`putc`・`putchar` |
| 行（文字列） | `fgets`・`fputs`・`puts` |
| ブロック | `fread`・`fwrite` |
| 書式付き | `printf`・`fprintf`・`sprintf`・`snprintf`・`scanf`・`fscanf`・`sscanf` |
| va_list 版 | `vprintf`・`vfprintf`・`vsnprintf`・`vscanf` 系 |
| 位置 | `fseek`・`ftell`・`rewind`・`fgetpos`・`fsetpos` |
| バッファ | `fflush`・`setvbuf`・`setbuf` |
| 状態 | `feof`・`ferror`・`clearerr`・`perror` |

### 数学 `<math.h>`（double 版。末尾 `f` が float、`l` が long double）

| 分類 | 関数 |
|---|---|
| 三角・逆三角 | `sin`・`cos`・`tan`・`asin`・`acos`・`atan`・`atan2(y, x)` |
| 双曲線 | `sinh`・`cosh`・`tanh`・`asinh`・`acosh`・`atanh` |
| 指数・対数 | `exp`・`exp2`・`expm1`・`log`・`log10`・`log2`・`log1p` |
| べき・根 | `pow`・`sqrt`・`cbrt`・`hypot` |
| 丸め | `ceil`・`floor`・`trunc`・`round`・`lround`・`nearbyint`・`rint` |
| 絶対値・余り | `fabs`・`fmod`・`remainder`・`remquo` |
| 分解 | `frexp`・`ldexp`・`modf`・`logb`・`scalbn` |
| 比較・最大最小 | `fmax`・`fmin`・`fdim`・`isgreater`・`isless` |
| 分類 | `isnan`・`isinf`・`isfinite`・`isnormal`・`signbit`・`fpclassify` |
| 誤差関数・ガンマ | `erf`・`erfc`・`tgamma`・`lgamma` |
| 積和 | `fma(x, y, z)`（x × y + z を 1 回の丸めで） |
| 整数 `<stdlib.h>` | `abs`・`labs`・`llabs`・`div`・`ldiv` |

リンク時に `-lm` が必要な環境があります（Linux の gcc など）。

### 文字の分類 `<ctype.h>`

| 関数 | 真になる文字（C ロケール） |
|---|---|
| `isalnum` | 英字・数字 |
| `isalpha` | 英字 |
| `isdigit` | `0`〜`9` |
| `isxdigit` | 16 進数字 |
| `isspace` | 空白・`\t`・`\n`・`\v`・`\f`・`\r` |
| `isupper`・`islower` | 大文字・小文字 |
| `ispunct` | 記号 |
| `isprint`・`isgraph` | 表示できる文字（空白含む・含まない） |
| `iscntrl` | 制御文字 |
| `isblank` | 空白とタブ |
| `toupper`・`tolower` | 大文字・小文字に変換 |

> **フォロー：引数は unsigned char にしてから**
> `isalpha(c)` の引数は `EOF` か `unsigned char` の範囲の値でなければなりません。`char` が負になる環境では `isalpha((unsigned char)c)` と書きます。

### 文字列 `<string.h>`

| 目的 | 関数 | 注意 |
|---|---|---|
| 長さ | `strlen` | `\0` は数えない |
| コピー | `strcpy`・`strncpy` | strncpy は `\0` を付けないことがある |
| 連結 | `strcat`・`strncat` | 書き込み先の大きさに注意 |
| 比較 | `strcmp`・`strncmp`・`strcoll` | 等しいと 0 |
| 探索 | `strchr`・`strrchr`・`strstr`・`strpbrk`・`strspn`・`strcspn` | 見つからないと NULL |
| 分割 | `strtok` | 元の文字列を書き換える。スレッド安全でない |
| エラー文字列 | `strerror(errno)` | |
| 変換 | `strxfrm` | ロケールに合わせた比較用 |

### メモリブロック `<string.h>`

| 関数 | 働き |
|---|---|
| `memcpy(dst, src, n)` | コピー（**重なり不可**） |
| `memmove(dst, src, n)` | コピー（重なっても可） |
| `memset(p, c, n)` | 埋める（バイト単位） |
| `memcmp(a, b, n)` | 比較 |
| `memchr(p, c, n)` | バイトを探す |

### 数値への変換 `<stdlib.h>`

| 関数 | 変換 | エラー検出 |
|---|---|---|
| `atoi`・`atol`・`atof` | 文字列 → int・long・double | **できない**（失敗しても 0） |
| `strtol(s, &end, base)`・`strtoll`・`strtoul` | 文字列 → 整数（基数 2〜36、0 で自動判定） | `end` と `errno == ERANGE` |
| `strtod`・`strtof`・`strtold` | 文字列 → 浮動小数点 | 同上 |

```c
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    const char *s = "123abc";
    char *end;
    errno = 0;
    long v = strtol(s, &end, 10);
    if (end == s)            puts("数字がない");
    else if (errno == ERANGE) puts("範囲外");
    else printf("%ld（残り \"%s\"）\n", v, end);   /* 123（残り "abc"） */
}
```

### 探索と整列 `<stdlib.h>`

| 関数 | 働き |
|---|---|
| `qsort(base, n, size, cmp)` | 配列を整列 |
| `bsearch(&key, base, n, size, cmp)` | 整列済み配列を二分探索。見つからないと NULL |

### 乱数・プロセス・環境 `<stdlib.h>`

| 関数 | 働き |
|---|---|
| `rand()`・`srand(seed)` | 0〜`RAND_MAX` の疑似乱数・種の設定 |
| `exit(status)`・`quick_exit`・`_Exit`・`abort` | 終了（atexit で登録した関数を呼ぶ／呼ばない／異常終了） |
| `atexit(func)`・`at_quick_exit` | 終了時に呼ぶ関数を登録 |
| `getenv(name)` | 環境変数 |
| `system(cmd)` | コマンドを実行 |

### 日付と時刻 `<time.h>`

| 関数 | 働き |
|---|---|
| `time(NULL)` | 現在時刻（`time_t`） |
| `clock()` | プログラムが使った CPU 時間（`/ CLOCKS_PER_SEC` で秒） |
| `difftime(t1, t0)` | 差（秒、double） |
| `localtime`・`gmtime` | `time_t` → `struct tm`（地方時・UTC） |
| `mktime` | `struct tm` → `time_t` |
| `strftime(buf, n, "%Y-%m-%d %H:%M:%S", tm)` | 書式付きで文字列に |
| `timespec_get(&ts, TIME_UTC)` | ナノ秒単位の時刻（C11） |

### シグナル・非局所ジャンプ・エラー処理

| ヘッダ | 関数 |
|---|---|
| `<signal.h>` | `signal(SIGINT, handler)`・`raise(sig)` |
| `<setjmp.h>` | `setjmp(env)` で地点を保存、`longjmp(env, v)` でそこへ戻る |
| `<errno.h>`・`<stdio.h>`・`<string.h>` | `errno`・`perror("msg")`・`strerror(errno)` |
| `<assert.h>` | `assert(式)`：偽なら情報を出して abort。`NDEBUG` を定義すると無効 |

### 国際化・マルチバイト

| 分類 | 関数 |
|---|---|
| ロケール | `setlocale(LC_ALL, "")`・`localeconv` |
| マルチバイト ↔ ワイド | `mblen`・`mbtowc`・`wctomb`・`mbstowcs`・`wcstombs`、再開可能版 `mbrtowc`・`wcrtomb` |
| Unicode `<uchar.h>` | `mbrtoc16`・`c16rtomb`・`mbrtoc32`・`c32rtomb` |
| ワイド文字列 `<wchar.h>` | `wcslen`・`wcscpy`・`wcscmp`・`wprintf`・`fgetws` |

---

## 18章 標準ライブラリ関数（よく使う関数の早見表）

本の 18 章は全関数をアルファベット順に解説しています。ここでは**よく使うものを、戻り値と失敗時の値**に絞って並べます。

| 関数 | プロトタイプ | 戻り値（失敗時） |
|---|---|---|
| `fopen` | `FILE *fopen(const char *name, const char *mode)` | FILE ポインタ（NULL） |
| `fclose` | `int fclose(FILE *fp)` | 0（EOF） |
| `fgets` | `char *fgets(char *s, int n, FILE *fp)` | s（終端・エラーで NULL）。改行も入る |
| `fputs` | `int fputs(const char *s, FILE *fp)` | 非負（EOF）。改行は付かない |
| `puts` | `int puts(const char *s)` | 非負（EOF）。**改行を付ける** |
| `fgetc` | `int fgetc(FILE *fp)` | 文字（EOF） |
| `fread` | `size_t fread(void *p, size_t size, size_t n, FILE *fp)` | 読めた要素数 |
| `fwrite` | `size_t fwrite(const void *p, size_t size, size_t n, FILE *fp)` | 書けた要素数 |
| `printf` | `int printf(const char *fmt, ...)` | 出力した文字数（負） |
| `snprintf` | `int snprintf(char *s, size_t n, const char *fmt, ...)` | **書こうとした**文字数（n 以上なら切り詰められた） |
| `scanf` | `int scanf(const char *fmt, ...)` | 代入できた項目数（入力前の失敗で EOF） |
| `sscanf` | `int sscanf(const char *s, const char *fmt, ...)` | 同上 |
| `fseek` | `int fseek(FILE *fp, long off, int whence)` | 0（非 0）。whence は `SEEK_SET`・`SEEK_CUR`・`SEEK_END` |
| `ftell` | `long ftell(FILE *fp)` | 位置（-1L） |
| `malloc` | `void *malloc(size_t size)` | ポインタ（NULL） |
| `realloc` | `void *realloc(void *p, size_t size)` | 新しいポインタ（NULL、元は有効） |
| `strlen` | `size_t strlen(const char *s)` | 長さ |
| `strcmp` | `int strcmp(const char *a, const char *b)` | 負・0・正 |
| `strchr` | `char *strchr(const char *s, int c)` | 見つかった位置（NULL） |
| `strstr` | `char *strstr(const char *s, const char *sub)` | 見つかった位置（NULL） |
| `strtol` | `long strtol(const char *s, char **end, int base)` | 値（範囲外で LONG_MAX/MIN、errno = ERANGE） |
| `qsort` | `void qsort(void *base, size_t n, size_t size, int (*cmp)(const void *, const void *))` | なし |
| `time` | `time_t time(time_t *t)` | 現在時刻（(time_t)-1） |

---

[← 第Ⅰ部 9〜15章](part1_language_2.md) ｜ [目次](README.md) ｜ [次：第Ⅲ部 基本ツール →](part3_tools.md)

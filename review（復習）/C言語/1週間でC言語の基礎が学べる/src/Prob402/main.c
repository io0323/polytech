/* 問題 4-2：絶対値を返す my_abs 関数を作って使う */
#include <stdio.h>

int my_abs(int a);

int main(void) {
    int n;

    printf("整数値を入力:");
    scanf("%d", &n);
    printf("%dの絶対値は%dです。\n", n, my_abs(n));
    return 0;
}

/* 負の数なら符号を反転、0 以上ならそのまま返す */
int my_abs(int a) {
    if (a < 0) {
        return -a;                           /* 例：-(-5) ＝ 5 */
    }
    return a;
}

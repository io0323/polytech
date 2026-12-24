/* 問題 4-1：3 つの整数の合計を add3 関数で求める */
#include <stdio.h>

int add3(int a, int b, int c);               /* プロトタイプ宣言（main より前） */

int main(void) {
    int a, b, c;

    printf("a = ");
    scanf("%d", &a);
    printf("b = ");
    scanf("%d", &b);
    printf("c = ");
    scanf("%d", &c);

    printf("a + b + c = %d\n", add3(a, b, c));
    return 0;
}

/* 引数 3 つの合計を戻り値として返す */
int add3(int a, int b, int c) {
    return a + b + c;
}

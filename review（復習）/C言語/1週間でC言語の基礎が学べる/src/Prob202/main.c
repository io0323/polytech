/* 問題 2-2：2 つの整数の四則演算と余り（0 で割らないようにする） */
#include <stdio.h>

int main(void) {
    int a, b;

    printf("1つ目の数値:");
    scanf("%d", &a);
    printf("2つ目の数値:");
    scanf("%d", &b);

    printf("%d + %d = %d\n", a, b, a + b);
    printf("%d - %d = %d\n", a, b, a - b);
    printf("%d * %d = %d\n", a, b, a * b);

    if (b == 0) {
        /* 0 で割ると実行時エラーになるので、割り算はしない */
        printf("0で割ることはできません\n");
    } else {
        /* int どうしの / は商（小数点以下切り捨て）、% は余り */
        printf("%d / %d = %d 余り %d\n", a, b, a / b, a % b);
    }
    return 0;
}

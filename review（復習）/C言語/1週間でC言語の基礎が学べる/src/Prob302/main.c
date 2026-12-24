/* 問題 3-2：2 つの整数の小さいほうから大きいほうまで 1 ずつ表示する */
#include <stdio.h>

int main(void) {
    int a, b, i;

    printf("数値を入力:");
    scanf("%d", &a);
    printf("数値を入力:");
    scanf("%d", &b);

    /* a のほうが大きければ入れ替えて、必ず a ≦ b にしておく */
    if (a > b) {
        int tmp = a;                   /* a の値を一時的に避難 */
        a = b;
        b = tmp;
    }

    for (i = a; i <= b; i++) {         /* a から b まで（b も含む） */
        printf("%d ", i);
    }
    printf("\n");
    return 0;
}

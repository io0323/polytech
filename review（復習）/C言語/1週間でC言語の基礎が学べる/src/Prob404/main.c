/* main.c：関数の定義はなく、triangle.h を取り込んで呼び出すだけ */
#include <stdio.h>
#include "triangle.h"

int main(void) {
    int num;

    printf("正の整数を入力:");
    scanf("%d", &num);
    if (num > 0) {
        showTriangle(num);
    } else {
        printf("正の数を入力してください。\n");
    }
    return 0;
}

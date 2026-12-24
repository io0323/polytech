/* triangle.c：triangle.h で宣言した関数の定義（中身） */
#include <stdio.h>
#include "triangle.h"                        /* 自作ヘッダは " " で囲む */

void showStars(int n) {
    int i;
    for (i = 0; i < n; i++) {
        printf("★");
    }
    printf("\n");
}

void showTriangle(int n) {
    int i;
    for (i = 1; i <= n; i++) {
        showStars(i);
    }
}

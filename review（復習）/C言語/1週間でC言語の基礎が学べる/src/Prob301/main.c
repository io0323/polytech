/* 問題 3-1：while 文で "Hello C!" を 6 回表示する */
#include <stdio.h>

int main(void) {
    int count = 0;                     /* 表示した回数を数えるカウンタ */

    while (count < 6) {                /* 0,1,2,3,4,5 の 6 回くり返す */
        printf("Hello C!\n");
        count++;                       /* 忘れると無限ループになる */
    }
    return 0;
}

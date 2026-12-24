/* 問題 4-3：1～10 の乱数 2 つの合計を当てるゲーム（judge_add 関数を使う） */
#include <stdio.h>
#include <stdlib.h>                          /* rand, srand */
#include <time.h>                            /* time */

int judge_add(int a, int b, int c);

int main(void) {
    int a, b, input;

    srand((unsigned)time(NULL));             /* 実行ごとに違う乱数にする */
    a = rand() % 10 + 1;                     /* 0～9 に 1 を足して 1～10 */
    b = rand() % 10 + 1;
    printf("問題:%d + %d\n", a, b);

    while (1) {                              /* 正解するまでくり返す */
        printf("答えを入力:");
        if (scanf("%d", &input) != 1) {      /* 数字以外が入力されたら終了 */
            printf("数字を入力してください\n");
            return 1;
        }
        if (judge_add(a, b, input)) {        /* 1（真）なら正解 */
            printf("正解です\n");
            break;                           /* while (1) から抜ける */
        }
        printf("間違いです\n");
    }
    return 0;
}

/* a + b が c と等しければ 1、そうでなければ 0 を返す */
int judge_add(int a, int b, int c) {
    if (a + b == c) {
        return 1;
    }
    return 0;
}

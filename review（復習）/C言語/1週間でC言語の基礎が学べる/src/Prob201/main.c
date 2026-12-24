/* 問題 2-1：半径から円の面積と円周を求める */
#include <stdio.h>

#define PI 3.14                        /* 円周率は 3.14 で計算する */

int main(void) {
    double r;                          /* 半径（小数も入るので double） */

    printf("円の半径を入力:");
    scanf("%lf", &r);                  /* double を読むときは %lf */

    double area   = PI * r * r;        /* 面積 ＝ π × r × r */
    double length = 2 * PI * r;        /* 円周 ＝ 2 × π × r */
    printf("面積:%lf 円周:%lf\n", area, length);
    return 0;
}

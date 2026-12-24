/* 問題 5-1：2 つの文字列をつないで表示する（string.h の関数を使う） */
#include <stdio.h>
#include <string.h>                          /* strcpy, strcat */

int main(void) {
    char s1[256], s2[256];
    char joined[512];                        /* 2 つ分＋'\0' が入る長さにする */

    printf("1つ目の文字列:");
    scanf("%255s", s1);                      /* 最大 255 文字（'\0' の分を残す） */
    printf("2つ目の文字列:");
    scanf("%255s", s2);

    strcpy(joined, s1);                      /* joined ← s1 をコピー */
    strcat(joined, s2);                      /* joined の後ろに s2 を追加 */
    printf("結合した文字列:%s\n", joined);
    return 0;
}

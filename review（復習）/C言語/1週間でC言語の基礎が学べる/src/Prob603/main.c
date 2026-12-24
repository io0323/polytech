/* 問題 6-3：3 次元の 2 点間の距離を構造体 Point3D と関数 distance3D で求める */
#include <stdio.h>
#include <math.h>                            /* sqrt（gcc では -lm が必要） */

typedef struct {
    double x;
    double y;
    double z;                                /* 2 次元版に z を追加した */
} Point3D;

double distance3D(const Point3D *p1, const Point3D *p2);

int main(void) {
    Point3D p1 = { -1.0, 0.0, 2.0 };
    Point3D p2 = { 2.0, 1.0, -1.0 };
    double d = distance3D(&p1, &p2);         /* 構造体の番地を渡す */

    printf("p1(%lf,%lf,%lf),p2(%lf,%lf,%lf)間の距離は%lfです。\n",
           p1.x, p1.y, p1.z, p2.x, p2.y, p2.z, d);
    return 0;
}

/* √(dx² ＋ dy² ＋ dz²) */
double distance3D(const Point3D *p1, const Point3D *p2) {
    double dx = p1->x - p2->x;               /* ポインタからメンバは -> で */
    double dy = p1->y - p2->y;
    double dz = p1->z - p2->z;
    return sqrt(dx * dx + dy * dy + dz * dz);
}

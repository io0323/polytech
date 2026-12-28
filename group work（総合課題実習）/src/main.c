/* main.c : 完成済み（変更しない）。実機の入口 */
/* 実機では main から戻る先がないので、戻り値は void にする */
#include "functions.h"

void main(void)
{
    hw_init();
    stage_init();
    app_init();
    for (;;) {
        app_tick();
        wait_tick();
    }
}

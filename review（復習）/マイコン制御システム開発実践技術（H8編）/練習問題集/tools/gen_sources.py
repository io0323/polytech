"""練習問題集：コピペ用の完全なソース（src/*.asm）とソース集（07_sources.md）を生成する。
使い方: python3 tools/gen_sources.py
"""
import os

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "src")
os.makedirs(SRC, exist_ok=True)

EQUS = {
    "TCSRWD": ("h'ffc0", "WDT コントロール／ステータスレジスタ"),
    "PCR1": ("h'ffe4", "ポート 1 の向き（1＝出力）"),
    "PCR5": ("h'ffe8", "ポート 5 の向き"),
    "PCR6": ("h'ffe9", "ポート 6 の向き"),
    "PCR7": ("h'ffea", "ポート 7 の向き"),
    "PDR1": ("h'ffd4", "ポート 1 のデータ（外付け LED0〜2・4〜7）"),
    "PDR5": ("h'ffd8", "ポート 5 のデータ（外付け SW0〜5）"),
    "PDR6": ("h'ffd9", "ポート 6 のデータ（内蔵 LED・SW6・SW7）"),
    "PDR7": ("h'ffda", "ポート 7 のデータ（外付け LED3 ＝ P70）"),
    "PMR5": ("h'ffe1", "ポート 5 の機能選択（bit0：P50 を WKP0 に）"),
    "IEGR2": ("h'fff3", "WKP のエッジ選択（bit0：0＝立下り、1＝立上り）"),
    "IENR1": ("h'fff4", "割込み許可（bit5：IENWP）"),
    "IWPR": ("h'fff8", "WKP 割込み要求フラグ（bit0：IWPF0）"),
}
TIME_CNT = "TIME_CNT .equ    d'750000       ; 待ちループの回数（約 0.5 秒の目安）"

WDT_STOP = """        mov.b   #h'92,r0l       ; WDT を止める（同じ値を 2 回書く）
        mov.b   r0l,@TCSRWD     ; 1 回目：TCSRWE＝1（書込み許可）
        mov.b   r0l,@TCSRWD     ; 2 回目：WDON＝0（停止）"""

INIT_LED6 = """        mov.b   #h'11,r0l       ; P64（緑）・P60（橙）を出力に
        mov.b   r0l,@PCR6
        mov.b   #h'11,r0l       ; 最初は両方消灯
        mov.b   r0l,@PDR6"""

INIT_SW5 = """        mov.b   #h'00,r0l       ; ポート 5 はすべて入力（外付け SW）
        mov.b   r0l,@PCR5"""

INIT_LED8 = """        mov.b   #h'f7,r0l       ; P17〜P14・P12〜P10 を出力に（P13 はない）
        mov.b   r0l,@PCR1
        mov.b   #h'01,r0l       ; P70（LED3）を出力に
        mov.b   r0l,@PCR7
        mov.b   #h'00,r0l       ; 最初は全消灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON"""

TIMER = """; ---- timer：約 0.5 秒待つ（ER0 は保存・復帰する） ----
timer:  push.l  er0
        mov.l   #TIME_CNT,er0
T1:     dec.l   #1,er0
        nop
        bne     T1
        pop.l   er0
        rts"""

LED8_ON = """; ---- LED8_ON：LED8_DATA（点灯＝1）を外付け LED0〜7 に表示 ----
LED8_ON:
        push.l  er0
        mov.b   @LED8_DATA,r0l
        not.b   r0l             ; 負論理にする（点灯＝0）
        mov.b   r0l,@PDR1       ; LED0〜2・4〜7（bit3 は端子なし）
        shlr.b  r0l
        shlr.b  r0l
        shlr.b  r0l             ; bit3 を bit0 へ
        mov.b   r0l,@PDR7       ; LED3（P70）
        pop.l   er0
        rts"""

SW8_READ = """; ---- SW8_READ：SW0〜7 を 1 バイトにまとめて R0L と SW8_DATA へ（押下＝1） ----
SW8_READ:
        push.l  er1
        mov.b   @PDR5,r0l
        and.b   #h'3f,r0l       ; SW5〜SW0（P55〜P50）
        mov.b   @PDR6,r1l
        and.b   #h'c0,r1l       ; SW7・SW6（P67・P66）
        or.b    r1l,r0l         ; 負論理のまま 1 バイトに
        not.b   r0l             ; 押下＝1 にする
        mov.b   r0l,@SW8_DATA
        pop.l   er1
        rts"""


def program(name, title, equs, main, subs=(), ram=(), extra_vect="", reset_body=None, timer=False, comment=""):
    out = [f"; {name}", f"; {title}"]
    if comment:
        out += ["; " + c if c else ";" for c in comment.strip("\n").split("\n")]
    out += [";", "        .cpu     300hn", ""]
    if equs:
        out.append("; ---- I/O レジスタの番地 ----")
        for e in equs:
            v, d = EQUS[e]
            out.append(f"{e:<8} .equ    {v:<14} ; {d}")
        out.append("")
    if timer:
        out += [TIME_CNT, ""]
    out += ["        .section $vect0,data,locate=h'0000",
            "        .data.w  _PowerON_Reset    ; リセットベクタ", ""]
    if extra_vect:
        out += [extra_vect, ""]
    out += ["        .section PResetPRG,code,locate=h'0400", "",
            "CCR_Init .equ    b'10000000",
            "_PowerON_Reset:"]
    if reset_body:
        out.append(reset_body)
    else:
        out += ["        mov.l    #h'ff80,sp",
                "        ldc.b    #CCR_Init,ccr",
                "        jsr      @_main"]
    out += ["", "_loop:", "        bra      _loop    ; BRAnch", "",
            "        .section P,code,locate=h'0800", "_main:", main.strip("\n"), ""]
    for s in subs:
        out += [s.strip("\n"), ""]
    if ram:
        out += ["; ---- RAM の変数（ユーザ RAM の先頭） ----",
                "        .section B,data,locate=h'fb80"]
        for r, d in ram:
            out += [f"{r}:", f"        .res.b  1               ; {d}"]
        out.append("")
    out.append("        .end")
    return "\n".join(out) + "\n"


P = []  # (problem ids, filename, title, text)


def add(ids, name, title, **kw):
    P.append((ids, name, title, program(name, title, **kw)))


# ======================================================================
add("基本形・1-D", "asm01_base.asm", "基本形（リセットベクタ → _PowerON_Reset → _main → _loop）",
    equs=[], main="""        rts""")

add("1-B", "ex1B_er0.asm", "問題 1-B：ER0・E0・R0H・R0L（シミュレータで確認）", equs=[], main="""
        mov.l   #h'12345678,er0 ; ER0 = 12345678（E0=1234、R0H=56、R0L=78）
        mov.b   #h'ab,r0h       ; R0H だけ変える → ER0 = 1234AB78
        rts""")

add("1-C", "ex1C_endian.asm", "問題 1-C：ビッグエンディアンと .B・.W・.L（シミュレータで確認）", equs=[], main="""
        mov.l   #h'12345678,er0
        mov.l   er0,@h'fb80     ; FB80〜FB83 に 12 34 56 78
        mov.b   @h'fb80,r1l     ; .B → R1L = 12
        mov.w   @h'fb80,r2      ; .W → R2  = 1234
        mov.l   @h'fb80,er3     ; .L → ER3 = 12345678
        rts""")

P.append(("1-E", "ex1E_error.asm", "問題 1-E：わざとビルドエラーを出す（実機へ転送しない）",
          program("ex1E_error.asm", "問題 1-E：わざとビルドエラーを出す（実機へ転送しない）", equs=[], main="        rts")
          .replace("        bra      _loop    ; BRAnch", "        bra      _loopx   ; ← 存在しないラベル（確認後 _loop に戻す）")))

add("1-F", "ex1F_r0l.asm", "問題 1-F：RTS のあとも R0L は残る（シミュレータで確認）", equs=[], main="""
        mov.b   #h'5a,r0l       ; 追加した行：R0L = 5A
        rts                     ; 戻ったあとも R0L = 5A のまま""")

add("1-G", "ex1G_copy.asm", "問題 1-G：MOV は値のコピー（シミュレータで確認）", equs=[], main="""
        mov.b   #h'01,r0l       ; R0L = 01
        mov.b   r0l,r1l         ; R1L = 01（コピー）
        mov.b   #h'02,r0l       ; R0L = 02（R1L は 01 のまま）
        rts""")

# ---------------------------------------------------------------- 2
add("2-B", "ex2B_led6.asm", "問題 2-B：内蔵 LED を「橙だけ」「緑だけ」と交互に点灯", equs=["TCSRWD", "PCR6", "PDR6"], timer=True,
    main=WDT_STOP + "\n" + INIT_LED6 + """
loop:   mov.b   #h'10,r0l       ; 橙だけ点灯（bit0＝0、bit4＝1）
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'01,r0l       ; 緑だけ点灯（bit4＝0、bit0＝1）
        mov.b   r0l,@PDR6
        jsr     @timer
        bra     loop""", subs=[TIMER])

add("2-D", "ex2D_led_seq.asm", "問題 2-D：PDR6 に 11・10・01・00 を順に書く（ステップ実行で 1 つずつ確認）",
    equs=["TCSRWD", "PCR6", "PDR6"], timer=True,
    main=WDT_STOP + "\n" + INIT_LED6 + """
loop:   mov.b   #h'11,r0l       ; 両方消灯
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'10,r0l       ; 橙だけ
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'01,r0l       ; 緑だけ
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   #h'00,r0l       ; 両方点灯
        mov.b   r0l,@PDR6
        jsr     @timer
        bra     loop""", subs=[TIMER])

add("2-E", "ex2E_blink.asm", "問題 2-E：点灯待ちだけ 2 倍（点灯 2t・消灯 t、周期 3t）", equs=["TCSRWD", "PCR6", "PDR6"],
    main="""TIME_OFF .equ   d'750000        ; 消灯待ち t
TIME_ON  .equ   d'1500000       ; 点灯待ち 2t（元は TIME_OFF と同じ値）
""" + WDT_STOP + "\n" + INIT_LED6 + """
loop:   mov.b   #h'11,r0l       ; 両方消灯
        mov.b   r0l,@PDR6
        mov.l   #TIME_OFF,er0   ; 消灯待ち（T1 の前）
T1:     dec.l   #1,er0
        nop
        bne     T1
        mov.b   #h'00,r0l       ; 両方点灯
        mov.b   r0l,@PDR6
        mov.l   #TIME_ON,er0    ; 点灯待ち（T2 の前）← ここだけ 2 倍
T2:     dec.l   #1,er0
        nop
        bne     T2
        bra     loop""")

add("2-F", "ex2F_stack.asm", "問題 2-F：BSR・PUSH.L・POP.L・RTS と SP（シミュレータで確認）", equs=[],
    comment="SP＝H'FF80 の状態で BSR を実行するため、リセット処理の中で試す。\n戻り番地は実際の番地になる（問題の H'0810 は仮の値）。",
    reset_body="""        mov.l    #h'ff80,sp      ; SP = FF80
        ldc.b    #CCR_Init,ccr
        mov.l    #h'12345678,er0
        bsr      sub             ; BSR 直後  SP = FF7E（戻り番地 2 バイト）
        jsr      @_main""",
    main="        rts",
    subs=["""; ---- sub：ER0 を積んで戻す ----
sub:    push.l  er0             ; PUSH.L 直後 SP = FF7A（FF7A〜FF7D に 12 34 56 78）
        pop.l   er0             ; POP.L 直後  SP = FF7E
        rts                     ; RTS 直後    SP = FF80"""])

add("2-G", "ex2G_timer_nopush.asm", "問題 2-G：timer から PUSH・POP を除くと R0L が壊れる（シミュレータで確認）",
    equs=["TCSRWD", "PCR6", "PDR6"], timer=True,
    main=WDT_STOP + "\n" + INIT_LED6 + """
        mov.b   #h'10,r0l       ; 橙だけ点灯の値
        mov.b   r0l,@PDR6
        jsr     @timer_np       ; PUSH・POP なしの timer
        mov.b   r0l,@PDR6       ; R0L は 00 になっている → 両方点灯してしまう
        rts""",
    subs=["""; ---- timer_np：PUSH・POP を除いた timer（比較用） ----
timer_np:
        mov.l   #TIME_CNT,er0
T1:     dec.l   #1,er0
        nop
        bne     T1              ; 抜けるのは ER0 = 0 のとき
        rts"""])

# ---------------------------------------------------------------- 3
SW_EQ = ["TCSRWD", "PCR5", "PCR6", "PDR5", "PDR6"]
add("3-B", "ex3B_sw01.asm", "問題 3-B：SW0 → 橙、SW4 → 緑（押すと点灯）", equs=SW_EQ,
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
loop:   mov.b   @PDR5,r0l       ; SW を読む（押下＝0）
        and.b   #h'11,r0l       ; SW4（bit4）と SW0（bit0）だけ残す
        mov.b   r0l,@PDR6       ; LED も負論理なので、そのまま書けば押した SW の LED が点く
        bra     loop""")

add("3-C", "ex3C_sw4.asm", "問題 3-C：SW4 が ON なら両方点灯、OFF なら両方消灯（SW0 は無視）", equs=SW_EQ,
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
loop:   mov.b   @PDR5,r0l
        and.b   #h'10,r0l       ; SW4（bit4）だけ残す
        cmp.b   #h'00,r0l       ; SW4 が ON（0）か？
        beq     on
        mov.b   #h'11,r0l       ; SW4 OFF → 両方消灯
        mov.b   r0l,@PDR6
        bra     loop
on:     mov.b   #h'00,r0l       ; SW4 ON → 両方点灯
        mov.b   r0l,@PDR6
        bra     loop""")

add("3-D", "ex3D_both.asm", "問題 3-D：SW0 と SW4 を両方押したときだけ 2 灯点灯", equs=SW_EQ,
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
loop:   mov.b   @PDR5,r0l
        and.b   #h'11,r0l       ; bit4 と bit0 を残す
        cmp.b   #h'00,r0l       ; 両方 ON（両方 0）か？
        beq     on
        mov.b   #h'11,r0l       ; それ以外 → 両方消灯
        mov.b   r0l,@PDR6
        bra     loop
on:     mov.b   #h'00,r0l       ; 両方 ON → 2 灯点灯
        mov.b   r0l,@PDR6
        bra     loop""")

add("3-E", "ex3E_both_off.asm", "問題 3-E：単独押下はそのまま点灯、両方 ON のときは消灯を優先", equs=SW_EQ,
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
loop:   mov.b   @PDR5,r0l
        and.b   #h'11,r0l
        cmp.b   #h'00,r0l       ; 追加：両方 ON か？
        beq     alloff          ; 追加：両方 ON なら消灯へ
        mov.b   r0l,@PDR6       ; 既存：単独押下はそのまま反映
        bra     loop
alloff: mov.b   #h'11,r0l       ; 追加：両方消灯
        mov.b   r0l,@PDR6
        bra     loop""")

add("3-F", "ex3F_sw04.asm", "問題 3-F：SW0 で点滅開始、SW4 で停止（SW4 は timer 2 回ごとに 1 回だけ読む）",
    equs=SW_EQ, timer=True,
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
loop:   mov.b   #h'11,r0l       ; 消灯して待つ
        mov.b   r0l,@PDR6
wait0:  mov.b   @PDR5,r0l
        and.b   #h'01,r0l       ; SW0（bit0）
        bne     wait0           ; 押されるまで待つ
blink:  mov.b   #h'00,r0l       ; 点灯
        mov.b   r0l,@PDR6
        jsr     @timer          ; 点灯待ち（この間 SW4 は見ていない）
        mov.b   #h'11,r0l       ; 消灯
        mov.b   r0l,@PDR6
        jsr     @timer          ; 消灯待ち（この間 SW4 は見ていない）
        mov.b   @PDR5,r0l       ; ← SW4 を読むのはここだけ
        and.b   #h'10,r0l
        bne     blink           ; SW4 OFF → 点滅を続ける
        bra     loop            ; SW4 ON → 停止""", subs=[TIMER])

add("3-G", "ex3G_xor.asm", "問題 3-G：SW0 と SW4 のどちらか一方だけ押したとき両灯点灯（XOR）", equs=SW_EQ,
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
loop:   mov.b   @PDR5,r0l
        and.b   #h'11,r0l
        cmp.b   #h'01,r0l       ; SW4 だけ ON（bit4＝0、bit0＝1）
        beq     on
        cmp.b   #h'10,r0l       ; SW0 だけ ON（bit4＝1、bit0＝0）
        beq     on
        mov.b   #h'11,r0l       ; それ以外 → 消灯
        mov.b   r0l,@PDR6
        bra     loop
on:     mov.b   #h'00,r0l       ; どちらか一方だけ → 両灯点灯
        mov.b   r0l,@PDR6
        bra     loop""")

# ---------------------------------------------------------------- 4
LED_EQ = ["TCSRWD", "PCR1", "PCR7", "PDR1", "PDR7"]
LED_OUTN = """; ---- LED_OUTN：R0L の負論理の値をそのまま LED0〜7 に出す ----
LED_OUTN:
        push.l  er0
        mov.b   r0l,@PDR1       ; LED0〜2・4〜7
        shlr.b  r0l
        shlr.b  r0l
        shlr.b  r0l             ; bit3 を bit0 へ
        mov.b   r0l,@PDR7       ; LED3（P70）
        pop.l   er0
        rts"""
add("4-B", "ex4B_shift.asm", "問題 4-B：LED5・LED4 から始めて 0 のビットを左へ移動（CF → 9F → 3F → 7F）",
    equs=LED_EQ, timer=True,
    main=WDT_STOP + """
        mov.b   #h'f7,r0l       ; P17〜P14・P12〜P10 を出力に
        mov.b   r0l,@PCR1
        mov.b   #h'01,r0l       ; P70 を出力に
        mov.b   r0l,@PCR7
        mov.b   #h'cf,r0l       ; 初期値：bit5・bit4 を 0（LED5・LED4 点灯）
shift:  jsr     @LED_OUTN       ; 書込み：CF → 9F → 3F → 7F
        jsr     @timer
        shll.b  r0l             ; 左へシフト（bit0 に 0 が入る）
        or.b    #h'01,r0l       ; bit0 を 1 に戻す
        cmp.b   #h'ff,r0l       ; 全部 1（全消灯）になったら終了
        bne     shift
        rts                     ; FF は書かずに終了（最後の 7F の表示が残る）""", subs=[LED_OUTN, TIMER])

add("4-C・4-D・4-E", "ex4D_mask.asm", "問題 4-C・4-D・4-E：論理マスクを LED8_ON で表示（PDR1・PDR7）",
    equs=LED_EQ,
    comment="4-D：H'A5（LED0・2・5・7）→ PDR1＝5A、PDR7＝0B\n4-C：H'08（LED3 だけ）に変えると → PDR1＝F7、PDR7＝1E\n4-E：LED8_ON の前後で ER0 が変わらないことをシミュレータで確認",
    main=WDT_STOP + "\n" + INIT_LED8 + """
        mov.l   #h'12345678,er0 ; 4-E：呼ぶ前の ER0（目印）
        mov.b   #h'a5,r1l       ; 4-D：LED0・2・5・7（4-C は #h'08）
        mov.b   r1l,@LED8_DATA
        jsr     @LED8_ON        ; 戻ったあとも ER0 = 12345678
        rts""", subs=[LED8_ON], ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）")])

add("4-F", "ex4F_timedata.asm", "問題 4-F：TIME_DATA＝0 だと 256 回待つ（シミュレータで R1L を確認）",
    equs=LED_EQ, timer=True,
    main=WDT_STOP + "\n" + INIT_LED8 + """
        mov.b   #h'00,r0l       ; TIME_DATA = 0
        mov.b   r0l,@TIME_DATA
        mov.b   #h'ff,r0l       ; 全点灯して待つ
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @wait_n         ; 0 回ではなく 256 回分待つ
        mov.b   #h'00,r0l       ; 全消灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        rts""",
    subs=["""; ---- wait_n：timer を TIME_DATA 回くり返す（判定はループの最後） ----
wait_n: push.l  er1
        mov.b   @TIME_DATA,r1l
TW:     jsr     @timer          ; まず 1 回待つ
        dec.b   r1l             ; 00 → FF（0 にならない）
        bne     TW
        pop.l   er1
        rts""", LED8_ON, TIMER],
    ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）"), ("TIME_DATA", "待つ回数")])

add("4-G", "ex4G_skip.asm", "問題 4-G：LED0 → 2 → 4 → 6 → LED0 をくり返す（SHLL.B を 2 回）",
    equs=LED_EQ, timer=True,
    main=WDT_STOP + "\n" + INIT_LED8 + """
        mov.b   #h'01,r0l       ; 最初は LED0
        mov.b   r0l,@PAT
main1:  mov.b   @PAT,r0l        ; RAM の論理マスク
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON        ; 表示
        jsr     @timer
        mov.b   @PAT,r0l
        shll.b  r0l
        shll.b  r0l             ; 追加：もう 1 回シフト（2 つ飛ばし）
        cmp.b   #h'00,r0l       ; 端を越えて 0 になったか（RAM の値 00 は表示しない）
        bne     save
        mov.b   #h'01,r0l       ; LED0 に戻す
save:   mov.b   r0l,@PAT
        bra     main1""", subs=[LED8_ON, TIMER],
    ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）"), ("PAT", "表示中のパターン")])

# ---------------------------------------------------------------- 5
ALL_EQ = ["TCSRWD", "PCR1", "PCR5", "PCR6", "PCR7", "PDR1", "PDR5", "PDR6", "PDR7"]
INIT_SW6 = """        mov.b   #h'00,r0l       ; ポート 5 は入力（SW0〜5）
        mov.b   r0l,@PCR5
        mov.b   #h'00,r0l       ; ポート 6 は入力（SW6・SW7。内蔵 LED は使わない）
        mov.b   r0l,@PCR6"""

add("5-B", "ex5B_dir.asm", "問題 5-B：右へ移動中に SW4 だけ ON → 左へ、左へ移動中に SW0 だけ ON → 右へ",
    equs=["TCSRWD", "PCR1", "PCR5", "PCR7", "PDR1", "PDR5", "PDR7"], timer=True,
    main=WDT_STOP + "\n" + INIT_LED8 + "\n" + INIT_SW5 + """
        mov.b   #h'80,r0l       ; LED7 から右（LED0 の方向）へ
        mov.b   r0l,@PAT
r_loop: mov.b   @PAT,r0l
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        mov.b   @PDR5,r1l
        and.b   #h'11,r1l
        cmp.b   #h'01,r1l       ; SW4 だけ ON か？
        beq     l_loop          ; → 左移動へ
        mov.b   @PAT,r0l
        shlr.b  r0l             ; 右へ 1 つ
        bne     r_save
        mov.b   #h'80,r0l       ; 右端を越えたら LED7 へ
r_save: mov.b   r0l,@PAT
        bra     r_loop
l_loop: mov.b   @PAT,r0l
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        mov.b   @PDR5,r1l
        and.b   #h'11,r1l
        cmp.b   #h'10,r1l       ; SW0 だけ ON か？（SW4 を押し続けても反応しない）
        beq     r_loop          ; → 右移動へ
        mov.b   @PAT,r0l
        shll.b  r0l             ; 左へ 1 つ
        bne     l_save
        mov.b   #h'01,r0l       ; 左端を越えたら LED0 へ
l_save: mov.b   r0l,@PAT
        bra     l_loop""", subs=[LED8_ON, TIMER],
    ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）"), ("PAT", "表示中のパターン")])

add("5-C・5-E・5-F", "ex5CF_sw8.asm", "問題 5-C・5-E・5-F：SW8_DATA で判定、SW7 で交互 4 灯（BRA で必ず戻る）",
    equs=ALL_EQ,
    comment="SW0 だけ → 全点灯、SW7 だけ → LED0・2・4・6（5-F。元は H'00＝消灯）\n5-C：表示後は BEQ ではなく BRA で戻る\n5-E：SW8_READ が PDR5・PDR6 を 1 バイトにまとめる",
    main=WDT_STOP + "\n" + INIT_LED8 + "\n" + INIT_SW6 + """
loop:   jsr     @SW8_READ       ; R0L = SW8_DATA（押下＝1）
        cmp.b   #h'01,r0l       ; SW0 だけ
        beq     pat0
        cmp.b   #h'80,r0l       ; SW7 だけ
        beq     pat7
        bra     loop
pat0:   mov.b   #h'ff,r0l       ; 全点灯
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        bra     loop
pat7:   mov.b   #h'55,r0l       ; 5-F：LED0・2・4・6（元は #h'00）
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        bra     loop            ; 5-C：BEQ loop ではなく BRA loop""",
    subs=[SW8_READ, LED8_ON],
    ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）"), ("SW8_DATA", "SW0〜7（押下＝1）")])

SW_ACTS = "\n".join(f"""sw{n}:    mov.b   #h'{1 << n:02x},r0l       ; SW{n} → LED{n}
        bra     show""" for n in range(8))
add("5-D", "ex5D_sw02_like.asm", "問題 5-D（ポートごとに判定する版）：先に見つかった SW を優先",
    equs=ALL_EQ,
    comment="押した SW と同じ番号の LED を 1 つ点灯する。\nSW0 と SW6 を同時に押すと、先に調べる PDR5 で SW0 が見つかり LED0 が点灯する。",
    main=WDT_STOP + "\n" + INIT_LED8 + "\n" + INIT_SW6 + """
loop:   mov.b   @PDR5,r1l       ; 先にポート 5（SW0〜5）を調べる
        btst    #0,r1l          ; bit が 0（押下）なら Z＝1
        beq     sw0
        btst    #1,r1l
        beq     sw1
        btst    #2,r1l
        beq     sw2
        btst    #3,r1l
        beq     sw3
        btst    #4,r1l
        beq     sw4
        btst    #5,r1l
        beq     sw5
        mov.b   @PDR6,r1l       ; 見つからなければポート 6（SW6・7）
        btst    #6,r1l
        beq     sw6
        btst    #7,r1l
        beq     sw7
        bra     loop
""" + SW_ACTS + """
show:   mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        bra     loop""", subs=[LED8_ON], ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）")])

add("5-D", "ex5D_sw03_like.asm", "問題 5-D（1 バイトにまとめて判定する版）：1 個だけ押したときだけ反応",
    equs=ALL_EQ,
    comment="押した SW と同じ番号の LED を 1 つ点灯する。\nSW0 と SW6 を同時に押すと SW8_DATA＝41 となり、どれとも一致しないので何もしない。",
    main=WDT_STOP + "\n" + INIT_LED8 + "\n" + INIT_SW6 + """
loop:   jsr     @SW8_READ       ; R0L = SW8_DATA（押下＝1）
        cmp.b   #h'01,r0l
        beq     show
        cmp.b   #h'02,r0l
        beq     show
        cmp.b   #h'04,r0l
        beq     show
        cmp.b   #h'08,r0l
        beq     show
        cmp.b   #h'10,r0l
        beq     show
        cmp.b   #h'20,r0l
        beq     show
        cmp.b   #h'40,r0l
        beq     show
        cmp.b   #h'80,r0l
        beq     show
        bra     loop            ; 0 個・2 個以上の押下は何もしない
show:   mov.b   r0l,@LED8_DATA  ; 1 個だけ → その番号の LED を点灯
        jsr     @LED8_ON
        bra     loop""", subs=[SW8_READ, LED8_ON],
    ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）"), ("SW8_DATA", "SW0〜7（押下＝1）")])

add("5-G", "ex5G_patterns.asm", "問題 5-G：SW3 → F0／0F の交互、SW4 → 1 灯ずつ移動（離しても続く）",
    equs=ALL_EQ, timer=True,
    comment="SW は 1 周の表示が終わってメインに戻ったときだけ読む（表示の途中では読まない）。",
    main=WDT_STOP + "\n" + INIT_LED8 + "\n" + INIT_SW6 + """
        mov.b   #h'00,r0l       ; まだ何も選んでいない
        mov.b   r0l,@SEL
loop:   jsr     @SW8_READ       ; ← SW を読むのはここだけ
        cmp.b   #h'08,r0l       ; SW3 だけ
        bne     chk4
        mov.b   #h'03,r1l
        mov.b   r1l,@SEL
chk4:   cmp.b   #h'10,r0l       ; SW4 だけ
        bne     run
        mov.b   #h'04,r1l
        mov.b   r1l,@SEL
run:    mov.b   @SEL,r1l        ; 選ばれているパターンを 1 周表示
        cmp.b   #h'03,r1l
        beq     run3
        cmp.b   #h'04,r1l
        beq     run4
        bra     loop
run3:   jsr     @PAT03
        bra     loop
run4:   jsr     @PAT04
        bra     loop""",
    subs=["""; ---- PAT03：F0 → 0F（1 周 2 コマ） ----
PAT03:  push.l  er0
        mov.b   #h'f0,r0l
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        mov.b   #h'0f,r0l
        mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        pop.l   er0
        rts""", """; ---- PAT04（single）：01 → 02 → … → 80（1 周 8 コマ。途中で SW は読まない） ----
PAT04:  push.l  er0
        mov.b   #h'01,r0l
P4L:    mov.b   r0l,@LED8_DATA
        jsr     @LED8_ON
        jsr     @timer
        shll.b  r0l
        bne     P4L             ; 80 の次に 00 になったら 1 周終わり
        pop.l   er0
        rts""", SW8_READ, LED8_ON, TIMER],
    ram=[("LED8_DATA", "LED の論理マスク（点灯＝1）"), ("SW8_DATA", "SW0〜7（押下＝1）"), ("SEL", "選んだパターン（3 か 4）")])

# ---------------------------------------------------------------- 6
add("6-A〜6-E", "ex6_wkp.asm", "問題 6-A〜6-E：SW0 を離すたびに WKP 割込みで緑 LED を切り替える（橙はメインで点滅）",
    equs=["TCSRWD", "PCR5", "PCR6", "PDR6", "PMR5", "IEGR2", "IENR1", "IWPR"], timer=True,
    comment="6-A：H'0024 に wkp の番地を置く\n6-B：IEGR2 bit0＝1 → 立上り（SW0 を離したとき）\n6-C：PMR5 bit0＝1、IENR1＝H'20、CCR の I＝0\n6-D・6-E：wkp の PUSH.L／POP.L を外すと、戻ったあと ER0 が壊れる",
    extra_vect="""        .section $vect18,data,locate=h'0024
        .data.w  wkp               ; WKP 割込みのベクタ（6-A）""",
    main=WDT_STOP + "\n" + INIT_LED6 + "\n" + INIT_SW5 + """
        mov.b   #h'10,r0l       ; 緑の状態：消灯（bit4＝1）
        mov.b   r0l,@G_STATE
        mov.b   #h'01,r0l       ; 6-C：P50 を WKP0 端子に
        mov.b   r0l,@PMR5
        mov.b   #h'01,r0l       ; 6-B：WKP0 は立上り（SW0 を離したとき）
        mov.b   r0l,@IEGR2
        bclr    #0,@IWPR:8      ; 設定中に立ったフラグを消す
        mov.b   #h'20,r0l       ; 6-C：IENWP＝1（WKP 割込みを許可）
        mov.b   r0l,@IENR1
        andc    #h'7f,ccr       ; 6-C：I＝0（CPU が割込みを受け付ける）
loop:   mov.b   @G_STATE,r0l    ; 橙点灯（bit0＝0）＋緑の状態
        mov.b   r0l,@PDR6
        jsr     @timer
        mov.b   @G_STATE,r0l
        or.b    #h'01,r0l       ; 橙消灯（bit0＝1）＋緑の状態
        mov.b   r0l,@PDR6
        jsr     @timer
        bra     loop""",
    subs=["""; ---- wkp：WKP 割込み処理（SW0 を離すたびに緑を反転） ----
wkp:    push.l  er0             ; 6-E：入った直後に保存
        bclr    #0,@IWPR:8      ; 要求フラグを消す（消さないと戻るたびに再び割込み）
        mov.b   @G_STATE,r0l
        xor.b   #h'10,r0l       ; 緑の点灯／消灯を反転
        mov.b   r0l,@G_STATE
        mov.b   #h'20,r0l
        mov.b   r0l,@IENR1      ; IENR1 へ H'20（6-D：ここで R0L＝20 になる）
        pop.l   er0             ; 6-E：RTE の直前に復帰
        rte""", TIMER],
    ram=[("G_STATE", "緑 LED の状態（bit4：0＝点灯、1＝消灯）")])


# ======================================================================
def write_all():
    for ids, name, title, text in P:
        with open(os.path.join(SRC, name), "w", encoding="utf-8") as f:
            f.write(text)
    md = ["# ソース集（コピペ用の完全なプログラム）", "",
          "[目次](README.md)", "",
          "練習問題の解答で使うプログラムを、**そのまま HEW に貼り付けてビルドできる完全な形**でまとめました。",
          "同じ内容のファイルが [src/](src/) フォルダにもあります（ファイル名は各見出しのとおり）。", "",
          "> **使い方**",
          "> 1. HEW で新規ファイルを作り、見出しのファイル名（.asm）で保存する。",
          "> 2. 下のコードブロック右上のコピーボタンでコピーし、貼り付けて保存する。",
          "> 3. 前の .asm をプロジェクトから外し、このファイルだけをプロジェクトに追加してビルドする（1 プロジェクトに 1 本）。",
          "> 4. 「シミュレータで確認」と書いたものは実機に転送しない。実機で動かすものは、確認済みの回路だけで使う。", "",
          "> **このソースの前提**",
          "> - 問題用紙に配布プログラムが載っていないため、各問題の解答に書いた「想定するプログラムの動き」に合わせて新しく書いたものです。配布プログラムとはラベル名や細部が違います。",
          "> - 待ち時間 `TIME_CNT`（d'750000）は 12 MHz で約 0.5 秒の目安です。速さを変えたいときはこの値を変えます。シミュレータで長い待ちを飛ばすときは、ブレークポイントを使います。",
          "> - 外付け LED・SW は負論理、内蔵 LED は橙 ＝ P60・緑 ＝ P64 です。外付け SW はプルアップ抵抗つきの回路を前提にしています。",
          "> - 出力値（PDR1・PDR6・PDR7 など）は簡易シミュレータで確認済みですが、HEW のアセンブラでのビルドはまだ確認していません。エラーが出たら、表示された行と命令の書き方を確認してください。",
          "> - RAM の変数はユーザ RAM の先頭（H'FB80〜）に置いています。E8a が使う領域（H'F780〜H'FB7F など）とは重なりません。", "",
          "## 一覧", "", "| 問題 | ファイル | 内容 | 確認方法 |", "|---|---|---|---|"]
    for ids, name, title, _ in P:
        how = "シミュレータ" if ("シミュレータ" in title or name in ("asm01_base.asm",)) else ("ビルドのみ" if "ビルドエラー" in title else "実機（確認済みの回路）")
        desc = title.split("：", 1)[-1]
        md.append(f"| {ids} | [{name}](#{name.replace('.', '').lower()}) | {desc} | {how} |")
    md.append("")
    for ids, name, title, text in P:
        md += [f"## {name}", "", f"**{ids}**　{title.split('：', 1)[-1]}", "", "```asm", text.rstrip("\n"), "```", "",
               "[一覧へ戻る](#一覧)", ""]
    md += ["---", "", "[目次](README.md)", ""]
    with open(os.path.join(ROOT, "07_sources.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"{len(P)} sources")


if __name__ == "__main__":
    write_all()

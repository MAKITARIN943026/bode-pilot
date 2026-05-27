import math
import matplotlib.pyplot as plt
import numpy as np

# 完美的啟動宣告區塊
print("=" * 70)
print("電子電路頻率響應分析器 (Bode Plot Analyzer)")
print("Copyright (C) 2026 makitarin")
print("Licensed under GNU GPLv3 or later.")
print("Project Link: https://github.com/MAKITARIN943026/bode-pilot")
print("=" * 70)
print()

# ==========================================
# 1. 使用者輸入電路參數
# ==========================================
Rs = float(input("信號源內阻 Rs (ohm) [電路圖為 600]: "))
R1 = float(input("偏壓電阻 R1 (ohm) [電路圖為 68000]: "))
R2 = float(input("偏壓電阻 R2 (ohm) [電路圖為 22000]: "))
RC = float(input("集極電阻 RC (ohm) [電路圖為 39000]: "))
RE1 = float(input("射極電阻 RE1 (ohm) [電路圖為 33]: "))
RE2 = float(input("射極電阻 RE2 (ohm) [電路圖為 1500]: "))
RL = float(input("負載電阻 RL (ohm) [電路圖為 5600]: "))

C1_uf = float(input("輸入電容 C1 (uF) [電路圖為 0.1]: "))
C2_uf = float(input("旁路電容 C2 (uF) [電路圖為 100]: "))
C3_uf = float(input("輸出電容 C3 (uF) [電路圖為 0.33]: "))

beta = float(input("電晶體 Beta (放大倍率) [題目給 200]: "))
re_prime = float(input("交流射極電阻 re' (ohm) [題目給 9.6]: "))

# 將 uF 轉換為法拉 (F)
C1 = C1_uf * 1e-6
C2 = C2_uf * 1e-6
C3 = C3_uf * 1e-6

# ==========================================
# 2. 自動計算中頻段增益
# ==========================================
# 交流集極負載電阻
Rc_ac = (RC * RL) / (RC + RL)
# 電晶體基極看進去的交流輸入阻抗
Rin_base = beta * (re_prime + RE1)
# 電路整體的交流輸入阻抗
Rin = 1 / (1 / R1 + 1 / R2 + 1 / Rin_base)
# 輸入分壓衰減率
attenuation = Rin / (Rs + Rin)
# 基極到輸出的電壓增益
Av_base = -Rc_ac / (re_prime + RE1)
# 總電壓增益
Av_tot = attenuation * Av_base
# 轉換為分貝值 (dB)
Av_mid_dB = 20 * math.log10(abs(Av_tot))

# ==========================================
# 3. 自動計算三個臨界頻率
# ==========================================
# (1) 輸入電容 C1 的等效電阻與臨界頻率
Rth_C1 = Rs + Rin
fc1 = 1 / (2 * math.pi * Rth_C1 * C1)

# (2) 輸出電容 C3 的等效電阻與臨界頻率
Rth_C3 = RC + RL
fc3 = 1 / (2 * math.pi * Rth_C3 * C3)

# (3) 旁路電容 C2 的等效電阻與臨界頻率
R_parallel_bias = 1 / (1 / Rs + 1 / R1 + 1 / R2)
Rth_C2_internal = RE1 + re_prime + (R_parallel_bias / beta)
Rth_C2 = (RE2 * Rth_C2_internal) / (RE2 + Rth_C2_internal)
fc2 = 1 / (2 * math.pi * Rth_C2 * C2)

# 找出主導下截止頻率
fc_dominant = max(fc1, fc2, fc3)

# ==========================================
# 4. 在終端機印出計算結果
# ==========================================
print("\n" + "=" * 40)
print("【計算結果報告】")
print(f"1. 中頻段總電壓增益: {Av_mid_dB:.2f} dB (放大倍數: {abs(Av_tot):.2f} 倍)")
print(f"2. 輸入電容 C1 臨界頻率 (fc1): {fc1:.2f} Hz")
print(f"3. 旁路電容 C2 臨界頻率 (fc2): {fc2:.2f} Hz")
print(f"4. 輸出電容 C3 臨界頻率 (fc3): {fc3:.2f} Hz")
print(f"★ 主導下截止頻率 (系統截止點): {fc_dominant:.2f} Hz")
print("=" * 40 + "\n正在繪製波德圖...")

# ==========================================
# 5. 建立頻率數據與計算轉移函數
# ==========================================
f = np.logspace(-1, 3, 1000)

H_C1 = (1j * f / fc1) / (1 + 1j * f / fc1)
H_C2 = (1j * f / fc2) / (1 + 1j * f / fc2)
H_C3 = (1j * f / fc3) / (1 + 1j * f / fc3)

gain_dB = Av_mid_dB + 20 * np.log10(np.abs(H_C1 * H_C2 * H_C3))

# ==========================================
# 6. 繪製波德圖 (Bode Plot)
# ==========================================
plt.figure(figsize=(8, 5))
plt.semilogx(f, gain_dB, "b-", label="Actual Response", linewidth=2)

# 繪製水平與垂直輔助線
plt.axvline(
    x=fc_dominant,
    color="r",
    linestyle="--",
    label=f"Dominant $f_c$ = {fc_dominant:.2f} Hz",
)
plt.axhline(
    y=Av_mid_dB,
    color="g",
    linestyle="--",
    label=f"Midband Gain = {Av_mid_dB:.2f} dB",
)
plt.axhline(y=Av_mid_dB - 3, color="orange", linestyle=":", label="-3 dB level")

# 標註三個點
for fc, label in zip([fc1, fc2, fc3], ["$C_1$", "$C_2$", "$C_3$"]):
    plt.plot(fc, Av_mid_dB - 3, "ko")

plt.text(fc1, Av_mid_dB - 8, f"{fc1:.1f}Hz\n({fc1=:.1f}Hz)", ha="center", fontsize=9)
plt.text(fc2, Av_mid_dB - 14, f"{fc2:.1f}Hz\n({fc2=:.1f}Hz)", ha="center", fontsize=9)
plt.text(
    fc3 * 1.2, Av_mid_dB - 3, f"{fc3:.1f}Hz ({fc3=:.1f}Hz)", va="center", fontsize=9
)

plt.title("BJT Amplifier Low-Frequency Bode Plot (Custom Values)")
plt.xlabel("Frequency $f$ (Hz)")
plt.ylabel("Gain $A_v$ (dB)")
plt.xlim(1, 1000)
plt.ylim(min(gain_dB) - 5, Av_mid_dB + 10)
plt.grid(True, which="both", ls="-", color="0.85")
plt.legend(loc="lower right")

plt.show()

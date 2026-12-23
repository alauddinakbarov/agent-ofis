"""B varianti so'z vaqtlarini A variantiga ko'chirish: ikki yozuv bir matn, bir diktor -> MFCC + DTW (bepul, yangi transkripsiya yo'q).
python3 tools/align_take.py takeB.mp3 takeA.mp3 diktor_words_rawB.json OUT.json"""
import json, sys
import numpy as np, librosa
B, A, WB, OUT = sys.argv[1:5]
SR, HOP = 16000, 160  # 10 ms
yb, _ = librosa.load(B, sr=SR); ya, _ = librosa.load(A, sr=SR)
def feat(y): m = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=20, hop_length=HOP, n_fft=512); return (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)
fb, fa = feat(yb), feat(ya)
D, wp = librosa.sequence.dtw(X=fb, Y=fa, metric="cosine", subseq=False)
wp = wp[::-1]; tb = wp[:, 0] * HOP / SR; ta = wp[:, 1] * HOP / SR
def m(t): i = np.searchsorted(tb, t); i = min(max(i, 0), len(ta) - 1); return float(ta[i])
W = json.load(open(WB))
out = [[w, round(m(s), 3), round(m(e), 3)] for w, s, e in W]
json.dump(out, open(OUT, "w"), ensure_ascii=False)
for w, s, e in out[:6] + out[-6:]: print(w, s, e)
print("A dur", len(ya) / SR)

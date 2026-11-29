"""A4: raccomandazione spiegabile dai soli segnali (ticket #24; pre-registrazione esecuzioni/00_preregistrazione.txt, §2).
Solo numpy, nessun file letto. Forme: w (n,5) segnali; X (n,L,5) o (L,5) criteri in [0,1]; P (n,L,2) penalità (tempo, costo) o None."""
import numpy as np


def proietta(s):  # §2.1: troncamento a 0 e rinormalizzazione; tutto <= 0 -> uniforme
    w = np.clip(np.asarray(s, float), 0, None); t = w.sum(-1, keepdims=True)
    return np.where(t > 0, w / np.where(t > 0, t, 1), 1 / w.shape[-1])


def criteri01(tbar, c, B):  # §2.2 (forma del §3.0 della congiunta): x0, x1 e penalità (alfa = lambda = 1)
    B = np.asarray(B, float)[..., None]
    x0 = 1 - np.minimum(1, tbar / 90); x1 = np.clip((B - c) / B, 0, 1)
    return x0, x1, np.stack([np.maximum(0, tbar - 45) / 45, np.maximum(0, c - B) / B], -1)


def proponi(w, X, K, P=None):  # §2.3-2.4 a-c
    w = proietta(w); X = np.broadcast_to(X, (len(w),) + np.shape(X)[-2:]); L = X.shape[1]; K = min(K, L)
    pen = np.zeros(X.shape[:2] + (2,)) if P is None else np.asarray(P, float)
    assert np.isfinite(X).all() and np.isfinite(pen).all(), "NaN o inf in X o P"  # M2 revisione
    C = np.concatenate([w[:, None, :] * X, -pen], -1)  # contributi: 5 criteri, -p_tempo, -p_costo
    u = C.sum(-1)
    lotti = np.argsort(-u, axis=1, kind="stable")[:, :K]  # a parità vince l'indice minore
    r = np.arange(len(w))[:, None]
    V = C - C.mean(1, keepdims=True)
    us = np.take_along_axis(u, np.argsort(-u, axis=1, kind="stable"), 1)
    gap = us[:, K - 1] - us[:, K] if K < L else np.full(len(w), np.inf)
    return dict(w=w, lotti=lotti, u=u, contributi=C[r, lotti], vantaggio=V[r, lotti], ragione=V[r, lotti].argmax(-1), gap=gap)


def teach_back(w, X, lotti, u, P=None):  # §2.4 d: per criterio j il minimo t di w(t)=(1-t)w+t e_j che cambia l'insieme
    w = proietta(w); n = len(w); X = np.broadcast_to(X, (n,) + np.shape(X)[-2:]); L = X.shape[1]; K = lotti.shape[1]
    r = np.arange(n)[:, None]
    fuori = np.argsort(-u, axis=1, kind="stable")[:, K:]
    if fuori.shape[1] == 0:
        inf = np.full((n, 5), np.inf); return dict(t=inf, punti=inf, entra=np.full((n, 5), -1), esce=np.full((n, 5), -1))
    s = (w[:, None, :] * X).sum(-1)  # parte di u che dipende da w
    d0 = u[r, lotti][:, :, None] - u[r, fuori][:, None, :]  # (n,K,L-K) >= 0
    A = s[r, lotti][:, :, None] - s[r, fuori][:, None, :]
    T, E, U = (np.empty((n, 5)) for _ in range(3))
    for j in range(5):
        B = X[r, lotti, j][:, :, None] - X[r, fuori, j][:, None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(A > B, d0 / (A - B), np.inf)
        t = np.where(t <= 1, t, np.inf).reshape(n, -1); k = t.argmin(1)
        T[:, j] = t[np.arange(n), k]; U[:, j] = lotti[np.arange(n), k // fuori.shape[1]]; E[:, j] = fuori[np.arange(n), k % fuori.shape[1]]
    return dict(t=T, punti=np.where(np.isinf(T), np.inf, 100 * np.where(np.isinf(T), 0, T) * (1 - w)), entra=E.astype(int), esce=U.astype(int))


def aggiorna(w, X, proposti, accettati, passo=0.1):  # §2.5 = regola del §5.1, coppie (accettato, rifiutato) in blocco
    w = proietta(w); X = np.broadcast_to(X, (len(w),) + np.shape(X)[-2:])  # D3 revisione: segnali proiettati anche qui
    Xp = X[np.arange(len(w))[:, None], proposti]
    D = Xp[:, :, None, :] - Xp[:, None, :, :]  # D[a,b] = x_a - x_b
    m = accettati[:, :, None] & ~accettati[:, None, :]
    g = (m * (1 - 1 / (1 + np.exp(-(w[:, None, None, :] * D).sum(-1)))))[..., None] * D
    v = np.clip(w + passo * g.sum((1, 2)), 0, None); t = v.sum(1, keepdims=True)
    return np.where(t > 0, v / np.where(t > 0, t, 1), w)  # somma 0 dopo il troncamento: w invariato

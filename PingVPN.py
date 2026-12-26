import webview
import requests
import time
import json
import os
import sys


# ===================== ЗАМЕР TTFB =====================
def measure_ttfb(url, timeout=5):
    try:
        start = time.perf_counter()
        requests.head(url, timeout=timeout, allow_redirects=False)
        return round((time.perf_counter() - start) * 1000, 2)
    except Exception:
        return None


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class Api:
    def measure(self, url, samples=1, timeout=5):
        results = []
        for _ in range(int(samples)):
            ms = measure_ttfb(url, timeout)
            if ms is not None:
                results.append(ms)
        if not results:
            return {"ok": False, "ms": None, "samples": []}
        avg = round(sum(results) / len(results), 2)
        return {"ok": True, "ms": avg, "samples": results}

    def save_history(self, entry):
        try:
            path = os.path.join(app_dir(), "ping_history.json")
            data = []
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            data.insert(0, entry)
            data = data[:50]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False

    def load_history(self):
        try:
            path = os.path.join(app_dir(), "ping_history.json")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []


# ===================== HTML =====================
HTML = r'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#0b1420">
<title>pingVPN ★ — Material 3</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
:root {
    --md-primary: #7df2ff;
    --md-on-primary: #003640;
    --md-primary-container: #004e5c;
    --md-on-primary-container: #a8f4ff;
    --md-secondary: #b0c8e8;
    --md-on-secondary: #1c324b;
    --md-tertiary: #d0bcff;
    --md-on-tertiary: #3a2d5c;
    --md-tertiary-container: #51467a;
    --md-error: #ffb4ab;
    --md-on-error: #690005;
    --md-surface: #0b1420;
    --md-surface-container: #162030;
    --md-surface-container-high: #1e2a3d;
    --md-surface-container-highest: #28374d;
    --md-on-surface: #eaf6ff;
    --md-on-surface-variant: #8fa6c0;
    --md-outline: #5c7088;
    --md-outline-variant: #2e4057;
    --md-elev-1: 0 1px 2px rgba(0,0,0,0.3), 0 1px 3px 1px rgba(0,0,0,0.15);
    --md-elev-2: 0 1px 2px rgba(0,0,0,0.3), 0 2px 6px 2px rgba(0,0,0,0.15);
    --md-elev-3: 0 4px 8px 3px rgba(0,0,0,0.15), 0 1px 3px rgba(0,0,0,0.3);
    --gold: #ffd700;
    --gold-light: #fff8b0;
    --tg-color: #229ED9;
    --support-color: #4CAF50;
    --radius-xs: 8px;
    --radius-sm: 12px;
    --radius-md: 16px;
    --radius-lg: 20px;
    --radius-xl: 28px;
    --radius-full: 100px;
    --tree-glow: #34d399;
    --tree-body: #2ecc71;
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: 'Roboto', 'Segoe UI', system-ui, -apple-system, sans-serif;
    -webkit-tap-highlight-color: transparent;
}

html, body { height: 100%; }

body {
    background: var(--md-surface);
    color: var(--md-on-surface);
    display: flex;
    justify-content: center;
    min-height: 100vh;
    overflow-x: hidden;
    overflow-y: auto;
    position: relative;
    letter-spacing: 0.25px;
    transition: background 0.6s ease, color 0.4s ease;
}

/* ===== SNOW ===== */
.snow-layer {
    position: fixed; inset: 0;
    pointer-events: none; z-index: 0; overflow: hidden;
    opacity: 0;
    transition: opacity 0.8s ease;
}
.snow-layer.active { opacity: 1; }
.snowflake {
    position: absolute; top: -10px;
    border-radius: 50%; background: #ffffff;
    filter: blur(0.5px);
    animation: fall linear infinite;
}
@keyframes fall {
    0% { transform: translateY(-10vh) translateX(0) rotate(0deg); opacity: 0; }
    10% { opacity: 0.9; }
    90% { opacity: 0.9; }
    100% { transform: translateY(110vh) translateX(40px) rotate(360deg); opacity: 0; }
}

/* ===== GARLAND ===== */
.garland {
    position: fixed; top: 0; left: 0;
    width: 100%; height: 60px;
    z-index: 2; pointer-events: none;
    display: none;
}
.garland.active { display: block; }
.garland-line {
    display: flex; justify-content: space-around;
    align-items: flex-start; padding: 0 10px;
    height: 100%; position: relative;
}
.garland-line::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
}
.bulb {
    width: 12px; height: 16px;
    border-radius: 50% 50% 45% 45%;
    background: var(--gold);
    box-shadow: 0 0 10px var(--gold), 0 0 20px var(--gold);
    position: relative;
    margin-top: 4px;
    animation: bulbGlow 2s ease-in-out infinite;
}
.bulb::before {
    content: ''; position: absolute; top: -6px; left: 50%;
    transform: translateX(-50%); width: 6px; height: 6px;
    background: #555; border-radius: 2px;
}
.bulb:nth-child(2n) { background: #ff4d4d; box-shadow: 0 0 10px #ff4d4d, 0 0 20px #ff4d4d; animation-delay: 0.3s; }
.bulb:nth-child(3n) { background: #00ffcc; box-shadow: 0 0 10px #00ffcc, 0 0 20px #00ffcc; animation-delay: 0.6s; }
.bulb:nth-child(4n) { background: #4aa8ff; box-shadow: 0 0 10px #4aa8ff, 0 0 20px #4aa8ff; animation-delay: 0.9s; }
@keyframes bulbGlow {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.6; transform: scale(0.9); }
}

/* ===== CONFETTI ===== */
.confetti {
    position: fixed; width: 8px; height: 8px;
    z-index: 9999; pointer-events: none;
    border-radius: 2px;
    animation: confettiFall linear forwards;
}
@keyframes confettiFall {
    0% { transform: translateY(-10vh) rotate(0deg); opacity: 1; }
    100% { transform: translateY(110vh) rotate(720deg); opacity: 0; }
}

/* ===== APP CONTAINER ===== */
.app-container {
    width: 100%; max-width: 420px;
    padding: 20px 16px;
    display: flex; flex-direction: column; gap: 16px;
    position: relative; z-index: 1;
}

/* ===== HEADER ===== */
.header {
    text-align: center;
    padding: 12px 0 16px 0;
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
}

.avatar-wrap {
    position: relative;
    width: 92px;
    height: 92px;
    border-radius: 24px;
    cursor: pointer;
    transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.avatar-wrap:hover { transform: scale(1.06) rotate(-2deg); }
.avatar-wrap:active { transform: scale(0.96); }
.avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 24px;
    border: 2px solid rgba(125, 242, 255, 0.35);
    box-shadow: 0 0 24px rgba(52, 211, 153, 0.35), inset 0 0 12px rgba(0,0,0,0.4);
    background: #0a1020;
    display: block;
    image-rendering: pixelated;
}
.avatar-wrap::after {
    content: '';
    position: absolute;
    inset: -4px;
    border-radius: 28px;
    border: 1.5px solid transparent;
    background: linear-gradient(135deg, var(--md-primary), var(--tree-glow)) border-box;
    -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    opacity: 0.7;
    animation: avatarRing 3s ease-in-out infinite;
    pointer-events: none;
}
@keyframes avatarRing {
    0%, 100% { opacity: 0.4; }
    50% { opacity: 1; }
}
.avatar-wrap.pulse {
    animation: avatarPulse 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes avatarPulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.15) rotate(3deg); }
    100% { transform: scale(1); }
}

.logo-container {
    display: flex; justify-content: center; align-items: center;
    gap: 4px; font-size: 32px; font-weight: 800;
    letter-spacing: -0.5px;
}
.char {
    display: inline-block;
    color: var(--md-on-surface);
    transition: color 0.3s, text-shadow 0.3s;
}
.char.highlight {
    background: linear-gradient(135deg, var(--md-primary), var(--md-tertiary));
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 12px rgba(125, 242, 255, 0.25);
}
.tree-wrapper {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    margin-left: 4px;
    position: relative;
    animation: treeSway 3.2s ease-in-out infinite;
    transform-origin: center bottom;
}
.tree-svg {
    width: 38px;
    height: 38px;
    filter: drop-shadow(0 0 8px var(--tree-glow)) drop-shadow(0 0 16px var(--tree-glow));
    transform-origin: center bottom;
    transition: filter 0.4s;
}
.tree-svg .tree-body { fill: var(--tree-body); transition: fill 0.4s; }
.tree-svg .tree-trunk { fill: #8b5a2b; }
.tree-svg .tree-star { fill: var(--gold); animation: starBlink 1.2s ease-in-out infinite; }
.tree-wrapper.boost .tree-svg {
    filter: drop-shadow(0 0 16px var(--tree-glow)) drop-shadow(0 0 30px var(--tree-glow)) brightness(1.25);
}
@keyframes treeSway {
    0%, 100% { transform: rotate(-3deg); }
    50% { transform: rotate(3deg); }
}
@keyframes starBlink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}
.logo-container.animating .char {
    animation: charWave 0.6s ease-in-out;
}
@keyframes charWave {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}
.header p {
    font-size: 11px;
    color: var(--md-on-surface-variant);
    text-transform: uppercase;
    letter-spacing: 3px;
    margin-top: 2px;
    font-weight: 500;
    transition: color 0.3s, text-shadow 0.3s;
}
.header p::before,
.header p::after {
    content: '✦';
    color: var(--md-primary);
    margin: 0 8px;
    font-size: 10px;
    opacity: 0.7;
    display: inline-block;
    animation: starTwinkle 2s ease-in-out infinite;
}
.header p::after { animation-delay: 1s; }
@keyframes starTwinkle {
    0%, 100% { opacity: 0.4; transform: scale(0.9); }
    50% { opacity: 1; transform: scale(1.15); }
}
.header p.measuring {
    animation: textShimmer 1.2s ease-in-out infinite;
    color: var(--md-primary);
}
@keyframes textShimmer {
    0%, 100% { letter-spacing: 3px; opacity: 0.6; }
    50% { letter-spacing: 4.5px; opacity: 1; text-shadow: 0 0 12px var(--md-primary); }
}

/* ===== SEGMENTED MENU ===== */
.menu {
    display: flex;
    background: var(--md-surface-container);
    border-radius: var(--radius-full);
    padding: 4px;
    gap: 4px;
    box-shadow: var(--md-elev-1);
    border: 1px solid var(--md-outline-variant);
}
.menu-item {
    flex: 1;
    text-align: center;
    padding: 12px 0;
    font-size: 14px;
    font-weight: 600;
    color: var(--md-on-surface-variant);
    border-radius: var(--radius-full);
    cursor: pointer;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    user-select: none;
}
.menu-item.active {
    background: var(--md-primary-container);
    color: var(--md-on-primary-container);
    box-shadow: var(--md-elev-1);
}

/* ===== CONTENT BLOCKS ===== */
.content-block {
    display: none;
    animation: fadeInM3 0.35s cubic-bezier(0.2, 0, 0, 1);
}
.content-block.active-block { display: block; }
@keyframes fadeInM3 {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}

/* ===== PING CARD ===== */
.ping-card {
    background: var(--md-surface-container);
    border-radius: var(--radius-xl);
    box-shadow: var(--md-elev-1);
    border: 1px solid var(--md-outline-variant);
    padding: 20px;
    position: relative;
    overflow: hidden;
    display: grid;
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto auto;
    gap: 14px;
    align-items: stretch;
}
.ping-card::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(circle at 30% 20%, rgba(125, 242, 255, 0.07), transparent 65%);
    pointer-events: none;
}
.emoji-tile {
    grid-column: 1;
    grid-row: 1 / span 2;
    background: var(--md-surface-container-high);
    border-radius: var(--radius-lg);
    border: 1px solid var(--md-outline-variant);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 18px 10px;
    min-height: 190px;
    position: relative;
    z-index: 1;
    transition: background 0.4s, box-shadow 0.4s, border-color 0.4s;
}
.emoji-face {
    font-size: 76px;
    line-height: 1;
    transition: transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1), filter 0.4s;
}
.emoji-label {
    margin-top: 12px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--md-on-surface-variant);
    text-align: center;
    min-height: 14px;
    transition: color 0.4s;
}
.ping-tile {
    grid-column: 2;
    grid-row: 1;
    background: var(--md-surface-container-high);
    border-radius: var(--radius-lg);
    border: 1px solid var(--md-outline-variant);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 14px 8px;
    position: relative;
    z-index: 1;
    transition: border-color 0.4s, box-shadow 0.4s;
}
.ping-number {
    font-size: 46px;
    font-weight: 900;
    line-height: 1;
    font-variant-numeric: tabular-nums;
    transition: color 0.4s, text-shadow 0.4s;
    color: var(--md-on-surface-variant);
}
.ping-unit {
    font-size: 12px;
    color: var(--md-on-surface-variant);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-top: 4px;
}
.btn-test {
    grid-column: 2;
    grid-row: 2;
    background: var(--md-primary);
    color: var(--md-on-primary);
    border: none;
    padding: 16px 10px;
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.5px;
    border-radius: var(--radius-lg);
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: var(--md-elev-1);
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 6px;
    position: relative; z-index: 1;
    text-transform: uppercase;
}
.btn-test:hover:not(:disabled) {
    box-shadow: var(--md-elev-2);
    filter: brightness(1.08);
}
.btn-test:active:not(:disabled) {
    box-shadow: var(--md-elev-1);
    transform: scale(0.97);
}
.btn-test:disabled {
    background: var(--md-surface-container-highest);
    color: var(--md-on-surface-variant);
    box-shadow: none;
    cursor: not-allowed;
}
.emoji-tile.state-perfect { border-color: var(--md-primary); box-shadow: 0 0 24px rgba(125,242,255,0.18); }
.emoji-tile.state-perfect .emoji-label { color: var(--md-primary); }
.emoji-tile.state-good { border-color: #4aa8ff; box-shadow: 0 0 24px rgba(74,168,255,0.16); }
.emoji-tile.state-good .emoji-label { color: #4aa8ff; }
.emoji-tile.state-medium { border-color: #ffd27d; box-shadow: 0 0 24px rgba(255,210,125,0.16); }
.emoji-tile.state-medium .emoji-label { color: #ffd27d; }
.emoji-tile.state-high { border-color: #ff8a65; box-shadow: 0 0 24px rgba(255,138,101,0.16); }
.emoji-tile.state-high .emoji-label { color: #ff8a65; }
.emoji-tile.state-bad { border-color: var(--md-error); box-shadow: 0 0 24px rgba(255,180,171,0.16); }
.emoji-tile.state-bad .emoji-label { color: var(--md-error); }
@keyframes emojiPop {
    0% { transform: scale(0.6); opacity: 0; }
    60% { transform: scale(1.15); opacity: 1; }
    100% { transform: scale(1); }
}
.emoji-face.pop { animation: emojiPop 0.5s cubic-bezier(0.34, 1.56, 0.64, 1); }

/* ===== SETTINGS ===== */
.settings-card {
    background: var(--md-surface-container);
    border-radius: var(--radius-xl);
    box-shadow: var(--md-elev-1);
    border: 1px solid var(--md-outline-variant);
    padding: 8px 20px 20px;
}
.section-title {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--md-primary);
    padding: 20px 0 8px;
}
.section-title:first-child { padding-top: 12px; }
.setting-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 0;
    border-bottom: 1px solid var(--md-outline-variant);
    min-height: 56px;
}
.setting-row:last-child { border-bottom: none; }
.setting-label {
    font-size: 15px;
    font-weight: 500;
    color: var(--md-on-surface);
}
.md-switch {
    position: relative;
    width: 52px;
    height: 32px;
    border-radius: 16px;
    background: var(--md-surface-container-highest);
    border: 2px solid var(--md-outline);
    cursor: pointer;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    flex-shrink: 0;
}
.md-switch::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 6px;
    transform: translateY(-50%);
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: var(--md-outline);
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}
.md-switch.active {
    background: var(--md-primary);
    border-color: var(--md-primary);
}
.md-switch.active::after {
    left: 28px;
    width: 20px;
    height: 20px;
    background: var(--md-on-primary);
}
.proto-group {
    display: flex;
    background: var(--md-surface-container-highest);
    border-radius: var(--radius-full);
    padding: 3px;
    gap: 3px;
}
.proto-btn {
    background: transparent;
    border: none;
    color: var(--md-on-surface-variant);
    padding: 8px 14px;
    border-radius: var(--radius-full);
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}
.proto-btn.active {
    background: var(--md-secondary);
    color: var(--md-on-secondary);
    box-shadow: var(--md-elev-1);
}

/* ==========================================================
   THEMES GRID
   ========================================================== */
.themes-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    margin-top: 8px;
}
.theme-card {
    position: relative;
    border-radius: var(--radius-lg);
    border: 1.5px solid var(--md-outline-variant);
    background: var(--md-surface-container-high);
    padding: 10px 10px 10px;
    cursor: pointer;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
}
.theme-card:hover { transform: translateY(-2px); box-shadow: var(--md-elev-2); }
.theme-card.active {
    border-color: var(--md-primary);
    box-shadow: 0 0 0 2px rgba(125, 242, 255, 0.25), 0 0 20px rgba(125, 242, 255, 0.15);
}
.theme-preview {
    width: 100%;
    height: 46px;
    border-radius: var(--radius-sm);
    overflow: hidden;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 6px 8px;
    gap: 4px;
    border: 1px solid rgba(255,255,255,0.06);
}
.theme-name {
    font-size: 12px;
    font-weight: 700;
    color: var(--md-on-surface);
    text-align: center;
    letter-spacing: 0.2px;
    line-height: 1.2;
}
.theme-check {
    position: absolute;
    top: 6px; right: 6px;
    width: 18px; height: 18px;
    border-radius: 50%;
    background: var(--md-primary);
    color: var(--md-on-primary);
    display: flex; align-items: center; justify-content: center;
    font-size: 11px; font-weight: 900;
    opacity: 0;
    transform: scale(0.5);
    transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
    z-index: 2;
}
.theme-card.active .theme-check {
    opacity: 1;
    transform: scale(1);
}
.theme-card.pinned::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--md-primary), var(--md-tertiary));
    opacity: 0.7;
}
.theme-card.pinned .theme-name::before {
    content: '📌 ';
    font-size: 10px;
}

/* ===== LINKS ===== */
.links-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 10px;
}
.link-box {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 18px;
    border-radius: var(--radius-md);
    text-decoration: none;
    color: var(--md-on-surface);
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    border: 1px solid var(--md-outline-variant);
    position: relative;
    overflow: hidden;
    background: var(--md-surface-container-high);
}
.link-box:hover {
    background: var(--md-surface-container-highest);
    box-shadow: var(--md-elev-1);
}
.link-box:active { transform: scale(0.98); }
.link-tg:hover { border-color: var(--tg-color); }
.link-support:hover { border-color: var(--support-color); }
.link-info { display: flex; align-items: center; gap: 14px; }
.link-icon {
    font-size: 24px;
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
}
.link-tg .link-icon { color: var(--tg-color); }
.link-support .link-icon { color: var(--support-color); }
.link-text { display: flex; flex-direction: column; }
.link-title { font-weight: 600; font-size: 15px; }
.link-subtitle { font-size: 12px; color: var(--md-on-surface-variant); }
.link-arrow { font-size: 18px; font-weight: bold; transition: transform 0.2s; }
.link-box:hover .link-arrow { transform: translateX(4px); }
.link-tg .link-arrow { color: var(--tg-color); }
.link-support .link-arrow { color: var(--support-color); }

.footer {
    text-align: center;
    font-size: 11px;
    color: var(--md-on-surface-variant);
    letter-spacing: 1px;
    margin-top: 4px;
}

/* ===== NEW YEAR BANNER ===== */
.newyear-banner {
    display: none;
    background: var(--md-surface-container-high);
    border: 1px solid var(--md-tertiary-container);
    border-radius: var(--radius-xl);
    padding: 16px 20px;
    text-align: center;
    box-shadow: var(--md-elev-1);
    animation: fadeInM3 0.35s ease;
    position: relative;
    overflow: hidden;
}
.newyear-banner.active { display: block; }
.newyear-banner::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 0%, rgba(255, 215, 0, 0.08), transparent 70%);
    pointer-events: none;
}
.newyear-title {
    font-size: 16px;
    font-weight: 800;
    color: var(--gold);
    letter-spacing: 0.5px;
    margin-bottom: 10px;
    position: relative;
}
.countdown {
    display: flex;
    justify-content: center;
    gap: 6px;
    position: relative;
}
.countdown-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    background: rgba(0,0,0,0.25);
    padding: 8px 10px;
    border-radius: var(--radius-sm);
    min-width: 46px;
    border: 1px solid var(--md-outline-variant);
}
.countdown-value {
    font-size: 18px;
    font-weight: 900;
    color: var(--gold-light);
    font-variant-numeric: tabular-nums;
}
.countdown-label {
    font-size: 8px;
    color: var(--md-on-surface-variant);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 2px;
}
.newyear-congrats {
    font-size: 14px;
    font-weight: 700;
    color: var(--gold-light);
    line-height: 1.5;
    display: none;
    position: relative;
}
.newyear-congrats.active { display: block; }

/* ===== FIREWORKS ===== */
.firework {
    position: fixed;
    width: 6px; height: 6px;
    border-radius: 50%;
    z-index: 9998;
    pointer-events: none;
    animation: fireworkBurst 1.2s ease-out forwards;
}
@keyframes fireworkBurst {
    0% { transform: translate(0, 0) scale(1); opacity: 1; }
    100% { transform: translate(var(--fx), var(--fy)) scale(0); opacity: 0; }
}

@media (max-width: 360px) {
    .emoji-face { font-size: 62px; }
    .ping-number { font-size: 38px; }
    .btn-test { font-size: 12px; padding: 14px 6px; }
    .avatar-wrap { width: 78px; height: 78px; }
    .logo-container { font-size: 28px; }
}
</style>
</head>
<body>

<div class="garland" id="garland">
    <div class="garland-line">
        <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
        <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
        <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
        <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
    </div>
</div>

<div class="snow-layer" id="snow-layer"></div>

<div class="app-container">

    <div class="newyear-banner" id="newyear-banner">
        <div class="newyear-title">🎄 С Новым 2027 годом! 🎄</div>
        <div id="countdown-container" class="countdown">
            <div class="countdown-item"><span class="countdown-value" id="cd-days">00</span><span class="countdown-label">Дней</span></div>
            <div class="countdown-item"><span class="countdown-value" id="cd-hours">00</span><span class="countdown-label">Часов</span></div>
            <div class="countdown-item"><span class="countdown-value" id="cd-mins">00</span><span class="countdown-label">Минут</span></div>
            <div class="countdown-item"><span class="countdown-value" id="cd-secs">00</span><span class="countdown-label">Секунд</span></div>
        </div>
        <div id="newyear-congrats" class="newyear-congrats">🎉 Ура! Праздник наступил! 🎉</div>
    </div>

    <header class="header">
        <div class="avatar-wrap" id="avatar-wrap" onclick="avatarClick()">
            <img class="avatar-img" id="avatar-img" alt="pingVPN avatar" src="">
        </div>

        <div class="logo-container" id="logo">
            <span class="char">p</span><span class="char">i</span><span class="char">n</span><span class="char">g</span>
            <span class="char highlight">V</span><span class="char highlight">P</span><span class="char highlight">N</span>
            <span class="tree-wrapper" id="tree-wrapper">
                <svg class="tree-svg" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <polygon class="tree-body" points="12,3 7,10 17,10"/>
                    <polygon class="tree-body" points="12,8 6,15 18,15"/>
                    <polygon class="tree-body" points="12,13 5,20 19,20"/>
                    <rect class="tree-trunk" x="10.5" y="20" width="3" height="2.5" rx="0.5"/>
                    <polygon class="tree-star" points="12,1 12.6,2.6 14.3,2.6 13,3.7 13.5,5.3 12,4.3 10.5,5.3 11,3.7 9.7,2.6 11.4,2.6"/>
                </svg>
            </span>
        </div>
        <p id="header-subtitle">Скорость твоего пинга</p>
    </header>

    <nav class="menu">
        <div class="menu-item active" id="tab-ping" onclick="switchTab('ping')">📡 Пинг</div>
        <div class="menu-item" id="tab-settings" onclick="switchTab('settings')">⚙️ Настройки</div>
    </nav>

    <main class="content-block active-block" id="content-ping">
        <div class="ping-card">
            <div class="emoji-tile" id="emoji-tile">
                <div class="emoji-face" id="emoji-face">😐</div>
                <div class="emoji-label" id="emoji-label">Готов к тесту</div>
            </div>
            <div class="ping-tile">
                <div class="ping-number" id="ping-number">--</div>
                <div class="ping-unit">мс</div>
            </div>
            <button class="btn-test" id="start-btn" onclick="measurePing()">
                <span class="status-icon">❄️</span> ИЗМЕРИТЬ
            </button>
        </div>
    </main>

    <main class="content-block" id="content-settings">
        <div class="settings-card">
            <div class="section-title">Параметры</div>
            <div class="setting-row">
                <span class="setting-label">Умный режим</span>
                <div class="md-switch" onclick="this.classList.toggle('active')"></div>
            </div>
            <div class="setting-row">
                <span class="setting-label">Автозапуск</span>
                <div class="md-switch" onclick="this.classList.toggle('active')"></div>
            </div>

            <div class="section-title">Протокол</div>
            <div class="setting-row">
                <span class="setting-label">Протокол</span>
                <div class="proto-group">
                    <button class="proto-btn active" onclick="selectProto(this)">VLESS</button>
                    <button class="proto-btn" onclick="selectProto(this)">SS</button>
                    <button class="proto-btn" onclick="selectProto(this)">WG</button>
                </div>
            </div>

            <div class="section-title">Цель замера</div>
            <div class="setting-row">
                <span class="setting-label">Сервер</span>
                <div class="proto-group" id="target-group">
                    <button class="proto-btn active" data-url="https://1.1.1.1" onclick="selectTarget(this)">CF</button>
                    <button class="proto-btn" data-url="https://8.8.8.8" onclick="selectTarget(this)">Google</button>
                    <button class="proto-btn" data-url="https://9.9.9.9" onclick="selectTarget(this)">Quad9</button>
                </div>
            </div>
            <div class="setting-row">
                <span class="setting-label">Замеров</span>
                <div class="proto-group" id="samples-group">
                    <button class="proto-btn active" data-n="1" onclick="selectSamples(this)">1</button>
                    <button class="proto-btn" data-n="3" onclick="selectSamples(this)">3</button>
                    <button class="proto-btn" data-n="5" onclick="selectSamples(this)">5</button>
                </div>
            </div>

            <div class="section-title">Темы</div>
            <div class="themes-grid" id="themes-grid"></div>

            <div class="section-title">Связь</div>
            <div class="links-container">
                <a href="https://t.me/PingVPN_Ping_Test" target="_blank" rel="noopener noreferrer" class="link-box link-tg">
                    <div class="link-info">
                        <span class="link-icon">✈️</span>
                        <div class="link-text">
                            <span class="link-title">Telegram канал</span>
                            <span class="link-subtitle">@PingVPN_Ping_Test</span>
                        </div>
                    </div>
                    <span class="link-arrow">→</span>
                </a>
                <a href="https://t.me/pingVPNsupportet" target="_blank" rel="noopener noreferrer" class="link-box link-support">
                    <div class="link-info">
                        <span class="link-icon">🛠️</span>
                        <div class="link-text">
                            <span class="link-title">Поддержка / Support</span>
                            <span class="link-subtitle">@pingVPNsupportet</span>
                        </div>
                    </div>
                    <span class="link-arrow">→</span>
                </a>
            </div>
        </div>
    </main>

    <div class="footer" id="footer">pingVPN ★ · Winter Edition ❄</div>
</div>

<script>
/* ==========================================================
   AVATAR
   ========================================================== */
const AVATAR_BASE64 = "";

function initAvatar() {
    const img = document.getElementById('avatar-img');
    if (!img) return;
    if (AVATAR_BASE64) {
        img.src = AVATAR_BASE64;
    } else {
        img.src = "data:image/svg+xml;utf8," + encodeURIComponent(`
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" shape-rendering="crispEdges">
                <rect width="32" height="32" fill="#0a1020"/>
                <rect x="14" y="4" width="4" height="4" fill="#ffd700"/>
                <rect x="12" y="8" width="8" height="4" fill="#2ecc71"/>
                <rect x="10" y="12" width="12" height="4" fill="#27ae60"/>
                <rect x="8" y="16" width="16" height="4" fill="#2ecc71"/>
                <rect x="6" y="20" width="20" height="4" fill="#1e8449"/>
                <rect x="14" y="24" width="4" height="4" fill="#8b5a2b"/>
                <rect x="4" y="28" width="24" height="4" fill="#e8f4ff"/>
                <rect x="8" y="12" width="2" height="2" fill="#ff4d4d"/>
                <rect x="20" y="16" width="2" height="2" fill="#ffd700"/>
                <rect x="12" y="20" width="2" height="2" fill="#00ffcc"/>
            </svg>
        `);
    }
}

function avatarClick() {
    const wrap = document.getElementById('avatar-wrap');
    if (!wrap) return;
    wrap.classList.remove('pulse');
    void wrap.offsetWidth;
    wrap.classList.add('pulse');
    if (document.getElementById('newyear-banner').classList.contains('active')) {
        try { spawnFirework(); launchConfetti(); } catch (e) {}
    }
}

/* ==========================================================
   THEME SYSTEM
   ========================================================== */
const THEMES = [
    {
        id: 'default', name: '🌌 Обычный', pinned: true, ny: false,
        vars: {
            '--md-surface': '#0b1420', '--md-surface-container': '#162030',
            '--md-surface-container-high': '#1e2a3d', '--md-surface-container-highest': '#28374d',
            '--md-on-surface': '#eaf6ff', '--md-on-surface-variant': '#8fa6c0',
            '--md-primary': '#7df2ff', '--md-on-primary': '#003640',
            '--md-primary-container': '#004e5c', '--md-on-primary-container': '#a8f4ff',
            '--md-secondary': '#b0c8e8', '--md-on-secondary': '#1c324b',
            '--md-tertiary': '#d0bcff', '--md-on-tertiary': '#3a2d5c',
            '--md-tertiary-container': '#51467a', '--md-outline': '#5c7088',
            '--md-outline-variant': '#2e4057', '--md-error': '#ffb4ab',
            '--tree-glow': '#34d399', '--tree-body': '#2ecc71',
        },
        preview: { bg: '#0b1420', bar: '#7df2ff', accent: '#b0c8e8', dot: '#7df2ff' }
    },
    {
        id: 'newyear', name: '🎄 Новый год', pinned: true, ny: true,
        vars: {
            '--md-surface': '#0b1420', '--md-surface-container': '#162030',
            '--md-surface-container-high': '#1e2a3d', '--md-surface-container-highest': '#28374d',
            '--md-on-surface': '#eaf6ff', '--md-on-surface-variant': '#8fa6c0',
            '--md-primary': '#7df2ff', '--md-on-primary': '#003640',
            '--md-primary-container': '#004e5c', '--md-on-primary-container': '#a8f4ff',
            '--md-secondary': '#b0c8e8', '--md-on-secondary': '#1c324b',
            '--md-tertiary': '#d0bcff', '--md-on-tertiary': '#3a2d5c',
            '--md-tertiary-container': '#51467a', '--md-outline': '#5c7088',
            '--md-outline-variant': '#2e4057', '--md-error': '#ffb4ab',
            '--tree-glow': '#34d399', '--tree-body': '#2ecc71',
        },
        preview: { bg: '#0b1420', bar: '#7df2ff', accent: '#ffd700', dot: '#ff4d4d' }
    },
    { id: 'neon', name: '💜 Неон', vars: { '--md-surface':'#0d0618','--md-surface-container':'#1a0f2e','--md-surface-container-high':'#261645','--md-surface-container-highest':'#331d5c','--md-on-surface':'#f3e8ff','--md-on-surface-variant':'#b09dd4','--md-primary':'#c084fc','--md-on-primary':'#2e1065','--md-primary-container':'#4c1d95','--md-on-primary-container':'#e9d5ff','--md-secondary':'#f0abfc','--md-on-secondary':'#4a044e','--md-tertiary':'#67e8f9','--md-on-tertiary':'#083344','--md-tertiary-container':'#155e75','--md-outline':'#7e22ce','--md-outline-variant':'#3b1a6b','--md-error':'#fb7185','--tree-glow':'#c084fc','--tree-body':'#a855f7' }, preview:{bg:'#0d0618',bar:'#c084fc',accent:'#f0abfc',dot:'#67e8f9'} },
    { id: 'sunset', name: '🌅 Закат', vars: { '--md-surface':'#1a0a0a','--md-surface-container':'#2a1212','--md-surface-container-high':'#3d1a1a','--md-surface-container-highest':'#522323','--md-on-surface':'#fff0e6','--md-on-surface-variant':'#d4a89a','--md-primary':'#ff8a65','--md-on-primary':'#3d1a00','--md-primary-container':'#7a2e1a','--md-on-primary-container':'#ffccbc','--md-secondary':'#ffb74d','--md-on-secondary':'#3d2200','--md-tertiary':'#ff6e95','--md-on-tertiary':'#4a0020','--md-tertiary-container':'#7a1a3d','--md-outline':'#a05050','--md-outline-variant':'#4a2525','--md-error':'#ffb4ab','--tree-glow':'#ff8a65','--tree-body':'#ff7043' }, preview:{bg:'#1a0a0a',bar:'#ff8a65',accent:'#ffb74d',dot:'#ff6e95'} },
    { id: 'ocean', name: '🌊 Океан', vars: { '--md-surface':'#04101a','--md-surface-container':'#0a1e2e','--md-surface-container-high':'#0f2d45','--md-surface-container-highest':'#153d5c','--md-on-surface':'#e0f2fe','--md-on-surface-variant':'#7fb3d4','--md-primary':'#38bdf8','--md-on-primary':'#082f49','--md-primary-container':'#0c4a6e','--md-on-primary-container':'#bae6fd','--md-secondary':'#7dd3fc','--md-on-secondary':'#0c4a6e','--md-tertiary':'#5eead4','--md-on-tertiary':'#134e4a','--md-tertiary-container':'#115e59','--md-outline':'#3b82a0','--md-outline-variant':'#1e4a63','--md-error':'#fca5a5','--tree-glow':'#38bdf8','--tree-body':'#0ea5e9' }, preview:{bg:'#04101a',bar:'#38bdf8',accent:'#5eead4',dot:'#7dd3fc'} },
    { id: 'forest', name: '🌲 Лес', vars: { '--md-surface':'#0a140e','--md-surface-container':'#122416','--md-surface-container-high':'#1a3520','--md-surface-container-highest':'#244a2c','--md-on-surface':'#e8f5e9','--md-on-surface-variant':'#93b896','--md-primary':'#4ade80','--md-on-primary':'#052e16','--md-primary-container':'#14532d','--md-on-primary-container':'#bbf7d0','--md-secondary':'#86efac','--md-on-secondary':'#14532d','--md-tertiary':'#fde047','--md-on-tertiary':'#422006','--md-tertiary-container':'#713f12','--md-outline':'#4a7a52','--md-outline-variant':'#2a4a32','--md-error':'#fca5a5','--tree-glow':'#4ade80','--tree-body':'#22c55e' }, preview:{bg:'#0a140e',bar:'#4ade80',accent:'#fde047',dot:'#86efac'} },
    { id: 'crimson', name: '🩸 Багровый', vars: { '--md-surface':'#140404','--md-surface-container':'#240a0a','--md-surface-container-high':'#360f0f','--md-surface-container-highest':'#4a1515','--md-on-surface':'#ffe8e8','--md-on-surface-variant':'#c88a8a','--md-primary':'#f87171','--md-on-primary':'#450a0a','--md-primary-container':'#7f1d1d','--md-on-primary-container':'#fecaca','--md-secondary':'#fb923c','--md-on-secondary':'#431407','--md-tertiary':'#f472b6','--md-on-tertiary':'#500724','--md-tertiary-container':'#831843','--md-outline':'#9c4a4a','--md-outline-variant':'#4a2020','--md-error':'#fca5a5','--tree-glow':'#f87171','--tree-body':'#ef4444' }, preview:{bg:'#140404',bar:'#f87171',accent:'#fb923c',dot:'#f472b6'} },
    { id: 'gold', name: '👑 Золото', vars: { '--md-surface':'#141008','--md-surface-container':'#241c0e','--md-surface-container-high':'#362a14','--md-surface-container-highest':'#4a381c','--md-on-surface':'#fff8e1','--md-on-surface-variant':'#c8b078','--md-primary':'#fbbf24','--md-on-primary':'#422006','--md-primary-container':'#78350f','--md-on-primary-container':'#fde68a','--md-secondary':'#fcd34d','--md-on-secondary':'#422006','--md-tertiary':'#a78bfa','--md-on-tertiary':'#2e1065','--md-tertiary-container':'#4c1d95','--md-outline':'#a08840','--md-outline-variant':'#4a3d20','--md-error':'#fca5a5','--tree-glow':'#fbbf24','--tree-body':'#eab308' }, preview:{bg:'#141008',bar:'#fbbf24',accent:'#fcd34d',dot:'#a78bfa'} },
    { id: 'ice', name: '🧊 Лёд', vars: { '--md-surface':'#0a1420','--md-surface-container':'#122436','--md-surface-container-high':'#1a364e','--md-surface-container-highest':'#244a6a','--md-on-surface':'#e8f4ff','--md-on-surface-variant':'#8ab4d4','--md-primary':'#a5f3fc','--md-on-primary':'#164e63','--md-primary-container':'#0e7490','--md-on-primary-container':'#cffafe','--md-secondary':'#cffafe','--md-on-secondary':'#155e75','--md-tertiary':'#e0e7ff','--md-on-tertiary':'#312e81','--md-tertiary-container':'#3730a3','--md-outline':'#4a7a9a','--md-outline-variant':'#2a4a63','--md-error':'#fecaca','--tree-glow':'#a5f3fc','--tree-body':'#67e8f9' }, preview:{bg:'#0a1420',bar:'#a5f3fc',accent:'#cffafe',dot:'#e0e7ff'} },
    { id: 'lava', name: '🌋 Лава', vars: { '--md-surface':'#0f0805','--md-surface-container':'#1e110a','--md-surface-container-high':'#2e1a0f','--md-surface-container-highest':'#402415','--md-on-surface':'#fff4e6','--md-on-surface-variant':'#d4a878','--md-primary':'#ff5722','--md-on-primary':'#3d0f00','--md-primary-container':'#7a1f00','--md-on-primary-container':'#ffccbc','--md-secondary':'#ffc107','--md-on-secondary':'#3d2a00','--md-tertiary':'#e91e63','--md-on-tertiary':'#4a0018','--md-tertiary-container':'#880e4f','--md-outline':'#a05530','--md-outline-variant':'#4a2a18','--md-error':'#ffb4ab','--tree-glow':'#ff5722','--tree-body':'#f97316' }, preview:{bg:'#0f0805',bar:'#ff5722',accent:'#ffc107',dot:'#e91e63'} },
    { id: 'cyber', name: '🤖 Кибер', vars: { '--md-surface':'#08050f','--md-surface-container':'#120a1f','--md-surface-container-high':'#1c0f30','--md-surface-container-highest':'#281545','--md-on-surface':'#f0e8ff','--md-on-surface-variant':'#a898d4','--md-primary':'#00ffff','--md-on-primary':'#003333','--md-primary-container':'#006666','--md-on-primary-container':'#ccffff','--md-secondary':'#ff00ff','--md-on-secondary':'#330033','--md-tertiary':'#ffff00','--md-on-tertiary':'#333300','--md-tertiary-container':'#666600','--md-outline':'#6a4a9a','--md-outline-variant':'#3a2560','--md-error':'#ff6b9d','--tree-glow':'#00ffff','--tree-body':'#22d3ee' }, preview:{bg:'#08050f',bar:'#00ffff',accent:'#ff00ff',dot:'#ffff00'} },
    { id: 'candy', name: '🍬 Конфета', vars: { '--md-surface':'#1a0a14','--md-surface-container':'#2a1220','--md-surface-container-high':'#3d1a2e','--md-surface-container-highest':'#52253d','--md-on-surface':'#ffe8f4','--md-on-surface-variant':'#d4a0c0','--md-primary':'#ff69b4','--md-on-primary':'#4a0020','--md-primary-container':'#7a1a4a','--md-on-primary-container':'#ffd1e8','--md-secondary':'#ffb6d9','--md-on-secondary':'#4a1a30','--md-tertiary':'#b388ff','--md-on-tertiary':'#2e1065','--md-tertiary-container':'#4c1d95','--md-outline':'#a06080','--md-outline-variant':'#4a2a3d','--md-error':'#ff8a80','--tree-glow':'#ff69b4','--tree-body':'#f472b6' }, preview:{bg:'#1a0a14',bar:'#ff69b4',accent:'#ffb6d9',dot:'#b388ff'} },
    { id: 'matrix', name: '🟢 Матрица', vars: { '--md-surface':'#000a00','--md-surface-container':'#001400','--md-surface-container-high':'#002000','--md-surface-container-highest':'#003000','--md-on-surface':'#e0ffe0','--md-on-surface-variant':'#80c080','--md-primary':'#00ff00','--md-on-primary':'#003300','--md-primary-container':'#006600','--md-on-primary-container':'#ccffcc','--md-secondary':'#00ff88','--md-on-secondary':'#003322','--md-tertiary':'#88ff00','--md-on-tertiary':'#223300','--md-tertiary-container':'#446600','--md-outline':'#00aa00','--md-outline-variant':'#004400','--md-error':'#ff4444','--tree-glow':'#00ff00','--tree-body':'#00cc00' }, preview:{bg:'#000a00',bar:'#00ff00',accent:'#00ff88',dot:'#88ff00'} },
    { id: 'royal', name: '🔮 Королевский', vars: { '--md-surface':'#0a0814','--md-surface-container':'#16102a','--md-surface-container-high':'#221a40','--md-surface-container-highest':'#302858','--md-on-surface':'#f0e8ff','--md-on-surface-variant':'#b0a0d4','--md-primary':'#d0bcff','--md-on-primary':'#2e1065','--md-primary-container':'#4c1d95','--md-on-primary-container':'#ede9fe','--md-secondary':'#e9d5ff','--md-on-secondary':'#3b0764','--md-tertiary':'#fbbf24','--md-on-tertiary':'#422006','--md-tertiary-container':'#78350f','--md-outline':'#6a4a9a','--md-outline-variant':'#3a2560','--md-error':'#fca5a5','--tree-glow':'#d0bcff','--tree-body':'#a78bfa' }, preview:{bg:'#0a0814',bar:'#d0bcff',accent:'#fbbf24',dot:'#e9d5ff'} },
    { id: 'coffee', name: '☕ Кофе', vars: { '--md-surface':'#140f0a','--md-surface-container':'#241a12','--md-surface-container-high':'#36281a','--md-surface-container-highest':'#4a3824','--md-on-surface':'#f5e8d8','--md-on-surface-variant':'#c0a890','--md-primary':'#d4a574','--md-on-primary':'#3d2410','--md-primary-container':'#6b4423','--md-on-primary-container':'#f5deb3','--md-secondary':'#e8c39e','--md-on-secondary':'#4a2e14','--md-tertiary':'#a0522d','--md-on-tertiary':'#3d1a00','--md-tertiary-container':'#7a3a1a','--md-outline':'#8a6a4a','--md-outline-variant':'#4a3824','--md-error':'#fca5a5','--tree-glow':'#d4a574','--tree-body':'#a16207' }, preview:{bg:'#140f0a',bar:'#d4a574',accent:'#e8c39e',dot:'#a0522d'} },
    { id: 'mint', name: '🌿 Мята', vars: { '--md-surface':'#08140f','--md-surface-container':'#10241c','--md-surface-container-high':'#18362a','--md-surface-container-highest':'#224a38','--md-on-surface':'#e8fff4','--md-on-surface-variant':'#8ac8b0','--md-primary':'#5eead4','--md-on-primary':'#134e4a','--md-primary-container':'#115e59','--md-on-primary-container':'#ccfbf1','--md-secondary':'#99f6e4','--md-on-secondary':'#134e4a','--md-tertiary':'#a7f3d0','--md-on-tertiary':'#064e3b','--md-tertiary-container':'#065f46','--md-outline':'#4a8a72','--md-outline-variant':'#2a4a3a','--md-error':'#fca5a5','--tree-glow':'#5eead4','--tree-body':'#2dd4bf' }, preview:{bg:'#08140f',bar:'#5eead4',accent:'#99f6e4',dot:'#a7f3d0'} },
    { id: 'space', name: '🚀 Космос', vars: { '--md-surface':'#050510','--md-surface-container':'#0c0c1e','--md-surface-container-high':'#14142e','--md-surface-container-highest':'#1e1e45','--md-on-surface':'#e8e8ff','--md-on-surface-variant':'#9090c0','--md-primary':'#8b8bff','--md-on-primary':'#1a1a4a','--md-primary-container':'#2e2e7a','--md-on-primary-container':'#d0d0ff','--md-secondary':'#c0c0ff','--md-on-secondary':'#2a2a5a','--md-tertiary':'#ff8bd0','--md-on-tertiary':'#4a0030','--md-tertiary-container':'#7a1a5a','--md-outline':'#5a5a9a','--md-outline-variant':'#2a2a5a','--md-error':'#ff8a9a','--tree-glow':'#8b8bff','--tree-body':'#6366f1' }, preview:{bg:'#050510',bar:'#8b8bff',accent:'#c0c0ff',dot:'#ff8bd0'} },
    { id: 'coral', name: '🪸 Коралл', vars: { '--md-surface':'#140a0a','--md-surface-container':'#241212','--md-surface-container-high':'#361a1a','--md-surface-container-highest':'#4a2424','--md-on-surface':'#ffe8e0','--md-on-surface-variant':'#d4a090','--md-primary':'#ff7f50','--md-on-primary':'#3d1a00','--md-primary-container':'#7a3a1a','--md-on-primary-container':'#ffccb4','--md-secondary':'#ffa07a','--md-on-secondary':'#4a1a00','--md-tertiary':'#20b2aa','--md-on-tertiary':'#002e2a','--md-tertiary-container':'#005e5a','--md-outline':'#a05540','--md-outline-variant':'#4a2a20','--md-error':'#ff8a80','--tree-glow':'#ff7f50','--tree-body':'#fb7185' }, preview:{bg:'#140a0a',bar:'#ff7f50',accent:'#ffa07a',dot:'#20b2aa'} },
    { id: 'lavender', name: '💐 Лаванда', vars: { '--md-surface':'#0f0a14','--md-surface-container':'#1c1224','--md-surface-container-high':'#2a1a36','--md-surface-container-highest':'#3a244a','--md-on-surface':'#f5e8ff','--md-on-surface-variant':'#b8a0d4','--md-primary':'#b794f4','--md-on-primary':'#2e1065','--md-primary-container':'#4c1d95','--md-on-primary-container':'#ede9fe','--md-secondary':'#d6bcfa','--md-on-secondary':'#3b0764','--md-tertiary':'#fbb6ce','--md-on-tertiary':'#4a0020','--md-tertiary-container':'#7a1a4a','--md-outline':'#6a4a8a','--md-outline-variant':'#3a2a4a','--md-error':'#fca5a5','--tree-glow':'#b794f4','--tree-body':'#a78bfa' }, preview:{bg:'#0f0a14',bar:'#b794f4',accent:'#d6bcfa',dot:'#fbb6ce'} },
    { id: 'emerald', name: '💎 Изумруд', vars: { '--md-surface':'#04100a','--md-surface-container':'#0a1e14','--md-surface-container-high':'#102e1e','--md-surface-container-highest':'#18402a','--md-on-surface':'#e0fff0','--md-on-surface-variant':'#80c0a0','--md-primary':'#10b981','--md-on-primary':'#022c22','--md-primary-container':'#064e3b','--md-on-primary-container':'#a7f3d0','--md-secondary':'#34d399','--md-on-secondary':'#064e3b','--md-tertiary':'#fbbf24','--md-on-tertiary':'#422006','--md-tertiary-container':'#78350f','--md-outline':'#2a8a5a','--md-outline-variant':'#1a4a30','--md-error':'#fca5a5','--tree-glow':'#10b981','--tree-body':'#059669' }, preview:{bg:'#04100a',bar:'#10b981',accent:'#34d399',dot:'#fbbf24'} },
    { id: 'obsidian', name: '🖤 Обсидиан', vars: { '--md-surface':'#08080a','--md-surface-container':'#121216','--md-surface-container-high':'#1c1c22','--md-surface-container-highest':'#282830','--md-on-surface':'#f0f0f4','--md-on-surface-variant':'#909098','--md-primary':'#a0a0b0','--md-on-primary':'#101018','--md-primary-container':'#2a2a3a','--md-on-primary-container':'#d0d0e0','--md-secondary':'#c0c0d0','--md-on-secondary':'#202028','--md-tertiary':'#ff6b9d','--md-on-tertiary':'#4a0018','--md-tertiary-container':'#7a1a4a','--md-outline':'#505060','--md-outline-variant':'#2a2a35','--md-error':'#ff6b6b','--tree-glow':'#a0a0b0','--tree-body':'#94a3b8' }, preview:{bg:'#08080a',bar:'#a0a0b0',accent:'#c0c0d0',dot:'#ff6b9d'} },
    { id: 'berry', name: '🫐 Ягода', vars: { '--md-surface':'#0a0814','--md-surface-container':'#141028','--md-surface-container-high':'#1e1a3c','--md-surface-container-highest':'#2a2452','--md-on-surface':'#f0e8ff','--md-on-surface-variant':'#a898d4','--md-primary':'#a855f7','--md-on-primary':'#2e1065','--md-primary-container':'#4c1d95','--md-on-primary-container':'#e9d5ff','--md-secondary':'#c084fc','--md-on-secondary':'#3b0764','--md-tertiary':'#fb7185','--md-on-tertiary':'#4c0519','--md-tertiary-container':'#881337','--md-outline':'#5a3a8a','--md-outline-variant':'#2e1e4a','--md-error':'#fca5a5','--tree-glow':'#a855f7','--tree-body':'#9333ea' }, preview:{bg:'#0a0814',bar:'#a855f7',accent:'#c084fc',dot:'#fb7185'} },
];

const STORAGE_KEY = 'pingvpn_theme_v1';

function applyTheme(themeId) {
    const theme = THEMES.find(t => t.id === themeId) || THEMES[0];
    const root = document.documentElement;
    Object.entries(theme.vars).forEach(([k, v]) => root.style.setProperty(k, v));
    if (theme.ny) activateNewYearMode();
    else deactivateNewYearMode();
    document.querySelectorAll('.theme-card').forEach(c => {
        c.classList.toggle('active', c.dataset.themeId === theme.id);
    });
    try { localStorage.setItem(STORAGE_KEY, theme.id); } catch (e) {}
}

function buildPreview(theme) {
    const p = theme.preview;
    const preview = document.createElement('div');
    preview.className = 'theme-preview';
    preview.style.background = p.bg;
    preview.style.position = 'relative';
    preview.innerHTML = `
        <div class="bar" style="background:${p.bar};height:6px;border-radius:3px;width:70%;"></div>
        <div class="bar small" style="background:${p.accent};height:6px;border-radius:3px;width:45%;margin-top:4px;"></div>
        <div class="bar accent" style="background:${p.dot};height:6px;border-radius:3px;width:35%;margin-top:4px;"></div>
        <div class="dot" style="position:absolute;top:6px;right:8px;width:10px;height:10px;border-radius:50%;background:${p.dot};"></div>
    `;
    return preview;
}

function renderThemes() {
    const grid = document.getElementById('themes-grid');
    if (!grid) return;
    grid.innerHTML = '';
    THEMES.forEach(theme => {
        const card = document.createElement('div');
        card.className = 'theme-card' + (theme.pinned ? ' pinned' : '');
        card.dataset.themeId = theme.id;
        card.onclick = () => applyTheme(theme.id);
        const check = document.createElement('div');
        check.className = 'theme-check';
        check.textContent = '✓';
        card.appendChild(check);
        card.appendChild(buildPreview(theme));
        const name = document.createElement('div');
        name.className = 'theme-name';
        name.textContent = theme.name;
        card.appendChild(name);
        grid.appendChild(card);
    });
}

/* ==========================================================
   NEW YEAR MODE
   ========================================================== */
let countdownInterval = null;
const targetDate = new Date('2027-01-01T00:00:00');

function startCountdown() {
    if (countdownInterval) clearInterval(countdownInterval);
    function update() {
        const diff = targetDate - new Date();
        if (diff <= 0) {
            const c = document.getElementById('countdown-container');
            if (c) c.style.display = 'none';
            const g = document.getElementById('newyear-congrats');
            if (g) g.classList.add('active');
            if (countdownInterval) clearInterval(countdownInterval);
            return;
        }
        const c = document.getElementById('countdown-container');
        const g = document.getElementById('newyear-congrats');
        if (c) c.style.display = 'flex';
        if (g) g.classList.remove('active');
        document.getElementById('cd-days').textContent = String(Math.floor(diff / 86400000)).padStart(2, '0');
        document.getElementById('cd-hours').textContent = String(Math.floor((diff / 3600000) % 24)).padStart(2, '0');
        document.getElementById('cd-mins').textContent = String(Math.floor((diff / 60000) % 60)).padStart(2, '0');
        document.getElementById('cd-secs').textContent = String(Math.floor((diff / 1000) % 60)).padStart(2, '0');
    }
    update();
    countdownInterval = setInterval(update, 1000);
}

function activateNewYearMode() {
    document.getElementById('newyear-banner').classList.add('active');
    document.getElementById('garland').classList.add('active');
    document.getElementById('snow-layer').classList.add('active');
    document.getElementById('header-subtitle').textContent = '🎄 С Новым 2027 годом! 🎄';
    document.getElementById('footer').textContent = 'pingVPN ★ · New Year Edition 🎄';
    startCountdown();
    startFireworks();
}

function deactivateNewYearMode() {
    document.getElementById('newyear-banner').classList.remove('active');
    document.getElementById('garland').classList.remove('active');
    document.getElementById('snow-layer').classList.remove('active');
    document.getElementById('header-subtitle').textContent = 'Скорость твоего пинга';
    document.getElementById('footer').textContent = 'pingVPN ★ · Winter Edition ❄';
    if (countdownInterval) clearInterval(countdownInterval);
    stopFireworks();
}

/* ===== FIREWORKS ===== */
let fireworkTimer = null;

function spawnFirework() {
    const x = Math.random() * window.innerWidth;
    const y = Math.random() * window.innerHeight * 0.6;
    const colors = ['#ffd700', '#ff4d4d', '#00ffcc', '#4aa8ff', '#d0bcff', '#ff8a65', '#4ade80'];
    const color = colors[Math.floor(Math.random() * colors.length)];
    for (let i = 0; i < 14; i++) {
        const p = document.createElement('div');
        p.className = 'firework';
        p.style.left = x + 'px';
        p.style.top = y + 'px';
        p.style.background = color;
        p.style.boxShadow = `0 0 8px ${color}`;
        const angle = (Math.PI * 2 * i) / 14;
        const dist = 40 + Math.random() * 40;
        p.style.setProperty('--fx', Math.cos(angle) * dist + 'px');
        p.style.setProperty('--fy', Math.sin(angle) * dist + 'px');
        document.body.appendChild(p);
        setTimeout(() => p.remove(), 1300);
    }
}

function startFireworks() {
    if (fireworkTimer) clearInterval(fireworkTimer);
    fireworkTimer = setInterval(spawnFirework, 1800);
}

function stopFireworks() {
    if (fireworkTimer) clearInterval(fireworkTimer);
    fireworkTimer = null;
}

/* ===== SNOW ===== */
function createSnow() {
    const layer = document.getElementById('snow-layer');
    if (!layer) return;
    for (let i = 0; i < 60; i++) {
        const flake = document.createElement('div');
        flake.className = 'snowflake';
        const size = Math.random() * 4 + 1.5;
        flake.style.width = `${size}px`;
        flake.style.height = `${size}px`;
        flake.style.left = `${Math.random() * 100}%`;
        flake.style.animationDuration = `${Math.random() * 8 + 5}s`;
        flake.style.animationDelay = `${Math.random() * 5}s`;
        flake.style.opacity = Math.random() * 0.6 + 0.3;
        layer.appendChild(flake);
    }
}

/* ===== CONFETTI ===== */
function launchConfetti() {
    const colors = ['#ffd700', '#ff4d4d', '#00ffcc', '#4aa8ff', '#ff8a65', '#fff8b0'];
    for (let i = 0; i < 50; i++) {
        const c = document.createElement('div');
        c.className = 'confetti';
        c.style.background = colors[Math.floor(Math.random() * colors.length)];
        c.style.left = `${Math.random() * 100}%`;
        const size = Math.random() * 6 + 4;
        c.style.width = `${size}px`;
        c.style.height = `${size}px`;
        c.style.animationDuration = `${Math.random() * 2 + 2}s`;
        c.style.animationDelay = `${Math.random() * 0.5}s`;
        c.style.borderRadius = Math.random() > 0.5 ? '50%' : '2px';
        document.body.appendChild(c);
        setTimeout(() => c.remove(), 5000);
    }
}

/* ===== TABS ===== */
function switchTab(tabName) {
    document.querySelectorAll('.menu-item').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.content-block').forEach(el => el.classList.remove('active-block'));
    const tab = document.getElementById(`tab-${tabName}`);
    const panel = document.getElementById(`content-${tabName}`);
    if (tab) tab.classList.add('active');
    if (panel) panel.classList.add('active-block');
    if (tabName === 'ping') {
        const btn = document.getElementById('start-btn');
        if (btn && btn.disabled) {
            btn.disabled = false;
            btn.innerHTML = '<span class="status-icon">❄️</span> ИЗМЕРИТЬ';
        }
    }
}

function selectProto(btn) {
    document.querySelectorAll('.proto-btn').forEach(el => el.classList.remove('active'));
    btn.classList.add('active');
}

/* ===== LOGO ANIMATION ===== */
function animateLogo() {
    const logo = document.getElementById('logo');
    if (!logo) return;
    logo.classList.remove('animating');
    void logo.offsetWidth;
    logo.classList.add('animating');
    logo.querySelectorAll('.char').forEach((c, i) => {
        c.style.animationDelay = `${i * 0.05}s`;
    });
    const treeWrapper = document.getElementById('tree-wrapper');
    if (treeWrapper) {
        treeWrapper.classList.add('boost');
        setTimeout(() => treeWrapper.classList.remove('boost'), 1500);
    }
}

/* ==========================================================
   PING CONFIG
   ========================================================== */
window.PING_CONFIG = { target: 'https://1.1.1.1', samples: 1, timeout: 5 };

function selectTarget(btn) {
    document.querySelectorAll('#target-group .proto-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    window.PING_CONFIG.target = btn.dataset.url;
    try { localStorage.setItem('ping_target', btn.dataset.url); } catch (e) {}
}

function selectSamples(btn) {
    document.querySelectorAll('#samples-group .proto-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    window.PING_CONFIG.samples = parseInt(btn.dataset.n, 10);
    try { localStorage.setItem('ping_samples', btn.dataset.n); } catch (e) {}
}

(function restorePingConfig() {
    try {
        const t = localStorage.getItem('ping_target');
        const s = localStorage.getItem('ping_samples');
        if (t) {
            window.PING_CONFIG.target = t;
            document.querySelectorAll('#target-group .proto-btn').forEach(b => {
                b.classList.toggle('active', b.dataset.url === t);
            });
        }
        if (s) {
            window.PING_CONFIG.samples = parseInt(s, 10);
            document.querySelectorAll('#samples-group .proto-btn').forEach(b => {
                b.classList.toggle('active', b.dataset.n === s);
            });
        }
    } catch (e) {}
})();

/* ===== PING MEASURE ===== */
function setEmojiState(state, emoji, label) {
    const tile = document.getElementById('emoji-tile');
    const face = document.getElementById('emoji-face');
    const lbl = document.getElementById('emoji-label');
    if (!tile || !face || !lbl) return;
    tile.className = 'emoji-tile' + (state ? ' state-' + state : '');
    face.textContent = emoji;
    lbl.textContent = label;
    face.classList.remove('pop');
    void face.offsetWidth;
    face.classList.add('pop');
}

async function measurePing() {
    const btn = document.getElementById('start-btn');
    if (btn && btn.disabled) return;

    animateLogo();
    const subtitle = document.getElementById('header-subtitle');
    if (subtitle) subtitle.classList.add('measuring');

    if (document.getElementById('newyear-banner').classList.contains('active')) {
        try { launchConfetti(); spawnFirework(); } catch (e) {}
    }

    const num = document.getElementById('ping-number');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="status-icon">⏳</span> ЖДЁМ...';
    }
    if (num) {
        num.textContent = '...';
        num.style.color = 'var(--md-on-surface-variant)';
        num.style.textShadow = 'none';
    }
    setEmojiState('', '⏳', 'Замер...');

    const target = (window.PING_CONFIG && window.PING_CONFIG.target) || 'https://1.1.1.1';
    const samples = (window.PING_CONFIG && window.PING_CONFIG.samples) || 1;
    const timeout = (window.PING_CONFIG && window.PING_CONFIG.timeout) || 5;

    let ping = null;

    if (window.pywebview && window.pywebview.api && window.pywebview.api.measure) {
        try {
            const res = await window.pywebview.api.measure(target, samples, timeout);
            if (res && res.ok) ping = Math.round(res.ms);
        } catch (e) {
            ping = null;
        }
    } else {
        const startTime = performance.now();
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeout * 1000);
        try {
            await fetch(target, { mode: 'no-cors', cache: 'no-store', signal: controller.signal });
            clearTimeout(timeoutId);
            ping = Math.round(performance.now() - startTime);
        } catch (e) {
            clearTimeout(timeoutId);
            ping = null;
        }
    }

    if (ping == null) {
        if (num) {
            num.textContent = 'FAIL';
            num.style.color = 'var(--md-error)';
        }
        setEmojiState('bad', '❌', 'Ошибка сети');
        if (subtitle) subtitle.classList.remove('measuring');
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<span class="status-icon">🔄</span> ПОВТОРИТЬ';
        }
        return;
    }

    if (num) num.textContent = ping;

    let state, emoji, label, color;
    if (ping < 50)        { state = 'perfect'; emoji = '😍'; label = 'Идеально'; color = 'var(--md-primary)'; }
    else if (ping < 150)  { state = 'good';    emoji = '😊'; label = 'Хорошо';   color = '#4aa8ff'; }
    else if (ping < 300)  { state = 'medium';  emoji = '😐'; label = 'Средне';   color = '#ffd27d'; }
    else if (ping < 1000) { state = 'high';    emoji = '😟'; label = 'Высокий';  color = '#ff8a65'; }
    else                  { state = 'bad';     emoji = '💀'; label = 'Ужасно';   color = 'var(--md-error)'; }

    if (num) {
        num.style.color = color;
        num.style.textShadow = `0 0 24px ${color}66`;
    }
    setEmojiState(state, emoji, label);
    const pingTile = document.querySelector('.ping-tile');
    if (pingTile) pingTile.style.borderColor = color;

    try {
        if (window.pywebview && window.pywebview.api && window.pywebview.api.save_history) {
            window.pywebview.api.save_history({ t: Date.now(), ms: ping, target });
        }
    } catch (e) {}

    if (subtitle) subtitle.classList.remove('measuring');
    if (btn) {
        btn.disabled = false;
        btn.innerHTML = '<span class="status-icon">🔄</span> ПОВТОРИТЬ';
    }
}

/* ==========================================================
   INIT
   ========================================================== */
(function init() {
    initAvatar();
    let saved = 'default';
    try { saved = localStorage.getItem(STORAGE_KEY) || 'default'; } catch (e) {}
    createSnow();
    renderThemes();
    applyTheme(saved);
})();
</script>

</body>
</html>
'''


# ===================== ЗАПУСК =====================
def get_icon_path():
    base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(base, "icon.ico")
    return p if os.path.exists(p) else None


if __name__ == "__main__":
    api = Api()
    webview.create_window(
        "pingVPN ★",
        html=HTML,
        width=360,
        height=520,
        resizable=False,
        js_api=api,
    )
    webview.start(icon=get_icon_path())